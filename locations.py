"""Walkable rooms, visible doors and furniture shared by mouse and E interaction."""
import pygame
from fonts import get_font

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
    return 'terrace' if visitor.chair_index >= 12 else 'hall'


def staff(room, keys):
    return {'hall': [(keys[0], 450, 225), (keys[1], 580, 225), ('atsuko', 1020, 220)],
            'corridor': [('olli', 630, 280)],
            'kitchen': [('morris', 760, 240)], 'terrace': [('konrard', 1020, 225)]}[room]


def tables(room, chairs):
    indices = range(12) if room == 'hall' else range(12, 18) if room == 'terrace' else []
    return [(i, pygame.Rect(chairs[i][0] - 42, chairs[i][1] + 12, 84, 40)) for i in indices]


def draw_room(surface, room, chairs):
    floor = {'hall': (65, 48, 55), 'terrace': (65, 92, 83),
             'corridor': (58, 59, 75), 'kitchen': (77, 91, 97)}[room]
    surface.fill(floor)
    pygame.draw.rect(surface, (30, 34, 45), (0, 140, 1280, 110))
    for x in range(0, 1280, 80):
        pygame.draw.line(surface, tuple(max(0, c - 8) for c in floor), (x, 250), (x, 665))
    for y in range(250, 665, 65):
        pygame.draw.line(surface, tuple(max(0, c - 8) for c in floor), (0, y), (1280, y))
    font = get_font('ui', 16)
    surface.blit(get_font('ui', 28, True).render(NAMES[room], True, (239, 217, 157)), (40, 165))
    if room == 'terrace':
        for x in range(240, 1250, 180):
            pygame.draw.rect(surface, (125, 108, 82), (x, 245, 12, 35))
            pygame.draw.circle(surface, (45, 133, 89), (x + 6, 230), 27)
    if room == 'kitchen':
        pygame.draw.rect(surface, (160, 172, 174), (300, 190, 730, 75), border_radius=12)
        for x in (360, 450):
            pygame.draw.circle(surface, (35, 43, 48), (x, 225), 22, 5)
        pygame.draw.rect(surface, (168, 175, 173), (410, 420, 480, 60), border_radius=10)
        surface.blit(font.render('РАЗДАЧА · E / клик — заказы', True, (25, 35, 45)), (480, 440))
    if room == 'corridor':
        for x in (290, 440, 790, 940):
            pygame.draw.rect(surface, (101, 85, 83), (x, 180, 80, 100), border_radius=5)
        surface.blit(font.render('Раздевалка · шкафчики персонала', True, (230, 220, 200)), (470, 185))
    for i, rect in tables(room, chairs):
        cx, cy = chairs[i]
        pygame.draw.ellipse(surface, (110, 76, 87), (cx - 24, cy - 12, 48, 32))
        pygame.draw.ellipse(surface, (143, 107, 75), rect)
        pygame.draw.ellipse(surface, (213, 190, 139), rect, 2)
        pygame.draw.circle(surface, (237, 226, 201), rect.center, 11)
        surface.blit(font.render(str(i + 1), True, (245, 230, 182)), (rect.x, rect.bottom + 2))
    for destination, bounds in DOORS[room]:
        rect = pygame.Rect(bounds)
        pygame.draw.rect(surface, (39, 50, 57), rect, border_radius=8)
        pygame.draw.rect(surface, (202, 178, 121), rect, 2, border_radius=8)
        label = font.render(NAMES[destination], True, (245, 229, 189))
        surface.blit(label, label.get_rect(center=rect.center))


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
