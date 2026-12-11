"""Ground-level courtyard composite from the existing painted restaurant artwork."""
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1];N=Image.Resampling.NEAREST

def main():
 im=Image.open(ROOT/'assets/references/terrace-before-grounding.png').convert('RGB').resize((1280,720),N)
 street=Image.open(ROOT/'assets/images/scene_street.png').convert('RGB').resize((1280,720),N)
 # Replace the distant skyline, not the pergola, lanterns, vines or dining set.
 # Ground-floor facade and pavement beyond a low garden fence, no roofs/horizon.
 backdrop=Image.new('RGB',(1280,720))
 wall=street.crop((0,350,1005,665)).resize((960,250),N)
 backdrop.paste(wall,(40,165))
 pavement=street.crop((0,651,1020,679)).resize((960,50),N)
 backdrop.paste(pavement,(40,365))
 openings=[[(103,175),(959,175),(959,382),(103,382)],
           [(103,360),(284,360),(284,410),(68,422)]]
 mask=Image.new('L',im.size);d=ImageDraw.Draw(mask)
 for poly in openings:d.polygon(poly,fill=255)
 # Preserve green foliage and the gold lanterns inside the openings.
 p=im.load();m=mask.load()
 for y in range(170,425):
  for x in range(40,990):
   r,g,b=p[x,y]
   if g>r*1.03:m[x,y]=0
 original=im.copy()
 im.paste(backdrop,(0,0),mask)
 # Restore whole painted lantern silhouettes, not isolated yellow pixels.
 lampmask=Image.new('L',im.size);ld=ImageDraw.Draw(lampmask)
 for cx,top,bottom,radius in ((375,190,252,16),(418,231,280,12),(455,160,244,20),
     (586,201,263,15),(640,141,239,22),(640,239,283,12),
     (695,209,262,14),(827,156,245,22),(870,231,280,12),(905,192,253,17)):
  ld.polygon([(cx,top),(cx+radius,top+16),(cx+radius,bottom-13),
              (cx,bottom),(cx-radius,bottom-13),(cx-radius,top+16)],fill=255)
 for x,y0,y1 in ((375,160,195),(418,205,236),(586,139,207),(695,138,215),(870,207,237),(905,163,198)):
  ld.rectangle((x-1,y0,x+1,y1),fill=255)
 im.paste(original,(0,0),lampmask)
 # Actual painted ground-floor gate on the right, with street-level threshold.
 gate=street.crop((1008,285,1280,678)).resize((280,362),N)
 im.paste(gate,(1000,204))
 # Door plus its architectural surround, never a free-floating door rectangle.
 door=street.crop((516,333,760,655)).resize((164,288),N)
 im.paste(door,(0,282))
 original=Image.open(ROOT/'assets/references/terrace-before-grounding.png').convert('RGB').resize((1280,720),N)
 # The existing planter is in front of the new ground-floor wall.
 im.paste(original.crop((0,550,184,720)),(0,550))
 # Keep nearest-neighbour pixel density consistent with the other room art.
 im=im.resize((640,360),N).resize((1280,720),N)
 im.save(ROOT/'assets/images/scene_terrace.png')
if __name__=='__main__':main()
