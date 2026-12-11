"""Pixel export with outside-connected chroma key (never punches clothing holes)."""
import sys,json,hashlib
from pathlib import Path
from collections import deque
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.export_native_art import registry
from sprite_style import HEAD_CUT
NEAREST=Image.Resampling.NEAREST


def clean(image):
 image=image.convert('RGBA')
 keys=[]
 # Only remove a keyed region reached from an opaque corner. Never globally
 # delete purple/red pixels: Faas's shirt and Delone's skirt contain those hues.
 for point in ((0,0),(image.width-1,0),(0,image.height-1),(image.width-1,image.height-1)):
  r,g,b,a=image.getpixel(point)
  if a>128 and r>100 and b>80 and g<r*.75:
   keys.append((r,g,b))
   ImageDraw.floodfill(image,point,(0,0,0,0),thresh=110)
 # Closed arm gaps can contain the exact key too. Use a narrow sampled-key
 # match, not the former broad red/purple hue deletion across all clothing.
 if keys:
  p=image.load()
  for y in range(image.height):
   for x in range(image.width):
    r,g,b,a=p[x,y]
    if a and any(abs(r-kr)+abs(g-kg)+abs(b-kb)<=40 for kr,kg,kb in keys):p[x,y]=(0,0,0,0)
 return image


def fit(image,box):
 image=image.crop(image.getbbox());ratio=min(box[0]/image.width,box[1]/image.height)
 return image.resize((max(1,round(image.width*ratio)),max(1,round(image.height*ratio))),NEAREST)


def finish(image):
 p=image.load();w,h=image.size
 for y in range(h):
  for x in range(w):
   r,g,b,a=p[x,y];p[x,y]=(r,g,b,255) if a>=128 else (0,0,0,0)
 # Fill only tiny enclosed transparent defects. Spaces between legs and the
 # outer silhouette stay transparent; large intentional enclosed gaps stay too.
 visited=set()
 for y in range(h):
  for x in range(w):
   if (x,y) in visited or p[x,y][3]:continue
   queue=deque([(x,y)]);visited.add((x,y));component=[];border=False;neighbor=None
   while queue:
    a,b=queue.popleft();component.append((a,b));border |= a in (0,w-1) or b in (0,h-1)
    for c,d in ((a-1,b),(a+1,b),(a,b-1),(a,b+1)):
     if not (0<=c<w and 0<=d<h):continue
     if p[c,d][3]:neighbor=p[c,d]
     elif (c,d) not in visited:visited.add((c,d));queue.append((c,d))
   if not border and len(component)<=16 and neighbor:
    for point in component:p[point[0],point[1]]=neighbor
 # Dark outline only at silhouette edges, not a colour-key applied to clothes.
 edge=[]
 for y in range(1,h-1):
  for x in range(1,w-1):
   r,g,b,a=p[x,y]
   if a and any(not p[x+dx,y+dy][3] for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy):
    if min(r,g,b)>185 or (min(r,b)>85 and min(r,b)>g*1.6 and abs(r-b)<90):edge.append((x,y))
 for point in edge:p[point[0],point[1]]=(42,32,31,255)
 alpha=image.getchannel('A')
 image=image.convert('RGB').quantize(colors=96,dither=Image.Dither.NONE).convert('RGBA');image.putalpha(alpha)
 for y in range(h):
  for x in range(w):
   if not alpha.getpixel((x,y)):image.putpixel((x,y),(0,0,0,0))
 # Final contour pass after palette reduction, including diagonal neighbours.
 p=image.load()
 for y in range(1,h-1):
  for x in range(1,w-1):
   r,g,b,a=p[x,y]
   if a and any(not p[x+dx,y+dy][3] for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy):
    if (min(r,g,b)>190 and max(r,g,b)-min(r,g,b)<30) or (min(r,b)>85 and min(r,b)>g*1.65 and abs(r-b)<85):p[x,y]=(42,32,31,255)
 return image


def main(source):
 metrics={};outputs={}
 lockfile=ROOT/'data/visual_design_locks.json'
 locked=json.loads(lockfile.read_text()).get('files',{}) if lockfile.exists() else {}
 for name,(key,kind) in registry().items():
  if name in locked:
   path=ROOT/'assets/images'/name
   if hashlib.sha256(path.read_bytes()).hexdigest()!=locked[name]:raise ValueError('Approved design changed: '+name)
   out=Image.open(path).convert('RGBA');outputs[name]=out
   metrics[name]={'character':key,'kind':kind,'size':list(out.size),'source_size':list(out.size),'bounds':list(out.getbbox())}
   continue
  original=Image.open(source/name);image=clean(original);size=original.size
  if kind=='full':
   image=fit(image,(172,360));out=Image.new('RGBA',(192,384));out.paste(image,((192-image.width)//2,372-image.height));out=finish(out).resize((384,768),NEAREST)
  else:
   image=image.crop(image.getbbox())
   cut=.39 if name=='heroine_chibi.png' else ({'heroine':.5,'olli':.48,'atsuko':.52,'morris':.46}.get(key,.5) if kind=='state' else HEAD_CUT[key])
   if name=='olli_turn.png':cut=.52
   split=round(image.height*cut)
   head=fit(image.crop((0,0,image.width,split)),(76,50));body=image.crop((0,split,image.width,image.height));body=body.crop(body.getbbox())
   width=min({'heroine':44,'morris':52,'dori':60,'iva':58,'atsuko':60}.get(key,70),round(body.width*76/body.height))
   body=body.resize((max(1,width),76),NEAREST)
   out=Image.new('RGBA',(104,136));out.paste(body,((104-body.width)//2,132-body.height));out.alpha_composite(head,((104-head.width)//2,136-body.height-head.height));out=finish(out)
  outputs[name]=out
  metrics[name]={'character':key,'kind':kind,'size':list(out.size),'source_size':list(size),'bounds':list(out.getbbox())}
 for key in ('heroine','olli','atsuko'):
  back=outputs[key+'_back.png'];turn=outputs[key+'_turn.png']
  turn.paste(back.crop((0,64,104,136)),(0,64))
  for x in range(1,103):
   r,g,b,a=back.getpixel((x,64))
   if a and ((min(r,g,b)>190 and max(r,g,b)-min(r,g,b)<30) or (min(r,b)>85 and min(r,b)>g*1.65 and abs(r-b)<85)):
    if any(not im.getpixel((x+dx,64+dy))[3] for im in (back,turn) for dx in (-1,0,1) for dy in (-1,0,1)):
     back.putpixel((x,64),(42,32,31,255));turn.putpixel((x,64),(42,32,31,255))
 for name,out in outputs.items():
  path=ROOT/'assets/images'/name;out.save(path);metrics[name]['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
 (ROOT/'docs/cast-art-standard.json').write_text(json.dumps({'version':3,'style':'hard pixel clusters; binary alpha; exterior-only chroma key','full_output_size':[384,768],'world_output_size':[104,136],'assets':metrics},ensure_ascii=False,indent=2)+'\n')
 print('Pixel export:',len(outputs),'images')

if __name__=='__main__':main(Path(sys.argv[1]))
