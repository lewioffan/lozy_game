"""Export native-size lossless character PNGs. Requires requirements-art.txt.

Sources are supplied explicitly; the game only needs the finished PNG files.
No nearest-neighbour enlargement, fixed-width anatomy stretch or shared-colour
quantization. A source directory is required to re-export, to prevent repeatedly
resampling finished assets.
"""
import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageFilter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from characters import CAST_ASSETS,GUEST_POOL
from expressions import PORTRAITS
from sprite_style import HEAD_CUT
RESAMPLE=Image.Resampling.LANCZOS


def registry():
 entries={}
 for key,(_,full,chibi) in CAST_ASSETS.items():
  entries[full+'.png']=(key,'full');entries[chibi+'.png']=(key,'chibi')
 for key in GUEST_POOL:
  entries[key+'.png']=(key,'full');entries[key+'_chibi.png']=(key,'chibi')
 for key,variants in PORTRAITS.items():
  for name in variants.values():entries[name]=(key,'full')
 for key,states in json.loads((ROOT/'data/visual_states.json').read_text()).items():
  for name in states.values():entries[name]=(key,'state')
 entries['mother_full.png']=('mother','full')
 entries['heroine_home_full.png']=('heroine_home','full')
 entries['heroine_home_chibi.png']=('heroine_home','chibi')
 return entries


def clean(image):
 image=image.convert('RGBA');p=image.load()
 opaque_corners=all(p[x,y][3]>128 for x,y in ((0,0),(image.width-1,0),(0,image.height-1),(image.width-1,image.height-1)))
 for y in range(image.height):
  for x in range(image.width):
   r,g,b,a=p[x,y]
   if not a or (opaque_corners and r>110 and b>80 and g<r*.65 and b>r*.6):p[x,y]=(0,0,0,0)
 return image


def fit(image,box,upscale=False):
 image=image.crop(image.getbbox());ratio=min(box[0]/image.width,box[1]/image.height,100 if upscale else 1)
 return image.resize((max(1,round(image.width*ratio)),max(1,round(image.height*ratio))),RESAMPLE)


def finish(image):
 alpha=image.getchannel('A');inside=alpha.filter(ImageFilter.MinFilter(3));p=image.load()
 for y in range(image.height):
  for x in range(image.width):
   r,g,b,a=p[x,y]
   if a<16:p[x,y]=(0,0,0,0)
   elif inside.getpixel((x,y))<160 and (min(r,g,b)>190 or (min(r,b)>85 and min(r,b)>g*1.65 and abs(r-b)<85)):
    p[x,y]=(48,37,34,a)
 return image


def export(source_dir):
 entries=registry();metrics={}
 for name,(key,kind) in entries.items():
  source=source_dir/name
  if not source.exists():raise FileNotFoundError(source)
  image=clean(Image.open(source));original_size=image.size
  if kind=='full':
   if key=='reyn':
    # Remove isolated texture noise, while retaining the silhouette and blue hair.
    a=image.getchannel('A');rgb=image.convert('RGB').filter(ImageFilter.MedianFilter(3));rgb.putalpha(a);image=rgb
   image=fit(image,(344,720))
   if key=='reyn':
    a=image.getchannel('A');image=image.convert('RGB').filter(ImageFilter.MedianFilter(3));image.putalpha(a)
   out=Image.new('RGBA',(384,768));out.paste(image,((384-image.width)//2,744-image.height))
  else:
   out=Image.new('RGBA',(104,136))
   if key in ('olli','morris'):
    image=image.crop(image.getbbox())
    cut=round(image.height*((.52 if name=='olli_turn.png' else .48 if key=='olli' else .46) if kind=='state' else HEAD_CUT[key]))
    head=fit(image.crop((0,0,image.width,cut)),(70,52))
    body=fit(image.crop((0,cut,image.width,image.height)),(62,74))
    out.paste(body,((104-body.width)//2,132-body.height))
    out.paste(head,((104-head.width)//2,136-body.height-head.height))
   else:
    # Uniform whole-sprite scaling: no fixed-width anatomy stretch.
    image=fit(image,(88,126))
    out.paste(image,((104-image.width)//2,132-image.height))
  out=finish(out);out.save(ROOT/'assets/images'/name)
  metrics[name]={'character':key,'kind':kind,'size':list(out.size),'source_size':list(original_size),'bounds':list(out.getbbox()),'sha256':hashlib.sha256((ROOT/'assets/images'/name).read_bytes()).hexdigest()}
 # Preserve the whole lower body across head-turn pairs at native size.
 for key in ('heroine','olli','atsuko'):
  path=ROOT/'assets/images'/f'{key}_turn.png';turn=Image.open(path);back=Image.open(ROOT/'assets/images'/f'{key}_back.png')
  turn.paste(back.crop((0,64,104,136)),(0,64));turn.save(path)
  metrics[path.name]['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
 (ROOT/'docs/cast-art-standard.json').write_text(json.dumps({'version':2,'full_output_size':[384,768],'world_output_size':[104,136],'rendering':'native size; lossless RGBA; aspect-preserving export','assets':metrics},ensure_ascii=False,indent=2)+'\n')
 print('Exported',len(metrics),'native-size PNGs')

if __name__=='__main__':
 raise SystemExit('Historical smooth exporter retired: use tools/restore_pixel_cast.py SOURCE_DIRECTORY.')
