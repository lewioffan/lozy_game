"""Whole-figure exports and continuous proportion matching for the remaining cast.
Original individual drawings plus states, proportion-corrected without redesign.
Never separates or pastes a head/body block.
"""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image
from tools.restore_pixel_cast import clean,fit
from tools.sprite_edges import clean_edges
from tools.export_native_art import registry
ROOT=Path(__file__).resolve().parents[1];IM=ROOT/'assets/images';REF=ROOT/'assets/references'
N=Image.Resampling.NEAREST
REDRAW=set()  # Redraws rejected: keep all individual pre-redraw designs.

def span(im,y):
 xs=[x for x in range(im.width) if im.getpixel((x,y))[3]]
 return max(xs)-min(xs)+1 if xs else 0

def parameters(im,key):
 neck=74 if key=='konrard' else 59
 head=max(span(im,y) for y in range(10,neck))
 body=max(span(im,y) for y in range(neck+12,114))
 hs=max(.75,min(1.4,53/max(1,head)))
 bs=max(.72,min(1.5,38/max(1,body)))
 return hs,bs,neck

def proportion(im,params):
 hs,bs,neck=params;out=Image.new('RGBA',(104,136))
 for y in range(136):
  t=max(0,min(1,(y-(neck-6))/22));scale=hs*(1-t)+bs*t
  width=round(104*scale)
  row=im.crop((0,y,104,y+1)).resize((width,1),N)
  out.paste(row,((104-width)//2,y))
 return clean_edges(out)

def main():
 entries=registry();params={};outputs={};notes={}
 for name,(key,kind) in entries.items():
  if kind!='chibi' or key in ('heroine','olli','liam','heroine_home'):continue
  if key=='dori' and (REF/'dori-repaired-approved.png').exists():
   outputs[name]=Image.open(REF/'dori-repaired-approved.png').convert('RGBA')
   notes[name]={'character':key,'method':'addressed whole-figure Dori repair, own design'}
   continue
  im=Image.open(REF/'cohesive-existing'/name).convert('RGBA')
  params[key]=parameters(im,key);out=proportion(im,params[key])
  if key=='faas':
   from tools.targeted_cast_repairs import inset_matte
   out=inset_matte(out)
  outputs[name]=out;notes[name]={'character':key,'method':'existing whole figure, continuous proportion correction','head_scale':params[key][0],'body_scale':params[key][1]}
 for name,(key,kind) in entries.items():
  if kind=='state' and key in ('atsuko','morris'):
   outputs[name]=proportion(Image.open(REF/'cohesive-existing'/name).convert('RGBA'),params[key])
   notes[name]={'character':key,'method':'continuous correction with same parameters as front view'}
 lockpath=ROOT/'data/visual_design_locks.json';locks=json.loads(lockpath.read_text())
 manifestpath=ROOT/'docs/cast-art-standard.json';manifest=json.loads(manifestpath.read_text())
 for name,out in outputs.items():
  f=IM/name;out.save(f);sha=hashlib.sha256(f.read_bytes()).hexdigest();locks['files'][name]=sha
  manifest['assets'][name]['sha256']=sha;manifest['assets'][name]['bounds']=list(out.getbbox())
 lockpath.write_text(json.dumps(locks,ensure_ascii=False,indent=2)+'\n')
 manifestpath.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 (ROOT/'docs/cohesive-chibi-methods.json').write_text(json.dumps(notes,ensure_ascii=False,indent=2)+'\n')
 print('Updated',len(outputs),'base/state images;',len(REDRAW),'new drawings, remaining from whole existing figures.')
if __name__=='__main__':main()
