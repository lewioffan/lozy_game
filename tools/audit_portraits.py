"""A visual reference for whole-body proportions, palette and rendering density."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame
from characters import create_characters,CAST_ASSETS


def main():
    pygame.init();pygame.display.set_mode((1,1));cast=create_characters()
    surface=pygame.Surface((1500,760));surface.fill((29,39,43));font=pygame.font.Font(None,20)
    for i,key in enumerate(CAST_ASSETS):
        image=cast[key].full;bounds=image.get_bounding_rect(min_alpha=10)
        image=image.subsurface(bounds);image=pygame.transform.scale(image,(round(image.get_width()*310/image.get_height()),310))
        x=(i%8)*185;y=(i//8)*380
        surface.blit(image,(x+(180-image.get_width())//2,y+30))
        surface.blit(font.render(key,True,(230,224,206)),(x+10,y+4))
    path=Path(__file__).resolve().parents[1]/'docs/portrait-comparison.png'
    pygame.image.save(surface,str(path));print(path)
    pygame.quit()


if __name__=='__main__':main()
