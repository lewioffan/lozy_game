"""Invisible footprints and painted foreground polygons, in 1280x720 art space.

No scenery is synthesized here: layers are cut from the actual background.
"""
from dataclasses import dataclass
from functools import lru_cache
import pygame


@dataclass(frozen=True)
class PaintedObject:
    key: str
    polygon: tuple
    footprint: tuple
    depth: int


OBJECTS={
 'hall':(
  PaintedObject('table_0',((382,319),(395,293),(430,284),(492,284),(529,300),(544,322),(541,392),(523,423),(397,423),(382,393)),(382,335,162,85),423),
  PaintedObject('table_1',((760,319),(775,291),(804,282),(866,282),(905,303),(919,324),(915,395),(896,423),(776,423),(760,393)),(760,335,160,85),423),
  PaintedObject('table_2',((375,532),(390,506),(437,493),(489,496),(529,512),(544,543),(539,610),(520,665),(400,665),(375,610)),(375,548,170,90),665),
  PaintedObject('table_3',((760,532),(777,506),(817,496),(873,496),(913,515),(928,543),(924,610),(904,665),(779,665),(760,610)),(760,548,170,90),665),
  PaintedObject('cabinet',((246,211),(345,211),(345,326),(246,326)),(246,295,100,31),326),
  PaintedObject('bar',((1031,326),(1248,326),(1248,409),(1031,409)),(1031,345,217,64),409),
 ),
 'terrace':(
  PaintedObject('table_4',((331,452),(364,435),(482,435),(548,459),(560,491),(554,556),(524,597),(349,597),(331,561)),(331,488,230,110),603),
  PaintedObject('table_5',((735,466),(768,448),(882,448),(946,476),(950,514),(940,566),(915,600),(753,600),(735,560)),(735,493,216,104),603),
  PaintedObject('blankets',((1062,615),(1177,585),(1222,612),(1224,686),(1071,709)),(1070,659,150,45),709),
 ),
 'corridor':(PaintedObject('bench',((975,247),(1195,247),(1195,335),(975,335)),(975,310,220,25),335),),
 'kitchen':(
  PaintedObject('cookline',((0,280),(600,280),(600,560),(380,630),(0,720)),(0,280,600,300),630),
  PaintedObject('left_cabinet',((0,490),(380,490),(380,630),(0,720)),(0,580,380,140),720),
  PaintedObject('back_counter',((600,330),(885,330),(885,440),(600,495)),(600,280,285,160),495),
  PaintedObject('pantry',((1050,145),(1279,145),(1279,570),(1050,440)),(1050,280,230,270),570),
 ),
}


OBJECTS['foyer']=(
 PaintedObject('reception',((590,315),(795,315),(795,435),(590,435)),(590,360,205,75),435),
 PaintedObject('stairs_left',((380,160),(580,160),(580,420),(380,420)),(380,280,200,115),420),
 PaintedObject('stairs_right',((860,160),(1060,160),(1060,470),(860,470)),(860,280,200,150),470),
)


def objects(room):return OBJECTS.get(room,())


def table_bounds(room):
    return [(int(o.key.split('_')[1]),pygame.Rect(o.footprint)) for o in objects(room) if o.key.startswith('table_')]


@lru_cache(maxsize=32)
def layer(room,key):
    from room_art import room_background
    obj=next(o for o in objects(room) if o.key==key)
    bounds=pygame.Rect(min(x for x,y in obj.polygon),min(y for x,y in obj.polygon),
                       max(x for x,y in obj.polygon)-min(x for x,y in obj.polygon)+1,
                       max(y for x,y in obj.polygon)-min(y for x,y in obj.polygon)+1)
    bounds=bounds.clip(pygame.Rect(0,0,1280,720))
    image=room_background(room).subsurface(bounds).copy().convert_alpha()
    mask=pygame.Surface(bounds.size,pygame.SRCALPHA)
    pygame.draw.polygon(mask,(255,255,255,255),[(x-bounds.x,y-bounds.y) for x,y in obj.polygon])
    image.blit(mask,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    return image,bounds


def draw_object(surface,room,obj):
    image,bounds=layer(room,obj.key);surface.blit(image,bounds)
