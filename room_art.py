"""Painted room art and invisible collision footprints; no synthetic furniture."""
from functools import lru_cache
from pathlib import Path
import pygame

INK=(28,29,38)
WOOD=(92,62,57)
BRASS=(180,144,84)
CREAM=(226,210,173)


def furniture(room):
    from scenic_objects import objects
    fixed={'terrace':[(0,280,1280,110)],'street':[(0,280,1280,330)], 'upstairs':[(210,280,850,140)],'kitchen':[(0,280,1280,120)],'corridor':[(0,280,1280,80)]}
    return [pygame.Rect(r) for r in fixed.get(room,[])]+[pygame.Rect(o.footprint) for o in objects(room) if not o.key.startswith('table_')]


@lru_cache(maxsize=24)
def room_background(room):
    if room.startswith('staff_room_') or room=='back_office':room='staff_room'
    surface=pygame.transform.scale(pygame.image.load(str(Path(__file__).parent/'assets/images'/f'scene_{room}.png')),(1280,720))
    return surface
