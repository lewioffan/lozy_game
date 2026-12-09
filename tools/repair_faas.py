"""Remove bright hair matte and purple edge spill without touching skin/clothes."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from pathlib import Path
import sys
import pygame
if __package__ in (None,''):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.finish_generated import finish_image


def repair(image,chibi=False):
    image=finish_image(image)
    b=image.get_bounding_rect(min_alpha=10)
    # Only near-neutral white in the hair zone: keep warm skin, eye whites
    # and every light flower on the shirt outside this zone.
    hair=pygame.Rect(b.x,b.y,b.w,int(b.h*(.38 if chibi else .19)))
    face=pygame.Rect(b.x+int(b.w*.15),b.y+int(b.h*.055),int(b.w*.39),int(b.h*.25))
    for y in range(hair.top,hair.bottom):
        for x in range(hair.left,hair.right):
            r,g,blue,a=image.get_at((x,y))
            if a and min(r,g,blue)>180 and max(r,g,blue)-min(r,g,blue)<24 and not face.collidepoint(x,y):
                image.set_at((x,y),(0,0,0,0))
    # Desaturate residual purple only along exposed outlines, never interior.
    outline=pygame.mask.from_surface(image,10).outline()
    for x,y in outline:
        r,g,blue,a=image.get_at((x,y))
        if r>g*1.3 and blue>g*1.3 and abs(r-blue)<75:
            shade=min(65,(r+g+blue)//3)
            image.set_at((x,y),(shade,shade,shade+3,a))
    return image


if __name__=='__main__':
    pygame.init();pygame.display.set_mode((1,1))
    root=Path(__file__).resolve().parents[1]/'assets/images'
    for name in ('guest_hawaii_full.png','guest_hawaii_chibi.png','faas_amused.png'):
        path=root/name
        pygame.image.save(repair(pygame.image.load(str(path)).convert_alpha(),'chibi' in name),str(path))
    pygame.quit()
