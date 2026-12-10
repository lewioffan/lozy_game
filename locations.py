"""Walkable rooms, visible doors and furniture shared by mouse and E interaction."""
import pygame
from fonts import get_font
from room_art import room_background, draw_table, furniture, WOOD, INK, BRASS, CREAM

NAMES = {'hall': 'Обеденный зал', 'terrace': 'Терраса',
         'corridor': 'Коридор к кухне', 'kitchen': 'Кухня'}
# Rectangles are visible interaction zones, not invisible screen-edge teleports.
DOORS = {
    'hall': [('terrace', (25, 510, 145, 85)), ('corridor', (25, 265, 145, 85))],
    'terrace': [('hall', (25, 510, 145, 85))],
    'corridor': [('hall', (25, 510, 145, 85)), ('kitchen', (1080, 270, 165, 85))],
    'kitchen': [('corridor', (25, 510, 145, 85))],
}


def guest_room(visitor):
    return 'terrace' if visitor.chair_index >= 4 else 'hall'


def staff(room, keys):
    return {'hall': [(keys[0], 300, 315), (keys[1], 900, 320), ('atsuko', 1110, 315)],
            'corridor': [('olli', 630, 330)],
            'kitchen': [('morris', 760, 260)], 'terrace': [('konrard', 1020, 325)]}[room]


ROOM_LIGHT={'hall':(255,240,222),'terrace':(233,234,255),
            'corridor':(243,237,220),'kitchen':(244,255,239)}

def tables(room, chairs):
    indices = range(4) if room == 'hall' else range(4, 6) if room == 'terrace' else []
    return [(i, pygame.Rect(chairs[i][0] - 64, chairs[i][1] + 12, 128, 62)) for i in indices]


def draw_room(surface, room, chairs):
    surface.blit(room_background(room),(0,0))
    font=get_font('ui',16)
    title=get_font('ui',25,True).render(NAMES[room],True,CREAM)
    plaque=pygame.Rect(24,153,title.get_width()+30,39)
    pygame.draw.rect(surface,INK,plaque)
    pygame.draw.rect(surface,BRASS,plaque,2)
    surface.blit(title,(39,160))
    for i,rect in tables(room,chairs):
        cx,cy=chairs[i]
        pygame.draw.rect(surface,INK,(cx-24,cy-13,48,33),border_radius=9)
        pygame.draw.rect(surface,(99,49,68),(cx-20,cy-10,40,27),border_radius=7)
        pygame.draw.rect(surface,BRASS,(cx-24,cy-13,48,33),1,border_radius=9)
        draw_table(surface,rect,i+1)
        surface.blit(font.render(str(i+1),True,CREAM),(rect.x,rect.bottom+5))
    if room=='kitchen':
        label=font.render('РАЗДАЧА · E / клик',True,CREAM)
        surface.blit(label,label.get_rect(center=(650,452)))
    for destination,bounds in DOORS[room]:
        rect=pygame.Rect(bounds)
        pygame.draw.rect(surface,INK,rect.inflate(8,8))
        pygame.draw.rect(surface,WOOD,rect)
        pygame.draw.rect(surface,BRASS,rect,2)
        pygame.draw.rect(surface,(51,69,60),rect.inflate(-15,-15))
        pygame.draw.line(surface,BRASS,(rect.right-13,rect.centery+13),(rect.right-13,rect.centery+23),3)
        label=get_font('ui',14).render(NAMES[destination],True,CREAM)
        surface.blit(label,label.get_rect(center=rect.center))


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
