"""Render the actual game atlas with common head/neck/foot guides for review."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame
from characters import create_characters,CAST_ASSETS,GUEST_POOL
from sprite_style import HEAD_RECT,BODY_RECT,FOOT_LINE,HEAD_CUT


def main():
    pygame.init();pygame.display.set_mode((1,1))
    cast=create_characters();keys=list(CAST_ASSETS)+list(GUEST_POOL)
    surface=pygame.Surface((1000,420));surface.fill((28,37,42))
    font=pygame.font.Font(None,18)
    for i,key in enumerate(keys):
        x=(i%10)*100;y=(i//10)*140
        image=cast[key].world_chibi
        assert image.get_size()==(40,52)
        surface.blit(pygame.transform.scale(image,(80,104)),(x+10,y+23))
        for line,color in [(2,(86,104,118)),(HEAD_RECT.bottom,(183,153,95)),(FOOT_LINE,(112,157,127))]:
            pygame.draw.line(surface,color,(x+5,y+23+line*2),(x+95,y+23+line*2))
        surface.blit(font.render(key,True,(226,230,217)),(x+5,y+4))
    path=Path(__file__).resolve().parents[1]/'docs/chibi-proportions.png'
    pygame.image.save(surface,str(path));print(path)
    print(f'{len(keys)} actors; canvas 40x52; head {HEAD_RECT.size}; body {BODY_RECT.size}; foot line {FOOT_LINE}')
    pygame.quit()


if __name__=='__main__':main()
