"""Remove magenta chroma-key background, preserving opaque clothing and skin.

Usage: python tools/prepare_sprites.py assets/images/name.png [...]
"""
import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import sys
import pygame


def clean_sprite(image):
    image = image.convert_alpha()
    for x in range(image.get_width()):
        for y in range(image.get_height()):
            r, g, b, a = image.get_at((x, y))
            if not a:
                continue
            if r > 180 and b > 180 and g < 130:
                image.set_at((x, y), (0, 0, 0, 0))
    return image


if __name__ == '__main__':
    pygame.init()
    pygame.display.set_mode((1, 1))
    for path in sys.argv[1:]:
        pygame.image.save(clean_sprite(pygame.image.load(path)), path)
    pygame.quit()
