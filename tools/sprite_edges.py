"""Conservative matte cleanup: boundary pixels only, including closed holes."""
def clean_edges(image):
 image=image.convert('RGBA').copy();src=image.copy();p=src.load();w,h=src.size
 for y in range(h):
  for x in range(w):
   r,g,b,a=p[x,y]
   if not a:continue
   white=min(r,g,b)>190 and max(r,g,b)-min(r,g,b)<30
   purple=min(r,b)>85 and min(r,b)>max(1,g)*1.65 and abs(r-b)<85
   if (white or purple) and any(not(0<=x+dx<w and 0<=y+dy<h) or not p[x+dx,y+dy][3]
      for dx,dy in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1))):
    image.putpixel((x,y),(42,32,31,a))
 return image
