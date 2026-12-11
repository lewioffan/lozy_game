"""Shared burgundy glass and restrained gilt botanical ornament, drawn at native size."""
from functools import lru_cache
import math
import pygame

@lru_cache(maxsize=96)
def panel_art(size, state='normal', dialogue=False):
 w,h=size
 layer=pygame.Surface(size,pygame.SRCALPHA)
 fill={'normal':(72,15,32,224),'hover':(105,26,46,240),'pressed':(49,10,23,246)}[state]
 if dialogue:fill=(55,12,27,232)
 rect=layer.get_rect().inflate(-2,-2)
 pygame.draw.rect(layer,fill,rect,border_radius=13)
 pygame.draw.rect(layer,(188,143,81,235),rect,1,border_radius=13)
 pygame.draw.rect(layer,(126,74,53,170),rect.inflate(-8,-8),1,border_radius=10)
 # Small mirrored curling vines stay inside the reserved corner margin.
 span=25 if dialogue else min(19,h//2-2)
 gold=(214,174,106,215)
 for sx,sy in ((1,1),(-1,1),(1,-1),(-1,-1)):
  ox=7 if sx==1 else w-8;oy=7 if sy==1 else h-8
  def at(x,y):return (round(ox+sx*x),round(oy+sy*y))
  points=[at(span*t/24,5*math.sin(t/24*math.pi)) for t in range(25)]
  pygame.draw.lines(layer,gold,False,points,1)
  points=[at(5*math.sin(t/24*math.pi),span*t/24) for t in range(25)]
  pygame.draw.lines(layer,gold,False,points,1)
  pygame.draw.polygon(layer,gold,[at(5,6),at(11,6),at(10,11),at(6,10)],1)
 # A small central floral crest on the frame, clear of all text.
 if w>280:
  cx=w//2
  pygame.draw.lines(layer,(160,113,65,190),False,[(cx-48,5),(cx-17,5),(cx-10,9),(cx,5),(cx+10,9),(cx+17,5),(cx+48,5)])
  pygame.draw.polygon(layer,gold,[(cx,2),(cx+4,5),(cx,8),(cx-4,5)])
 return layer

def draw_panel(surface,rect,state='normal',dialogue=False):
 rect=pygame.Rect(rect)
 surface.blit(panel_art(rect.size,state,dialogue),rect)
