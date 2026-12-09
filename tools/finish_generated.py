"""Finish generated sprites without changing neutral assets.

Usage: python tools/finish_generated.py assets/images/character_emotion.png [...]
Clears magenta matte and thin saturated spill on its exposed edges. White clothes
and enclosed dark outlines remain intact; output always keeps an alpha channel.
"""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import sys
from pathlib import Path
import pygame
if __package__ in (None, ''):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.prepare_sprites import clean_sprite


def finish_image(image):
    image=clean_sprite(image)
    for _ in range(4):
        clear=[]
        for component in pygame.mask.from_surface(image,10).connected_components(8):
            for point in component.outline():
                r,g,b,a=image.get_at(point)
                if min(r,b)>70 and abs(r-b)<75 and g<min(r,b)*.65:
                    clear.append(point)
        for point in clear:
            image.set_at(point,(0,0,0,0))
        if not clear:
            break
    return image


if __name__=='__main__':
    pygame.init()
    pygame.display.set_mode((1,1))
    for filename in sys.argv[1:]:
        path=Path(filename)
        pygame.image.save(finish_image(pygame.image.load(str(path)).convert_alpha()),str(path))
    pygame.quit()
