"""Local facial edits; approved clothes and body pixels are never regenerated."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.sprite_edges import clean_edges
ROOT=Path(__file__).resolve().parents[1];IM=ROOT/'assets/images'

def main():
 atsuko=clean_edges(Image.open(ROOT/'assets/references/atsuko-approved.png'))
 atsuko.save(IM/'atsuko_full.png')
 skin=atsuko.getpixel((190,109));ink=(89,53,67,255);lip=(173,109,123,255)
 for mood in ('amused','concerned','focused'):
  image=atsuko.copy();d=ImageDraw.Draw(image)
  if mood=='amused':
   d.rectangle((157,94,183,110),fill=skin);d.rectangle((200,94,227,110),fill=skin)
   d.line([(158,102),(165,99),(174,99),(181,102)],fill=ink,width=2)
   d.line([(202,102),(209,99),(217,99),(224,102)],fill=ink,width=2)
  else:
   d.rectangle((163,83,182,89),fill=skin);d.rectangle((201,83,221,89),fill=skin)
   left=[(164,88),(181,84)] if mood=='concerned' else [(164,84),(181,88)]
   right=[(202,84),(219,88)] if mood=='concerned' else [(202,88),(219,84)]
   d.line(left,fill=ink,width=2);d.line(right,fill=ink,width=2)
   d.rectangle((184,125,204,133),fill=skin)
   d.line([(188,129),(200,129)] if mood=='focused' else [(188,130),(194,128),(201,130)],fill=lip,width=2)
  image.save(IM/f'atsuko_{mood}.png')
 liam=Image.open(ROOT/'assets/references/liam-approved.png').convert('RGBA')
 # Remove the unwanted old pendant/chain, preserving uniform, epaulettes and beret.
 d=ImageDraw.Draw(liam);d.rectangle((167,174,214,218),fill=liam.getpixel((215,196)))
 d.rectangle((160,124,167,137),fill=(0,0,0,0));d.rectangle((221,124,230,138),fill=(0,0,0,0))
 liam.save(IM/'liam_full.png')
 wary=liam.copy();d=ImageDraw.Draw(wary);d.line([(172,96),(183,99)],fill=(56,44,51,255),width=2);d.line([(201,99),(212,96)],fill=(56,44,51,255),width=2)
 wary.save(IM/'liam_wary.png')
 print('Restored approved costumes; local facial expressions only.')

if __name__=='__main__':main()
