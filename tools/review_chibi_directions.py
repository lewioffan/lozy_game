"""Show actual cached left/right render frames of every world actor."""
import os,sys
from pathlib import Path
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame
from characters import create_characters,CAST_ASSETS,GUEST_POOL

def main():
 pygame.init();pygame.display.set_mode((1,1));cast=create_characters();keys=list(CAST_ASSETS)+list(GUEST_POOL)
 sheet=pygame.Surface((1040,640));sheet.fill((35,39,40));font=pygame.font.Font(None,18)
 for i,key in enumerate(keys):
  x=i%5*208;y=i//5*160;char=cast[key]
  sheet.blit(font.render(key+'    L / R',True,(234,219,190)),(x+4,y+2))
  char.draw_chibi_centered(sheet,x+52,y+114,.1,facing='left')
  char.draw_chibi_centered(sheet,x+156,y+114,.1,facing='right')
 pygame.image.save(sheet,str(Path(__file__).resolve().parents[1]/'docs/chibi-directions-review.png'))
 pygame.quit()
if __name__=='__main__':main()
