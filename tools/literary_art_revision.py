"""Face-only authored expressions, intact Dori, and separate home costume."""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image,ImageDraw,ImageFilter
from tools.restore_pixel_cast import clean,fit
from tools.sprite_edges import clean_edges
ROOT=Path(__file__).resolve().parents[1];IM=ROOT/'assets/images';REF=ROOT/'assets/references';N=Image.Resampling.NEAREST

def face_patch(base,source,box,polygon):
 base=base.convert('RGBA').copy();w,h=box[2]-box[0],box[3]-box[1]
 patch=Image.open(source).convert('RGBA').resize((w,h),N)
 mask=Image.new('L',(w,h));ImageDraw.Draw(mask).polygon(polygon,fill=255)
 # Feather only inside the opaque face; never changes silhouette transparency.
 mask=mask.filter(ImageFilter.GaussianBlur(.6))
 original=base.crop(box);patch=Image.composite(patch,original,mask)
 patch.putalpha(original.getchannel('A'));base.paste(patch,box[:2])
 return base

def export_faces():
 atsuko=clean_edges(Image.open(REF/'atsuko-approved.png'))
 for mood in ('neutral','amused','concerned','focused'):
  out=face_patch(atsuko,REF/f'face-revision/atsuko-{mood}.png',(140,65,242,158),
      [(27,29),(41,24),(65,24),(78,31),(80,56),(67,78),(52,86),(36,77),(23,55)])
  out.save(IM/('atsuko_full.png' if mood=='neutral' else f'atsuko_{mood}.png'))
 mother=Image.open(REF/'mother-face-base.png')
 out=face_patch(mother,REF/'face-revision/mother-natural.png',(140,65,250,163),
      [(31,25),(49,19),(69,26),(83,42),(75,64),(57,84),(39,78),(23,56),(23,37)])
 out.save(IM/'mother_full.png')

def whole(source,size,box,bottom):
 sprite=fit(clean(Image.open(source)),box);out=Image.new('RGBA',size)
 out.paste(sprite,((size[0]-sprite.width)//2,bottom-sprite.height));return clean_edges(out)

def main():
 export_faces()
 from tools.restore_shaded_reyn import main as reyn_faces
 reyn_faces()
 # Whole figures; no common-width anatomical stretch, no sliced head/torso.
 whole(REF/'heroine-home-source.png',(384,768),(344,720),744).save(IM/'heroine_home_full.png')
 whole(REF/'heroine-home-chibi-source.png',(104,136),(62,122),132).save(IM/'heroine_home_chibi.png')
 dori=whole(REF/'dori-balanced-source.png',(104,136),(62,122),132)
 dori.save(IM/'dori_chibi.png');dori.save(REF/'dori-repaired-approved.png')
 lockpath=ROOT/'data/visual_design_locks.json';locks=json.loads(lockpath.read_text())
 mp=ROOT/'docs/cast-art-standard.json';manifest=json.loads(mp.read_text())
 names=['atsuko_full','atsuko_amused','atsuko_concerned','atsuko_focused','mother_full','guest_blue_full','reyn_stern','heroine_home_full','heroine_home_chibi','dori_chibi']
 for name in names:
  p=IM/(name+'.png');image=Image.open(p);sha=hashlib.sha256(p.read_bytes()).hexdigest();locks['files'][p.name]=sha
  entry=manifest['assets'].setdefault(p.name,{'character':'heroine_home','kind':'chibi' if name.endswith('chibi') else 'full','size':list(image.size),'source_size':list(image.size)})
  entry.update(sha256=sha,bounds=list(image.getbbox()))
 lockpath.write_text(json.dumps(locks,ensure_ascii=False,indent=2)+'\n');mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
