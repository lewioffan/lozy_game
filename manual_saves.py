"""Three atomic JSON slots. Restore object relationships, never pickle objects."""
import json
from dataclasses import asdict
from datetime import datetime,timezone
from pathlib import Path
from enum import Enum
from savegame_paths import user_file


def plain(value):
    if isinstance(value,Enum):return value.name
    if isinstance(value,(set,tuple,list)):return [plain(v) for v in value]
    if isinstance(value,dict):return {k:plain(v) for k,v in value.items()}
    if value is None or isinstance(value,(str,int,float,bool)):return value
    raise TypeError(type(value).__name__)


def fields(obj,exclude=()):
    return {k:plain(v) for k,v in vars(obj).items() if k not in exclude}


def snapshot(game):
    from scenes.prologue import Prologue
    from scenes.game_scene import GameScene
    scene=game.current_scene
    result={'version':1,'layout':3,'date':datetime.now(timezone.utc).strftime('%d.%m.%Y %H:%M UTC'),
            'story':plain(asdict(game.story))}
    if isinstance(scene,Prologue):
        result.update(kind='prologue',page=scene.page,text_page=scene.text_page,
                      responses=[asdict(t) for t in scene.responses],response_index=scene.response_index)
    elif isinstance(scene,GameScene):
        visitors=scene.visitors
        result.update(kind='game',day=fields(scene.day),location=scene.location,
                      player=fields(scene.player,('rect','holding_order')),
                      holding=visitors.index(scene.player.holding_order.visitor) if scene.player.holding_order else None,
                      visitors=[],priority_used=scene.kitchen.priority_used,kitchen=[visitors.index(o.visitor) for o in scene.kitchen.queue],
                      bar=[visitors.index(o.visitor) for o in scene.bar.orders],
                      timers={k:plain(getattr(scene,k)) for k in ('spawn_timer','next_spawn_delay','guest_serial','guest_index','guest_pool','help_used','story_cooldown_ms','force_end')})
        for visitor in visitors:
            data=fields(visitor,('order',))
            data['order']=dict(dishes=[d.id for d in visitor.order.dishes],**fields(visitor.order,('visitor','dishes'))) if visitor.order else None
            result['visitors'].append(data)
        panel=scene.story_panel
        if panel and panel.event:
            event={k:plain(v) for k,v in panel.event.items() if k!='visitor'}
            result['panel']=dict(event=event,visitor=visitors.index(panel.event['visitor']) if panel.event.get('visitor') else None,
                                 reply_index=panel.reply_index,turn_index=panel.turn_index,text_page=panel.text_page)
        if scene.dialogue.visible:
            result['dialogue']=dict(name=scene.dialogue.name,text=scene.dialogue.text,
                character=getattr(scene.dialogue.character,'key',''),page=scene.dialogue.page,paragraph=scene.dialogue.paragraph)
    else:raise ValueError('Сохранение доступно во вступлении и во время игры.')
    from reading import READER
    result['reader']=dict(history=READER.history,visible=READER.visible)
    return result


def restore(game,data):
    from story import StoryState
    from types import SimpleNamespace
    from scenes.game_scene import GameScene
    from scenes.prologue import Prologue
    from dialogue_turns import Turn,turns_for
    from story_ui import StoryPanel
    from models import Visitor,Order,OrderStatus
    import pygame
    if data.get('version')!=1:raise ValueError('Неизвестная версия сохранения.')
    raw=dict(data['story'])
    for key in ('met','seen','flags','completed_days'):raw[key]=set(raw[key])
    state=StoryState(**raw)
    # Construct against a temporary context; failed loads leave the live game alone.
    context=SimpleNamespace(story=state)
    if data['kind']=='prologue':
        scene=Prologue(context);scene.page=int(data['page'])
        if not 0<=scene.page<len(scene.pages):raise ValueError('Неверная страница.')
        scene.text_page=int(data['text_page']);scene.responses=[Turn(**t) for t in data['responses']]
        scene.response_index=int(data['response_index']);scene.reply=True if scene.responses else None
        scene._buttons()
    elif data['kind']=='game':
        number=data['day']['number']
        if type(number) is not int or not 1<=number<=10:raise ValueError('Неверная глава.')
        scene=GameScene(context,number);vars(scene.day).update(data['day'])
        from locations import NAMES
        if data['location'] not in NAMES:raise ValueError('Неверная комната.')
        scene.location=data['location'];scene.visitors=[]
        menu={d.id:d for d in scene.dishes}
        for item in data['visitors']:
            raw=dict(item);order=raw.pop('order')
            visitor=Visitor(raw['name'],raw['chair_index'],raw['character_key']);vars(visitor).update(raw)
            from visitor_names import repair_legacy_name
            visitor.name=repair_legacy_name(visitor.name,visitor.character_key,getattr(visitor,'story_id',0))
            if order:
                order=dict(order);dishes=[menu[i] for i in order.pop('dishes')]
                status=OrderStatus[order.pop('status')];order['mistaken_places']=set(order['mistaken_places'])
                visitor.order=Order(visitor,dishes);vars(visitor.order).update(order);visitor.order.status=status
            scene.visitors.append(visitor)
        scene.kitchen.priority_used=bool(data.get('priority_used',False))
        scene.kitchen.queue=[scene.visitors[i].order for i in data['kitchen']]
        scene.bar.orders=[scene.visitors[i].order for i in data['bar']]
        vars(scene.player).update(data['player']);scene.player.move_to(scene.player.x,scene.player.y)
        scene.player.moving=False;scene.player.rect=pygame.Rect(scene.player.x,scene.player.y,40,40)
        scene.player.holding_order=scene.visitors[data['holding']].order if data['holding'] is not None else None
        for key,value in data['timers'].items():setattr(scene,key,value)
        if data.get('layout',1)<3:
            from scenes.game_scene import CHAIRS
            from locations import tables
            from room_art import furniture
            from wayfinding import clear
            for visitor in scene.visitors:
                if visitor.state in ('sitting','thinking','waiting','eating'):
                    visitor.x,visitor.y=CHAIRS[visitor.chair_index]
                    visitor.target_x,visitor.target_y=visitor.x,visitor.y
            obstacles=[r for _,r in tables(scene.location,CHAIRS)]+furniture(scene.location)
            if not clear((scene.player.x,scene.player.y),obstacles):
                legal=[(x,y) for x in range(30,1251,20) for y in range(280,631,20) if clear((x,y),obstacles)]
                if legal:
                    scene.player.x,scene.player.y=min(legal,key=lambda p:(p[0]-scene.player.x)**2+(p[1]-scene.player.y)**2)
                    scene.player.move_to(scene.player.x,scene.player.y)
                    scene.player.rect.topleft=(scene.player.x,scene.player.y)
        if data.get('panel'):
            saved=data['panel'];event=dict(saved['event'])
            if saved['visitor'] is not None:event['visitor']=scene.visitors[saved['visitor']]
            panel=StoryPanel(scene,event)
            # Effects are already in story state. Never apply the choice twice.
            panel.reply_index=saved['reply_index']
            if panel.reply_index is not None:
                panel.reply=event['choices'][panel.reply_index]['reply']
                panel.turns=turns_for(event,panel.reply_index)
            panel.turn_index=saved['turn_index'];panel.text_page=saved['text_page'];panel._build_choices()
            scene.story_panel=panel
        if data.get('dialogue'):
            saved=data['dialogue'];scene.dialogue.show(saved['name'],saved['text'],scene.characters.get(saved['character']))
            scene.dialogue.page=saved['page'];scene.dialogue.paragraph=saved['paragraph']
    else:raise ValueError('Неизвестная сцена.')
    scene.game=game;game.story=state;game.current_scene=scene
    game.scenes['prologue' if data['kind']=='prologue' else 'game']=scene
    from reading import READER
    READER.key=None;READER.history=[tuple(t) for t in data.get('reader',{}).get('history',[])]
    READER.visible=0;READER.idle=0;READER.pending_visible=data.get('reader',{}).get('visible',0)
    return scene


def slot_path(slot):
    if slot not in (1,2,3):raise ValueError('Неверный слот.')
    return user_file(f'slot-{slot}.json')


def write_slot(game,slot):
    path=slot_path(slot);data=snapshot(game);text=json.dumps(data,ensure_ascii=False)
    from runtime import IS_BROWSER
    if IS_BROWSER:
        from platform import window
        window.localStorage.setItem(f'nefritovye-lozy.slot.{slot}',text)
    else:
        path.parent.mkdir(parents=True,exist_ok=True);temp=path.with_suffix('.tmp')
        temp.write_text(text,encoding='utf-8');temp.replace(path)
    return data


def read_slot(slot):
    from runtime import IS_BROWSER
    if IS_BROWSER:
        from platform import window
        value=window.localStorage.getItem(f'nefritovye-lozy.slot.{slot}')
        if value is None:raise FileNotFoundError('Пустой слот.')
        return json.loads(str(value))
    return json.loads(slot_path(slot).read_text(encoding='utf-8'))
