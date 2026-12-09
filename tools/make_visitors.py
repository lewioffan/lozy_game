"""Draw anonymous pixel guests with faces and seated-scale chibi proportions."""
import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
from pathlib import Path
import pygame


def visitor_token(coat, hair, skin, variant):
    s = pygame.Surface((40, 56), pygame.SRCALPHA)
    ink = (31, 30, 44)
    # Large head, compact body, short legs; no named character's portrait reused.
    pygame.draw.rect(s, ink, (9, 3, 22, 24), border_radius=8)
    pygame.draw.rect(s, hair, (10, 4, 20, 22), border_radius=7)
    pygame.draw.rect(s, skin, (12, 11, 16, 14), border_radius=5)
    pygame.draw.rect(s, hair, (11, 6, 18, 9), border_radius=4)
    pygame.draw.rect(s, hair, (11, 12, 4, 7))
    for x in (16, 24):
        pygame.draw.rect(s, ink, (x, 17, 2, 3))
    pygame.draw.rect(s, (161, 101, 91), (19, 22, 3, 1))
    pygame.draw.rect(s, ink, (10, 27, 20, 18), border_radius=4)
    pygame.draw.rect(s, coat, (11, 28, 18, 16), border_radius=3)
    pygame.draw.polygon(s, (235, 222, 200), [(16,28), (24,28), (20,36)])
    pygame.draw.rect(s, skin, (8, 33, 4, 9), border_radius=2)
    pygame.draw.rect(s, skin, (28, 33, 4, 9), border_radius=2)
    for x in (13, 22):
        pygame.draw.rect(s, ink, (x, 44, 5, 9))
        pygame.draw.rect(s, (64, 57, 64), (x-1, 51, 7, 3))
    if variant == 0:
        for x in (14, 22):
            pygame.draw.rect(s, ink, (x, 16, 5, 5), 1)
        pygame.draw.line(s, ink, (19,18), (22,18))
    if variant == 1:
        pygame.draw.rect(s, (166, 108, 144), (10, 6, 20, 3))
    return s


if __name__ == '__main__':
    pygame.init()
    root = Path(__file__).resolve().parents[1] / 'build/visitor-fallback'
    root.mkdir(parents=True, exist_ok=True)
    for i, (key, coat, hair, skin) in enumerate([
        ('trade', (100,151,139), (87,62,51), (225,184,153)),
        ('night', (128,112,167), (40,37,58), (226,196,179)),
        ('island', (190,128,78), (93,53,36), (175,122,85)),
    ]):
        image = visitor_token(coat, hair, skin, i)
        pygame.image.save(pygame.transform.scale(image, (240,336)), str(root/f'visitor_{key}_chibi.png'))
        pygame.image.save(pygame.transform.scale(image, (400,560)), str(root/f'visitor_{key}.png'))
    pygame.quit()
