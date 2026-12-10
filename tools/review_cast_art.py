"""Review every shipped actor/portrait/state on light, dark and restaurant art."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame
from tools.unify_cast_art import active_assets
from tools.part1_art import report
ROOT=Path(__file__).resolve().parents[1]

def main():
 pygame.init();pygame.display.set_mode((1,1))
 entries=active_assets();audit={};font=pygame.font.Font(None,17)
 room=pygame.image.load(str(ROOT/'assets/images/scene_foyer.png'))
 for kind in ('full','chibi'):
  names=[n for n,(_,k) in entries.items() if (k=='full')==(kind=='full')]
  cw,ch=(144,228) if kind=='full' else (144,164)
  sheet=pygame.Surface((cw*3*4,((len(names)+3)//4)*ch));sheet.fill((55,50,44))
  for i,name in enumerate(names):
   image=pygame.image.load(str(ROOT/'assets/images'/name)).convert_alpha();audit[name]=report(image)
   x=i%4*cw*3;y=i//4*ch
   for j,color in enumerate(((246,243,231),(24,31,34),None)):
    rect=pygame.Rect(x+j*cw,y,cw,ch-20)
    if color:sheet.fill(color,rect)
    else:sheet.blit(pygame.transform.scale(room,rect.size),rect)
    target=pygame.transform.scale(image,(96,192) if kind=='full' else (104,136))
    sheet.blit(target,target.get_rect(midbottom=(rect.centerx,rect.bottom-4)))
   sheet.blit(font.render(name,True,(250,234,201)),(x+3,y+ch-18))
  pygame.image.save(sheet,str(ROOT/f'docs/cast-review-{kind}.png'))
 (ROOT/'docs/cast-edge-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
 print('Reviewed',len(audit),'active images; edge flags:',sum(r['exposed_white']+r['exposed_purple']+r['pure_magenta_pixels'] for r in audit.values()))
 pygame.quit()

if __name__=='__main__':main()
