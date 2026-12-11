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


# Two stair interaction zones share the upstairs landing, with reciprocal arrivals.
NAMES.update(foyer='Прихожая',street='Улица',upstairs='Этаж работников')
DOORS['hall'].append(('foyer',(1100,510,145,85)))
DOORS['kitchen'].append(('foyer',(920,570,130,65)))
DOORS['terrace'].append(('street',(1100,510,145,85)))
DOORS.update({
 'street':[('foyer',(580,610,125,40)),('terrace',(1090,610,140,40))],
 'foyer':[('hall',(140,410,130,85)),('kitchen',(1100,450,130,85)),
          ('street',(440,555,130,65)),('upstairs',(420,400,115,75)),('upstairs',(910,450,115,75))],
 'upstairs':[('foyer',(100,520,115,75)),('foyer',(1090,520,115,75))],
})
for index in range(1,5):
 key=f'staff_room_{index}'
 NAMES[key]=f'Комната работников {index}'
 DOORS['upstairs'].append((key,(270+(index-1)*210,440,95,70)))
 DOORS[key]=[('upstairs',(120,500,130,85))]

NAMES['back_office']='Служебная комната'
DOORS['foyer'].append(('back_office',(690,285,100,65)))
DOORS['corridor']=[('hall',(100,430,130,85)),('kitchen',(1100,450,145,85))]
DOORS['kitchen']=[('corridor',(1090,500,135,80)),('foyer',(900,400,115,70))]
DOORS['back_office']=[('foyer',(120,500,130,85))]


def guest_room(visitor):
    return 'terrace' if visitor.chair_index >= 4 else 'hall'


def staff(room, keys):
    return {'hall': [(keys[0], 300, 315), (keys[1], 980, 450), ('atsuko', 1110, 315)],
            'corridor': [('olli', 630, 360)],
            'kitchen': [('morris', 720, 380)], 'terrace': [('konrard', 1020, 325)]}.get(room,[])


ROOM_LIGHT={'hall':(255,240,222),'terrace':(233,234,255),
            'corridor':(243,237,220),'kitchen':(244,255,239)}

ROOM_LIGHT.update({key:(250,240,220) for key in NAMES if key not in ROOM_LIGHT})


def tables(room, chairs):
    from scenic_objects import table_bounds
    return table_bounds(room)


def draw_room(surface,room,chairs):
    surface.blit(room_background(room),(0,0))


def draw_exit_hints(surface,room,player):
    # Doors/stairs are painted in the room. No floating E circles.
    return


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


def station_note(key,room,name):
    """Observed work staging, not undiscovered personal biography."""
    if key=='atsuko':return 'Ацуко работает за баром: передаю ей напитки и забираю готовый поднос здесь.'
    if key=='morris':return 'Моррис у кухонной раздачи: сверяет блюда перед подачей.'
    if key=='konrard':return 'Конрард дежурит у террасы: отсюда виден отдельный уличный вход.'
    if key=='olli' and room=='corridor':return 'Олли проверяет проход между залом и кухней; здесь можно уточнить рабочий вопрос.'
    if room=='hall':return name+' сегодня в зале: у каждого свой участок, поэтому не нужно звать всех к одному столику.'
    return name+' здесь для рабочего разговора. Личные вопросы оставлю до подходящего момента.'
