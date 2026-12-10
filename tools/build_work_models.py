"""Bake kitchen model idle and four restrained walk phases as separate PNGs."""
import os,sys
from pathlib import Path
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import pygame
from animation import walk_frame
pygame.init();pygame.display.set_mode((1,1))
for key in ('heroine','morris'):
 image=pygame.image.load(str(ROOT/'assets/images'/f'{key}_full.png')).convert_alpha();image=image.subsurface(image.get_bounding_rect())
 ratio=min(144/image.get_width(),264/image.get_height())
 image=pygame.transform.scale(image,(round(image.get_width()*ratio),round(image.get_height()*ratio)))
 canvas=pygame.Surface((160,280),pygame.SRCALPHA);canvas.blit(image,image.get_rect(midbottom=(80,276)))
 for phase in range(4 if key=='heroine' else 1):
  frame=walk_frame(canvas,phase)
  if phase==2:
   frame=pygame.Surface(canvas.get_size(),pygame.SRCALPHA);frame.blit(canvas,(0,-1))
  pygame.image.save(frame,str(ROOT/'assets/images'/f'{key}_work_{phase}.png'))
print('Baked 4 Delone walk frames and Morris kitchen model')
pygame.quit()
