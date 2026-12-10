"""Decontaminate exposed light matte, protecting enclosed eyes and white shirts."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from pathlib import Path
import pygame


def repair(image):
    mask=pygame.mask.from_surface(image,20)
    for component in mask.connected_components():
        if component.count()<10:
            for x,y in component.outline():image.set_at((x,y),(0,0,0,0))
            continue
        for x,y in component.outline():
            r,g,b,a=image.get_at((x,y))
            if a<100:image.set_at((x,y),(0,0,0,0));continue
            if min(r,g,b)>155 and max(r,g,b)-min(r,g,b)<55:
                # A dark pixel-art outline, not white background on antialias edges.
                candidates=[]
                for dx,dy in ((-2,0),(2,0),(0,-2),(0,2),(-3,0),(3,0),(0,3)):
                    px,py=x+dx,y+dy
                    if 0<=px<image.get_width() and 0<=py<image.get_height():
                        c=image.get_at((px,py))
                        if c.a>180 and max(c.r,c.g,c.b)<150:candidates.append(c)
                c=min(candidates,key=lambda c:c.r+c.g+c.b) if candidates else (80,62,78,255)
                image.set_at((x,y),(c[0],c[1],c[2],a))
    return image


if __name__=='__main__':
    pygame.init();pygame.display.set_mode((1,1))
    root=Path(__file__).resolve().parents[1]/'assets/images'
    for name in ('heroine_full.png','heroine_chibi.png','heroine_worried.png','heroine_relief.png'):
        path=root/name;image=repair(pygame.image.load(str(path)).convert_alpha());pygame.image.save(image,str(path))
    pygame.quit()
