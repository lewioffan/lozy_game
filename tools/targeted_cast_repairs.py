"""Addressed anatomy/face repairs. Never anatomically slice generated turn sprites."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image,ImageDraw
from tools.restore_pixel_cast import clean,fit
from tools.sprite_edges import clean_edges
ROOT=Path(__file__).resolve().parents[1];IM=ROOT/'assets/images';REF=ROOT/'assets/references';SRC=REF/'targeted-repair-sources'
N=Image.Resampling.NEAREST

def slim(im,factor):
 # Continuous narrowing from neck to shoulders, not separate head/body blocks.
 out=Image.new('RGBA',im.size)
 for y in range(im.height):
  t=max(0,min(1,(y-49)/19));scale=1+(factor-1)*t
  width=round(im.width*scale);row=im.crop((0,y,im.width,y+1)).resize((width,1),N)
  out.paste(row,((im.width-width)//2,y))
 return out

def inset_matte(im,radius=2):
 im=im.convert('RGBA');original=im.copy();p=original.load();w,h=im.size
 for y in range(h):
  for x in range(w):
   r,g,b,a=p[x,y]
   if a and min(r,g,b)>175 and max(r,g,b)-min(r,g,b)<45 and any(0<=x+dx<w and 0<=y+dy<h and not p[x+dx,y+dy][3] for dx in range(-radius,radius+1) for dy in range(-radius,radius+1)):
    im.putpixel((x,y),(49,40,43,255))
 return clean_edges(im)

def blend_patch(im,box):
 # Continue skin shading across a tiny mouth region; no flat rectangular swatch.
 x0,y0,x1,y1=box;src=im.copy()
 for y in range(y0,y1):
  t=(y-y0+1)/(y1-y0+1)
  for x in range(x0,x1):
   a=src.getpixel((x,y0-1));b=src.getpixel((x,y1))
   im.putpixel((x,y),tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))+(255,))
 return im

def atsuko_faces():
 base=clean_edges(Image.open(REF/'atsuko-approved.png'))
 # All eyes and hair remain the original drawing. Replace exaggerated lips only.
 base=blend_patch(base,(182,124,205,135))
 for mood in ('neutral','amused','concerned','focused'):
  im=base.copy();d=ImageDraw.Draw(im);lip=(167,110,119,255)
  if mood=='amused':points=[(188,128),(192,130),(198,130),(202,128)]
  elif mood=='concerned':points=[(189,131),(193,129),(197,129),(201,131)]
  elif mood=='focused':points=[(190,130),(200,130)]
  else:points=[(189,129),(193,130),(198,130),(201,129)]
  d.line(points,fill=lip,width=1)
  im.save(IM/('atsuko_full.png' if mood=='neutral' else f'atsuko_{mood}.png'))

def main():
 for name,factor in [('liam_chibi',.77),('olli_chibi',.78),('olli_back',.82),('phil_chibi',.79)]:
  clean_edges(slim(Image.open(SRC/(name+'.png')).convert('RGBA'),factor)).save(IM/(name+'.png'))
 im=Image.open(SRC/'konrard_chibi.png').convert('RGBA')
 # Shorten trouser/boot block by 15px, with the head and beard untouched.
 out=Image.new('RGBA',im.size);out.paste(im.crop((0,0,104,85)),(0,15))
 out.paste(im.crop((0,85,104,132)).resize((104,32),N),(0,100));clean_edges(out).save(IM/'konrard_chibi.png')
 for key in ('heroine','olli'):
  im=fit(clean(Image.open(REF/f'{key}-turn-intact.png')),(64 if key=='heroine' else 62,122))
  out=Image.new('RGBA',(104,136));out.paste(im,((104-im.width)//2,132-im.height))
  clean_edges(out).save(IM/f'{key}_turn.png')
 inset_matte(Image.open(SRC/'guest_hawaii_chibi.png')).save(IM/'guest_hawaii_chibi.png')
 for name in ('olli_full','olli_warm','olli_serious'):
  # Restore lossless historical facial texture, without resampling or quantizing.
  clean_edges(Image.open(SRC/(name+'.png'))).save(IM/(name+'.png'))
 atsuko_faces()
 mother=Image.open(IM/'mother_full.png').convert('RGBA')
 original=Image.open(REF/'mother-face-base.png').convert('RGBA')
 mother.paste(original.crop((166,122,208,144)),(166,122))
 blend_patch(mother,(174,126,202,139));d=ImageDraw.Draw(mother)
 d.line([(178,131),(184,132),(191,132),(195,131)],fill=(158,101,87,255),width=1)
 d.line([(183,135),(191,135)],fill=(201,143,121,255),width=1)
 mother.save(IM/'mother_full.png')
 changed=['liam_chibi','olli_chibi','olli_back','phil_chibi','konrard_chibi','heroine_turn','olli_turn','guest_hawaii_chibi','olli_full','olli_warm','olli_serious','atsuko_full','atsuko_amused','atsuko_concerned','atsuko_focused','mother_full']
 path=ROOT/'data/visual_design_locks.json';locks=json.loads(path.read_text())
 manifest_path=ROOT/'docs/cast-art-standard.json';manifest=json.loads(manifest_path.read_text())
 for name in changed:
  f=IM/(name+'.png');sha=hashlib.sha256(f.read_bytes()).hexdigest();locks['files'][f.name]=sha
  entry=manifest['assets'][f.name];entry['sha256']=sha;entry['bounds']=list(Image.open(f).getbbox())
 path.write_text(json.dumps(locks,ensure_ascii=False,indent=2)+'\n')
 manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
 main()
 # Final current approved proportions and aligned Reyn expressions.
 from tools.heroine_proportion_chibis import main as final_proportions
 final_proportions()
 from tools.cohesive_remaining_chibis import main as remaining_cast
 remaining_cast()
