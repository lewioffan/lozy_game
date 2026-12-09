"""Shared low-resolution interior art: jade woodwork, burgundy, brass and warm light.

Static scenery is cached. Furniture footprints are shared with movement logic;
props never cover the service doors or the main walking lanes.
"""
from functools import lru_cache
import pygame

INK = (28, 29, 38)
JADE = (44, 76, 69)
JADE_LIGHT = (67, 102, 86)
WOOD = (92, 62, 57)
WOOD_LIGHT = (132, 90, 71)
BRASS = (180, 144, 84)
CREAM = (226, 210, 173)
WINE = (109, 44, 62)


def furniture(room):
    return {
        'hall': [pygame.Rect(185,390,100,76), pygame.Rect(943, 264, 284, 32), pygame.Rect(1140, 320, 76, 70),
                 pygame.Rect(1140, 520, 76, 70)],
        'terrace': [pygame.Rect(993,550,90,54), pygame.Rect(1080, 350, 134, 115), pygame.Rect(270, 530, 90, 78)],
        'corridor': [pygame.Rect(420, 560, 420, 38), pygame.Rect(930, 520, 80, 72)],
        'kitchen': [pygame.Rect(900,310,90,46), pygame.Rect(410, 420, 480, 60), pygame.Rect(1020, 350, 190, 145)],
    }[room]


def panel(s, rect, color=JADE):
    pygame.draw.rect(s, INK, rect)
    inner = pygame.Rect(rect).inflate(-6,-6)
    pygame.draw.rect(s, color, inner)
    pygame.draw.rect(s, BRASS, inner, 2)


def pot(s, x, y, size=1):
    def rect(color, bounds):
        a,b,w,h = bounds
        pygame.draw.rect(s,color,(x+int(a*size),y+int(b*size),int(w*size),int(h*size)))
    rect(INK,(-27,2,54,38))
    rect(WOOD_LIGHT,(-22,4,44,29))
    rect(BRASS,(-25,2,50,6))
    rect(JADE_LIGHT,(-3,-66,6,69))
    for dx,dy in [(-23,-54),(8,-66),(-32,-30),(11,-42),(-14,-78)]:
        pygame.draw.ellipse(s, (58,104,73), (x+int(dx*size),y+int(dy*size),int(29*size),int(20*size)))
        pygame.draw.line(s,(96,131,80),(x,y),(x+int((dx+14)*size),y+int((dy+10)*size)),max(1,int(2*size)))


def lamp(s,x,y):
    pygame.draw.rect(s, INK, (x-5,y,10,60))
    pygame.draw.rect(s, BRASS,(x-3,y,6,54))
    pygame.draw.polygon(s, BRASS,[(x-25,y+16),(x+25,y+16),(x+17,y-9),(x-17,y-9)])
    pygame.draw.polygon(s, (240,204,130),[(x-20,y+12),(x+20,y+12),(x+13,y-6),(x-13,y-6)])
    pygame.draw.line(s,(255,230,175),(x-15,y+18),(x+15,y+18),3)


def window(s,x,y,w,h,night=True):
    panel(s,(x,y,w,h),WOOD)
    pygame.draw.rect(s,(43,51,76) if night else (119,144,142),(x+10,y+10,w-20,h-20))
    # Tiny buildings beyond the glass; no randomly changing scenery each frame.
    for i in range(6):
        bx=x+12+i*(w-24)//6
        by=y+h//2+(i%3)*9
        pygame.draw.rect(s,(37,43,59),(bx,by,(w-20)//6,h+y-10-by))
        for wy in range(by+8,y+h-15,18):
            pygame.draw.rect(s,(189,153,94),(bx+4,wy,4,6))
    pygame.draw.rect(s,BRASS,(x+w//2-2,y+6,4,h-12))
    pygame.draw.rect(s,WOOD_LIGHT,(x+6,y+h//2,w-12,4))
    pygame.draw.rect(s,WOOD_LIGHT,(x-5,y+h-3,w+10,8))


def shelf(s,x,y,w):
    pygame.draw.rect(s,INK,(x,y,w,10))
    pygame.draw.rect(s,WOOD_LIGHT,(x,y,w,5))
    pygame.draw.rect(s,BRASS,(x+15,y+10,5,12))
    pygame.draw.rect(s,BRASS,(x+w-20,y+10,5,12))


def bottle(s,x,y,color):
    pygame.draw.rect(s,INK,(x-6,y-24,12,25))
    pygame.draw.rect(s,color,(x-4,y-22,8,21))
    pygame.draw.rect(s,color,(x-2,y-31,4,10))
    pygame.draw.rect(s,CREAM,(x-3,y-11,6,6))


def base_floor(s,room):
    pygame.draw.rect(s, (59,54,58),(0,250,1280,470))
    if room == 'kitchen':
        for y in range(250,720,48):
            for x in range(0,1280,48):
                color=(92,110,105) if (x//48+y//48)%2 else (67,88,82)
                pygame.draw.rect(s,color,(x+2,y+2,44,44))
                pygame.draw.line(s,(112,122,111),(x+2,y+2),(x+44,y+2),2)
    else:
        for row,y in enumerate(range(250,720,42)):
            for x in range(-170,1280,170):
                offset=85 if row%2 else 0
                color = [(99,70,59),(108,77,63),(91,66,59)][(x//170+row)%3]
                if room=='terrace': color=tuple(int(c*.86) for c in color)
                pygame.draw.rect(s,color,(x+offset+2,y+2,166,38))
                pygame.draw.line(s,tuple(min(255,c+12) for c in color),(x+offset+8,y+8),(x+offset+155,y+8),2)
    pygame.draw.rect(s,INK,(0,244,1280,12))
    pygame.draw.rect(s,BRASS,(0,245,1280,3))


def wall(s):
    s.fill(INK)
    pygame.draw.rect(s,(39,58,55),(0,140,1280,110))
    for x in range(0,1280,80):
        panel(s,(x,190,80,60))
    pygame.draw.line(s,BRASS,(0,185),(1280,185),3)


def hall(s):
    for x in (285,650):
        window(s,x,145,150,98)
    for x in (490,860):lamp(s,x,170)
    # Fitted carpet, decorative only: the aisles remain walkable.
    pygame.draw.rect(s,WINE,(275,290,650,324))
    pygame.draw.rect(s,BRASS,(285,300,630,304),3)
    pygame.draw.rect(s,(139,67,76),(294,309,612,286),2)
    for x in range(305,910,48):
        pygame.draw.polygon(s,(151,98,87),[(x,303),(x+5,310),(x,317),(x-5,310)])
        pygame.draw.polygon(s,(151,98,87),[(x,587),(x+5,594),(x,601),(x-5,594)])
    # Back bar: shelving, bottles, glasses, brass rail and paneled jade front.
    panel(s,(930,142,310,102),WOOD)
    for y in (183,222):
        shelf(s,940,y,288)
        for i,x in enumerate(range(961,1220,32)):
            bottle(s,x,y-3,[(58,110,87),(137,58,67),(178,129,73)][i%3])
    panel(s,(943,250,284,46))
    pygame.draw.rect(s,(55,37,43),(932,245,305,18))
    pygame.draw.line(s,BRASS,(936,246),(1233,246),3)
    pygame.draw.line(s,BRASS,(955,286),(1213,286),4)
    for x in (1167,1184,1201):
        pygame.draw.ellipse(s,CREAM,(x,239,12,5))
        pygame.draw.line(s,CREAM,(x+6,239),(x+6,228),2)
    # Service cabinet: drawers, spare cutlery and a folded stack of napkins.
    panel(s,(185,390,100,76),JADE)
    pygame.draw.rect(s,WOOD_LIGHT,(180,384,110,12))
    for y in (408,438):
        pygame.draw.line(s,BRASS,(194,y+14),(276,y+14),2)
        pygame.draw.rect(s,BRASS,(226,y,18,3))
    for y in (378,381,384):pygame.draw.rect(s,CREAM,(203,y,35,3))
    for x in (255,262,269):pygame.draw.line(s,BRASS,(x,374),(x,386),2)
    pot(s,1178,357,1.15)
    pot(s,1178,557,1.15)


def terrace(s):
    pygame.draw.rect(s,(46,65,73),(0,140,1280,105))
    for x in range(0,1280,106):
        pygame.draw.rect(s,(36,47,63),(x+5,177-(x//106%3)*9,86,65))
        for wx in range(x+15,x+80,24):
            pygame.draw.rect(s,(164,136,86),(wx,202,6,8))
    pygame.draw.rect(s,WOOD_LIGHT,(0,235,1280,12))
    pygame.draw.line(s,BRASS,(0,235),(1280,235),3)
    for x in range(0,1280,60):pygame.draw.rect(s,WOOD,(x,192,7,55))
    # A timber pergola and a string of warm lanterns.
    pygame.draw.line(s,INK,(190,150),(1250,177),3)
    for i,x in enumerate(range(230,1260,125)):
        y=151+i*3
        pygame.draw.line(s,BRASS,(x,y),(x,y+16),2)
        pygame.draw.rect(s,(236,193,114),(x-5,y+15,12,16))
    for x in (300,650,1030):pot(s,x,241,.55)
    panel(s,(1080,360,134,105),WOOD)
    pygame.draw.rect(s,(94,52,67),(1088,374,118,73))
    for x in range(1096,1206,26):pygame.draw.line(s,(171,110,113),(x,378),(x,440),2)
    # Wicker basket and two folded blankets, within the same interaction bounds.
    pygame.draw.rect(s,WOOD_LIGHT,(993,550,90,54))
    for x in range(996,1080,8):pygame.draw.line(s,WOOD,(x,554),(x,601),2)
    for y in range(558,603,8):pygame.draw.line(s,BRASS,(995,y),(1080,y),2)
    pygame.draw.rect(s,WINE,(998,541,77,18))
    pygame.draw.line(s,CREAM,(1004,546),(1070,546),2)
    pygame.draw.rect(s,JADE_LIGHT,(1003,531,62,12))
    pot(s,310,568,1.2)
    # A folded parasol occupies the garden edge, not the center aisle.
    pygame.draw.line(s,BRASS,(1150,465),(1150,560),6)
    pygame.draw.polygon(s,(151,115,100),[(1150,360),(1126,481),(1174,481)])
    pygame.draw.ellipse(s,INK,(1125,555,50,12))


def corridor(s):
    pygame.draw.rect(s,WINE,(185,345,835,130))
    pygame.draw.rect(s,BRASS,(194,354,817,112),3)
    for x in (310,460,810,960):
        panel(s,(x,150,86,123),WOOD)
        pygame.draw.line(s,BRASS,(x+12,167),(x+74,167),2)
        for y in range(180,206,7):pygame.draw.line(s,INK,(x+15,y),(x+69,y),2)
        pygame.draw.rect(s,BRASS,(x+66,224,5,12))
        pygame.draw.rect(s,CREAM,(x+30,156,26,9))
    for x in (265,720,1060):lamp(s,x,166)
    # Bench, lower shelf and a neatly folded scarf.
    pygame.draw.rect(s,INK,(420,560,420,42))
    pygame.draw.rect(s,WOOD_LIGHT,(420,560,420,12))
    pygame.draw.rect(s,WOOD,(433,572,12,37))
    pygame.draw.rect(s,WOOD,(812,572,12,37))
    pygame.draw.line(s,BRASS,(440,590),(815,590),3)
    pygame.draw.rect(s,WINE,(685,553,92,14))
    pygame.draw.line(s,CREAM,(695,556),(765,556),2)
    # Staff noticeboard contains paper shapes, not a plot synopsis.
    panel(s,(1135,155,115,95),WOOD)
    for x,y in [(1147,168),(1201,173),(1175,211)]:
        pygame.draw.rect(s,CREAM,(x,y,32,24))
        pygame.draw.line(s,WOOD,(x+5,y+8),(x+26,y+8),2)
    pot(s,970,556,1.1)


def kitchen(s):
    for x in range(190,1260,42):
        for y in range(140,250,28):
            pygame.draw.rect(s,(121,138,127),(x,y,39,25))
    # Copper pans and crockery share the warm metal accents of the front rooms.
    shelf(s,285,183,700)
    for x in range(555,720,27):
        pygame.draw.rect(s,CREAM,(x,170,21,10))
        pygame.draw.line(s,WOOD_LIGHT,(x,177),(x+21,177),2)
    for x in (794,842,890,938):
        pygame.draw.line(s,BRASS,(x,148),(x,167),5)
        pygame.draw.circle(s,(151,98,65),(x,179),15)
        pygame.draw.circle(s,BRASS,(x,179),11,2)
    panel(s,(284,226,714,57),JADE)
    pygame.draw.rect(s,(158,169,157),(280,220,722,15))
    for x in (322,380):
        pygame.draw.ellipse(s,INK,(x,222,46,12))
        pygame.draw.ellipse(s,(100,113,104),(x+4,220,38,10),3)
    # Hood and a quiet glow from the oven.
    pygame.draw.polygon(s,(77,91,87),[(295,190),(425,190),(450,218),(275,218)])
    pygame.draw.line(s,BRASS,(278,216),(447,216),3)
    pygame.draw.rect(s,INK,(320,245,90,30))
    pygame.draw.rect(s,(164,98,59),(328,252,74,16))
    # Serving island uses precisely the clickable/collidable rectangle.
    panel(s,(410,420,480,60),JADE)
    pygame.draw.rect(s,(176,184,163),(404,410,492,19))
    pygame.draw.line(s,CREAM,(409,413),(889,413),3)
    for x in (457,500,543):
        for y in (401,405,409):pygame.draw.ellipse(s,CREAM,(x,y,34,7))
    pygame.draw.rect(s,WOOD_LIGHT,(720,394,101,19))
    for x in (734,754,777):pygame.draw.ellipse(s,(162,65,57),(x,390,12,9))
    for x in (800,811,821):pygame.draw.line(s,(71,122,73),(x,391),(x+8,406),3)
    # Recipe notebook on a narrow wooden trolley by the serving aisle.
    panel(s,(900,310,90,46),JADE)
    pygame.draw.rect(s,WOOD_LIGHT,(896,306,98,10))
    pygame.draw.polygon(s,CREAM,[(906,300),(941,297),(941,312),(906,314)])
    pygame.draw.polygon(s,(206,190,153),[(944,297),(981,300),(981,314),(944,312)])
    for y in (303,307):
        pygame.draw.line(s,WOOD,(912,y),(935,y-2),1)
        pygame.draw.line(s,WOOD,(951,y-2),(974,y),1)
    # Pantry and cold storage at the right wall.
    panel(s,(1020,350,190,145),JADE)
    pygame.draw.line(s,BRASS,(1115,354),(1115,488),3)
    for x in (1100,1126):pygame.draw.rect(s,BRASS,(x,395,5,32))
    for y in (360,476):pygame.draw.line(s,JADE_LIGHT,(1030,y),(1200,y),2)


@lru_cache(maxsize=4)
def room_background(room):
    from pathlib import Path
    surface=pygame.transform.scale(pygame.image.load(str(Path(__file__).parent/'assets'/'images'/f'scene_{room}.png')),(1280,720))
    # Fit scenic walls above the shared walking plane; no one walks through
    # the photographed cupboard perspective in the source painting.
    if room=='corridor':
        source=surface.copy()
        surface.blit(pygame.transform.scale(source.subsurface((0,0,1280,540)),(1280,280)),(0,0))
        surface.blit(pygame.transform.scale(source.subsurface((0,540,1280,180)),(1280,440)),(0,280))
    elif room=='kitchen':
        source=surface.copy()
        surface.blit(pygame.transform.scale(source.subsurface((0,0,1280,485)),(1280,280)),(0,0))
        floor=source.subsurface((500,565,480,145))
        surface.blit(pygame.transform.scale(floor,(1280,440)),(0,280))
    # Interactive objects remain at their shared collision/inspection footprints.
    if room=='hall':
        pot(surface,1178,360,.8)
        pot(surface,1178,560,.8)
        panel(surface,(185,390,100,76),WOOD)
        pygame.draw.rect(surface,BRASS,(195,400,80,4))
        for x in (205,235,265):pygame.draw.circle(surface,CREAM,(x,408),8)
    elif room=='terrace':
        pot(surface,315,570,.8)
        panel(surface,(1080,350,134,115),WOOD)
        panel(surface,(993,550,90,54),WOOD)
        for y in (550,558,566):pygame.draw.rect(surface,WINE,(998,y,80,6))
    elif room=='corridor':
        panel(surface,(420,560,420,38),WOOD)
        pot(surface,970,560,.8)
        panel(surface,(1135,155,115,95),WOOD)
        for x in (1145,1185,1220):pygame.draw.rect(surface,CREAM,(x,170,20,50))
    elif room=='kitchen':
        panel(surface,(1020,350,190,145),JADE)
        panel(surface,(410,420,480,60),JADE)
        pygame.draw.rect(surface,CREAM,(413,420,474,12))
        panel(surface,(900,310,90,46),WOOD)
        pygame.draw.rect(surface,CREAM,(912,315,65,26))
        pygame.draw.line(surface,INK,(944,315),(944,341),2)
    return surface


def draw_table(surface,rect,number):
    shadow=rect.move(4,7)
    pygame.draw.ellipse(surface,INK,shadow)
    pygame.draw.ellipse(surface,WOOD_LIGHT,rect)
    pygame.draw.ellipse(surface,BRASS,rect,2)
    cloth=rect.inflate(-16,-10)
    pygame.draw.ellipse(surface,WINE,cloth)
    pygame.draw.ellipse(surface,(142,72,83),cloth,2)
    cx,cy=rect.center
    pygame.draw.ellipse(surface,CREAM,(cx-18,cy-10,36,21))
    pygame.draw.ellipse(surface,(186,165,130),(cx-12,cy-6,24,13),2)
    pygame.draw.line(surface,BRASS,(cx-29,cy-8),(cx-29,cy+11),2)
    pygame.draw.line(surface,BRASS,(cx+29,cy-8),(cx+29,cy+11),2)
    pygame.draw.ellipse(surface,(202,210,186),(rect.right-28,rect.top+10,12,7),2)
    pygame.draw.line(surface,CREAM,(rect.right-22,rect.top+16),(rect.right-22,rect.top+25),2)
    pygame.draw.polygon(surface,CREAM,[(rect.x+15,cy+2),(rect.x+33,cy+8),(rect.x+15,cy+15)])


def draw_foreground(surface, room):
    """Counter fronts occlude the staff's lower body, instead of acting as a stage."""
    if room == 'hall':
        panel(surface,(943,264,284,32),JADE)
        pygame.draw.line(surface,BRASS,(955,286),(1213,286),4)
    elif room == 'kitchen':
        panel(surface,(284,240,714,43),JADE)
        pygame.draw.rect(surface,INK,(320,245,90,30))
        pygame.draw.rect(surface,(164,98,59),(328,252,74,16))
