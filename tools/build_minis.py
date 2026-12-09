"""Build consistent compact in-game tokens from approved portraits.

Usage: python tools/build_minis.py [--compact] name [...]
--compact keeps the head/neck region and compresses the long adult torso/legs,
producing approximately four-head-tall sprites without a bobblehead silhouette.
Other tokens are reduced full-body art, not separately generated chibi drawings.
"""
import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import sys
from pathlib import Path
import pygame


def mini_from_portrait(image, compact=False):
    bounds = image.get_bounding_rect(min_alpha=10)
    image = image.subsurface(bounds).copy()
    if compact:
        split = max(1, int(image.get_height() * .18))
        body_height = split * 3
        result = pygame.Surface((image.get_width(), split + body_height), pygame.SRCALPHA)
        result.blit(image.subsurface((0, 0, image.get_width(), split)), (0, 0))
        body = image.subsurface((0, split, image.get_width(), image.get_height() - split))
        result.blit(pygame.transform.scale(body, (image.get_width(), body_height)), (0, split))
        image = result
    width = max(1, int(image.get_width() * 640 / image.get_height()))
    result = pygame.Surface((width + 32, 672), pygame.SRCALPHA)
    result.blit(pygame.transform.scale(image, (width, 640)), (16, 16))
    return result


if __name__ == '__main__':
    pygame.init()
    pygame.display.set_mode((1, 1))
    compact = '--compact' in sys.argv
    root = Path(__file__).resolve().parents[1] / 'assets/images'
    for key in [arg for arg in sys.argv[1:] if arg != '--compact']:
        image = pygame.image.load(str(root / f'{key}_full.png')).convert_alpha()
        pygame.image.save(mini_from_portrait(image, compact), str(root / f'{key}_chibi.png'))
    pygame.quit()
