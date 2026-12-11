"""Local facial edits; approved clothes and body pixels are never regenerated."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.sprite_edges import clean_edges
ROOT=Path(__file__).resolve().parents[1];IM=ROOT/'assets/images'

def main():
 from tools.targeted_cast_repairs import atsuko_faces
 atsuko_faces()
 liam=Image.open(ROOT/'assets/references/liam-approved.png').convert('RGBA')
 # Remove the unwanted old pendant/chain, preserving uniform, epaulettes and beret.
 d=ImageDraw.Draw(liam);d.rectangle((167,174,214,218),fill=liam.getpixel((215,196)))
 d.rectangle((160,124,167,137),fill=(0,0,0,0));d.rectangle((221,124,230,138),fill=(0,0,0,0))
 liam.save(IM/'liam_full.png')
 wary=liam.copy();d=ImageDraw.Draw(wary);d.line([(172,96),(183,99)],fill=(56,44,51,255),width=2);d.line([(201,99),(212,96)],fill=(56,44,51,255),width=2)
 wary.save(IM/'liam_wary.png')
 print('Restored approved costumes; local facial expressions only.')

if __name__=='__main__':main()
