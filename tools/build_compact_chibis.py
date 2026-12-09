"""Hand-built short pixel bodies for Ollie and Iva, retaining approved faces."""
import os
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
import pygame
from pathlib import Path
pygame.init();pygame.display.set_mode((1,1));root=Path(__file__).resolve().parents[1]/'assets/images'
for key in ['olli','iva']:
 im=pygame.image.load(str(root/f'{key}_full.png')).convert_alpha();b=im.get_bounding_rect(min_alpha=10)
 head=im.subsurface((b.x,b.y,b.w,int(b.h*.19))).copy();head=head.subsurface(head.get_bounding_rect(min_alpha=10));ratio=min(51/head.get_width(),47/head.get_height());head=pygame.transform.scale(head,(int(head.get_width()*ratio),int(head.get_height()*ratio)))
 s=pygame.Surface((80,106),pygame.SRCALPHA);ink=(29,26,39);white=(229,224,219);vest=(43,39,51);skin=(231,196,178)
 if key=='iva':pygame.draw.rect(s,(31,27,41),(21,25,38,59),border_radius=9)
 pygame.draw.rect(s,ink,(26,50,29,36),border_radius=6);pygame.draw.rect(s,white,(27,51,27,29),border_radius=5)
 pygame.draw.polygon(s,vest,[(31,51),(40,62),(49,51),(53,82),(27,82)])
 pygame.draw.line(s,(100,91,103),(40,64),(40,80),1)
 for y in (67,73,79):pygame.draw.rect(s,(179,165,131),(40,y,2,2))
 for x in (21,53):
  pygame.draw.rect(s,ink,(x,54,7,28),border_radius=3);pygame.draw.rect(s,white,(x+1,55,5,20),border_radius=2);pygame.draw.rect(s,skin,(x+1,76,5,6),border_radius=2)
 for x in (29,44):
  pygame.draw.rect(s,ink,(x,82,8,16));pygame.draw.rect(s,(66,57,64),(x-2,95,11,5))
 if key=='olli':pygame.draw.rect(s,(112,42,61),(51,71,11,18));pygame.draw.line(s,(177,90,104),(55,73),(55,87),2)
 s.blit(head,head.get_rect(midbottom=(40,55)))
 pygame.image.save(pygame.transform.scale(s,(400,530)),str(root/f'{key}_chibi.png'))
pygame.quit()
