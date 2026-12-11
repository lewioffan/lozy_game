"""Local lip volume on the unchanged shaded Reyn portrait; no whole-art resample."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(__file__).resolve().parents[1]

def expressions(neutral):
 outputs=[]
 for mood in ('neutral','stern'):
  out=neutral.copy()
  if mood=='stern':
   d=ImageDraw.Draw(out)
   d.line([(176,93),(181,94),(184,95)],fill=(95,101,124,255),width=1)
   d.line([(158,102),(163,102),(166,104)],fill=(95,101,124,255),width=1)
  box=(140,85,230,145);original=out.crop(box)
  patch=Image.open(ROOT/f'assets/references/face-revision/reyn-natural-{mood}.png').convert('RGBA').resize((90,60),Image.Resampling.NEAREST)
  mask=Image.new('L',(90,60));ImageDraw.Draw(mask).ellipse((33,34,57,50),fill=255)
  mask=mask.filter(ImageFilter.GaussianBlur(.5))
  patch=Image.composite(patch,original,mask);patch.putalpha(original.getchannel('A'));out.paste(patch,box[:2]);outputs.append(out)
 return tuple(outputs)
