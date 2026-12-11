"""Export the simplified Reyn without anatomical slicing or closed-gap filling."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image,ImageDraw
from tools.restore_pixel_cast import clean,fit,finish,ROOT

def main():
 source=clean(Image.open(ROOT/'assets/references/reyn-simplified-source.png'))
 sprite=fit(source,(172,360));out=Image.new('RGBA',(192,384));out.paste(sprite,((192-sprite.width)//2,372-sprite.height))
 out=finish(out).resize((384,768),Image.Resampling.NEAREST)
 out.save(ROOT/'assets/images/guest_blue_full.png')
 stern=out.copy();d=ImageDraw.Draw(stern)
 # Local brow adjustment only: identical coat, legs and handbag in both states.
 d.line([(151,116),(163,120)],fill=(57,65,81,255),width=2)
 d.line([(180,120),(192,116)],fill=(57,65,81,255),width=2)
 stern.save(ROOT/'assets/images/reyn_stern.png')
 path=ROOT/'data/visual_design_locks.json';locks=json.loads(path.read_text())
 for name in ('guest_blue_full.png','reyn_stern.png'):
  locks['files'][name]=hashlib.sha256((ROOT/'assets/images'/name).read_bytes()).hexdigest()
 path.write_text(json.dumps(locks,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
