"""Walkable rooms, proximity-only exits and furniture shared by mouse and E interaction."""
import pygame
from fonts import get_font
from room_art import room_background, furniture, WOOD, INK, BRASS, CREAM

NAMES = {'hall': 'Обеденный зал', 'terrace': 'Терраса',
         'corridor': 'Коридор к кухне', 'kitchen': 'Кухня'}
# Rectangles are visible interaction zones, not invisible screen-edge teleports.
DOORS = {
    'hall': [('terrace', (25, 510, 145, 85)), ('corridor', (25, 265, 145, 85))],
    'terrace': [('hall', (25, 510, 145, 85))],
    'corridor': [('hall', (25, 510, 145, 85)), ('kitchen', (1100, 390, 145, 85))],
    'kitchen': [('corridor', (1080, 570, 165, 65))],
}


def guest_room(visitor):
    return 'terrace' if visitor.chair_index >= 4 else 'hall'


def staff(room, keys):
    return {'hall': [(keys[0], 300, 315), (keys[1], 980, 450), ('atsuko', 1110, 335)],
            'corridor': [('olli', 630, 330)],
            'kitchen': [('morris', 720, 450)], 'terrace': [('konrard', 1020, 325)]}[room]


ROOM_LIGHT={'hall':(255,240,222),'terrace':(233,234,255),
            'corridor':(243,237,220),'kitchen':(244,255,239)}

def tables(room, chairs):
    from scenic_objects import table_bounds
    return table_bounds(room)


def draw_room(surface,room,chairs):
    surface.blit(room_background(room),(0,0))


def draw_exit_hints(surface,room,player):
    for destination,bounds in DOORS[room]:
        rect=pygame.Rect(bounds)
        if pygame.Vector2(player.x,player.y).distance_to(rect.center)<=105:
            center=rect.center
            pygame.draw.circle(surface,(20,37,38),center,16)
            label=get_font('ui',17).render('E',True,CREAM)
            surface.blit(label,label.get_rect(center=center))


def move_player(player, dx, dy, dt, obstacles):
    direction = pygame.Vector2(dx, dy)
    if not direction.length_squared():
        return False
    direction = direction.normalize() * min(dt, 100) * .28
    for axis, delta in [('x', direction.x), ('y', direction.y)]:
        value = getattr(player, axis)
        setattr(player, axis, value + delta)
        player.x = max(25, min(1250, player.x))
        player.y = max(280, min(630, player.y))
        body = pygame.Rect(player.x - 12, player.y + 12, 24, 16)
        if any(body.colliderect(rect) for rect in obstacles):
            setattr(player, axis, value)
    player.move_to(player.x, player.y)
    player.rect.topleft = (player.x, player.y)
    return True
