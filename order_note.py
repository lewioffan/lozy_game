"""Delone's live service note; no social effects, no shift-wide countdown."""
import math
import pygame
from fonts import get_font
from novel_ui import wrap
from models import OrderStatus
from settings import GAME_SETTINGS


def rows(scene):
    result=[]
    for visitor in scene.visitors:
        order=visitor.order
        if order:
            if order.status==OrderStatus.CANCELLED:
                continue
            status={OrderStatus.ACCEPTED:'ждёт передачи',OrderStatus.COOKING:'в работе',OrderStatus.READY:'готово'}.get(order.status)
            if not status:continue
            seconds=math.ceil(max(0,visitor.patience)/100*visitor.max_patience_ms/1000)
            timer=f'{seconds//60}:{seconds%60:02d}' if GAME_SETTINGS['patience_enabled'] else 'без спешки'
            dishes=', '.join(d.name for d in order.dishes)
            result.append((f'№{visitor.chair_index+1} · {visitor.name}',dishes,f'{status} · {timer}',False))
        elif visitor.state in ('sitting','thinking'):
            result.append((f'№{visitor.chair_index+1} · {visitor.name}','Нужно принять заказ','ждёт',False))
    for text,remaining in getattr(scene,'note_done',[]):
        if remaining>0:result.append((text,'','вычеркнуто',True))
    return result


def draw_note(surface,scene):
    entries=rows(scene)
    x,y,w=(12 if scene.player.x>900 else 1012),410,255
    pygame.draw.rect(surface,(225,211,173),(x,y,w, min(260,45+len(entries)*66)),border_radius=4)
    font=get_font('ui',14);small=get_font('ui',12)
    surface.blit(font.render('Мои заказы',True,(65,54,44)),(x+14,y+12))
    for index,(title,dishes,status,done) in enumerate(entries[:3]):
        top=y+42+index*66
        for offset in (0,20,40):pygame.draw.line(surface,(193,181,148),(x+10,top+offset+18),(x+w-10,top+offset+18))
        lines=[title]+wrap(dishes,small,w-24)[:1]+[status]
        for j,line in enumerate(lines):surface.blit(small.render(line,True,(67,59,49)),(x+12,top+j*20))
        if done:pygame.draw.line(surface,(103,81,65),(x+10,top+8),(x+w-10,top+8),2)
    if len(entries)>3:surface.blit(small.render(f'Ещё записей: {len(entries)-3}',True,(65,54,44)),(x+12,y+240))
