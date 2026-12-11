"""Export whole Ollie/Liam figures authored against the heroine reference."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image
from tools.restore_pixel_cast import clean,fit
from tools.sprite_edges import clean_edges
ROOT=Path(__file__).resolve().parents[1]

def main():
 for key in ('olli','liam'):
  source=Image.open(ROOT/f'assets/references/{key}-heroine-proportions.png')
  sprite=fit(clean(source),(62,122))
  out=Image.new('RGBA',(104,136));out.paste(sprite,((104-sprite.width)//2,132-sprite.height))
  # Match the heroine's ~53px hair/head span and ~40px clothed body.
  # Continuous row warp keeps neck/shoulders connected; no pasted body blocks.
  adjusted=Image.new('RGBA',out.size)
  for y in range(136):
   if key=='olli':scale=.88
   else:
    t=max(0,min(1,(y-57)/15));scale=1.14*(1-t)+.87*t
   width=round(104*scale)
   row=out.crop((0,y,104,y+1)).resize((width,1),Image.Resampling.NEAREST)
   adjusted.paste(row,((104-width)//2,y))
  clean_edges(adjusted).save(ROOT/f'assets/images/{key}_chibi.png')
 from tools.restore_shaded_reyn import main as reyn
 reyn()
 lockpath=ROOT/'data/visual_design_locks.json';locks=json.loads(lockpath.read_text())
 manifestpath=ROOT/'docs/cast-art-standard.json';manifest=json.loads(manifestpath.read_text())
 for name in ('olli_chibi.png','liam_chibi.png','guest_blue_full.png','reyn_stern.png'):
  f=ROOT/'assets/images'/name;sha=hashlib.sha256(f.read_bytes()).hexdigest();locks['files'][name]=sha
  manifest['assets'][name]['sha256']=sha;manifest['assets'][name]['bounds']=list(Image.open(f).getbbox())
 lockpath.write_text(json.dumps(locks,ensure_ascii=False,indent=2)+'\n')
 manifestpath.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
