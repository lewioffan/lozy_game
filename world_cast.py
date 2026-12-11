"""Foot-based depth ordering shared by actors, tables and counter fronts."""
import pygame
from locations import staff,tables,guest_room,ROOM_LIGHT
from scenic_objects import objects,draw_object
from models import OrderStatus


def draw_world_cast(surface,scene,chairs):
    layers=[]
    def character(key,x,y,**kwargs):
        if scene.location=='kitchen':
            from work_models import draw_work_model
            draw_work_model(surface,scene.characters[key],x,y,ambient=ROOM_LIGHT[scene.location],**kwargs)
        else:
            previous=surface.get_clip()
            if key=='atsuko' and scene.location=='hall':surface.set_clip(previous.clip(pygame.Rect(1031,180,217,122)))
            scene.characters[key].draw_chibi_centered(surface,x,y,.1,ambient=ROOM_LIGHT[scene.location],**kwargs)
            surface.set_clip(previous)
    from facing import staff_facing,visitor_facing
    for key,x,y in scene.local_staff():
        layers.append((y+41,lambda k=key,x=x,y=y:character(k,x,y,facing=staff_facing(x,y,scene.player))))
    for visitor in scene.visitors:
        if guest_room(visitor)!=scene.location or visitor.state=='gone':continue
        layers.append((visitor.y+41,lambda v=visitor:character(v.character_key,v.x,v.y,
                       facing=visitor_facing(v,scene.player),moving=v.state in ('entering','leaving'),animation_ms=v.walk_ms)))
    for obj in objects(scene.location):
        layers.append((obj.depth,lambda o=obj:draw_object(surface,scene.location,o)))
    player=scene.player
    layers.append((player.y+41,lambda:character('heroine',player.x,player.y,facing=player.facing,
                  moving=player.moving,animation_ms=player.walk_ms)))
    for _,draw in sorted(layers,key=lambda item:item[0]):draw()
    # Names only in interaction range: unclutter the room and retain discovery.
    for key,x,y in scene.local_staff():
        if pygame.Vector2(x-player.x,y-player.y).length()<135:
            name=scene.characters[key].name if key in scene.game.story.met else 'Поговорить'
            label=scene.font_small.render(name+' · E',True,(239,222,186))
            surface.blit(label,label.get_rect(center=(x,y-(245 if scene.location=='kitchen' else 112))))
    for v in scene.visitors:
        if guest_room(v)!=scene.location or v.state in ('gone','leaving','entering'):continue
        order=v.order
        if not order and v.state=='sitting':text=f'№{v.chair_index+1} · Заказ'
        elif order and order.status==OrderStatus.ACCEPTED:text=f'№{v.chair_index+1} · К бару'
        elif order and order.status==OrderStatus.READY:text=f'№{v.chair_index+1} · Готово'
        elif v.state=='waiting':text=f'№{v.chair_index+1} · Ожидает'
        else:text=f'№{v.chair_index+1}'
        label=scene.font_small.render(text,True,(237,223,193))
        surface.blit(label,label.get_rect(center=(v.x,v.y-112)))
        if v.state=='waiting' and v.patience<45:
            rect=pygame.Rect(round(v.x-18),round(v.y-43),36,3)
            pygame.draw.rect(surface,(48,35,37),rect)
            pygame.draw.rect(surface,(193,118,97),(rect.x,rect.y,round(36*v.patience/100),3))
