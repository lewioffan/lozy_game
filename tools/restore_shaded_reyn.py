"""Preserve the original shaded design; remove only the two identified white mattes."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image
from tools.sprite_edges import clean_edges
ROOT=Path(__file__).resolve().parents[1]

def restored(source):
 im=Image.open(source).convert('RGBA')
 # Explicit negative-space regions: never key white hair, face or clothing.
 for box in ((190,560,224,730),(250,380,273,456)):
  for y in range(box[1],box[3]):
   for x in range(box[0],box[2]):
    r,g,b,a=im.getpixel((x,y))
    if a and min(r,g,b)>180 and max(r,g,b)-min(r,g,b)<45:im.putpixel((x,y),(0,0,0,0))
 return clean_edges(im)

def main():
 path=ROOT/'data/visual_design_locks.json';locks=json.loads(path.read_text())
 from tools.refine_reyn_faces import expressions
 images=expressions(restored(ROOT/'assets/references/reyn-shaded-approved.png'))
 for name,image in zip(('guest_blue_full.png','reyn_stern.png'),images):
  target=ROOT/'assets/images'/name;image.save(target)
  locks['files'][name]=hashlib.sha256(target.read_bytes()).hexdigest()
 path.write_text(json.dumps(locks,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
