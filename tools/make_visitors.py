"""Anonymous, deliberately generic visitor tokens, never named cast portraits."""
import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
from pathlib import Path
import pygame
pygame.init()
root = Path(__file__).resolve().parents[1]
for key, color in [('trade', (127, 161, 150)), ('night', (138, 143, 183)),
                   ('island', (191, 149, 106))]:
    small = pygame.Surface((64, 80), pygame.SRCALPHA)
    pygame.draw.circle(small, (31, 30, 44), (32, 24), 18)
    pygame.draw.circle(small, color, (32, 24), 15)
    pygame.draw.rect(small, (31, 30, 44), (12, 44, 40, 28), border_radius=8)
    pygame.draw.rect(small, color, (15, 47, 34, 22), border_radius=6)
    pygame.draw.polygon(small, (239, 226, 201), [(25, 46), (39, 46), (32, 57)])
    pygame.image.save(pygame.transform.scale(small, (640, 800)),
                      str(root / 'assets/images' / f'visitor_{key}.png'))
pygame.quit()
