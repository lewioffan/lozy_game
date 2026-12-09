"""Clean white matte from legacy exports without keying white clothing.

Only enclosed white components in the outer hair band are eligible; the face
and all clothing are protected. The large border-connected matte is removed.
"""
import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
from pathlib import Path
import pygame


def clean(image, chibi=False):
    image = image.convert_alpha()
    white = pygame.mask.from_threshold(image, (255, 255, 255, 255), (16, 16, 16, 1))
    remove = pygame.Mask(image.get_size())
    w, h = image.get_size()
    for point in [(0, 0), (w-1, 0), (0, h-1), (w-1, h-1)]:
        if white.get_at(point):
            remove.draw(white.connected_component(point), (0, 0))
    mask_image = remove.to_surface(surface=pygame.Surface(image.get_size(), pygame.SRCALPHA), setcolor=(255,255,255,0), unsetcolor=(255,255,255,255))
    image.blit(mask_image, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    bounds = image.get_bounding_rect(min_alpha=20)
    cutoff = bounds.y + int(bounds.height * (.46 if chibi else .18))
    face = pygame.Rect(bounds.x + int(bounds.width*.28), bounds.y + int(bounds.height*(.22 if chibi else .06)),
                       int(bounds.width*.44), int(bounds.height*.4))
    for component in white.connected_components(8):
        rect = component.get_bounding_rects()[0]
        if rect.bottom <= cutoff and not rect.colliderect(face):
            remove.draw(component, (0,0))
    image.blit(remove.to_surface(surface=pygame.Surface(image.get_size(), pygame.SRCALPHA), setcolor=(255,255,255,0), unsetcolor=(255,255,255,255)),
               (0,0), special_flags=pygame.BLEND_RGBA_MULT)
    return image


if __name__ == '__main__':
    pygame.init()
    pygame.display.set_mode((1,1))
    root = Path(__file__).resolve().parents[1] / 'assets/images'
    for key in ['heroine', 'guest_blue', 'guest_red', 'guest_hawaii']:
        for kind in ['full', 'chibi']:
            path = root / f'{key}_{kind}.png'
            pygame.image.save(clean(pygame.image.load(str(path)), kind == 'chibi'), str(path))
    pygame.quit()
