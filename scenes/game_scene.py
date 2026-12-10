import pygame
from objectives import current_objective, next_beat
from presentation import draw_focus, draw_footer, draw_feedback
from wayfinding import find_path
from world_cast import draw_world_cast
from campaign import CAMPAIGN_EVENTS
from fonts import get_font
import random
import math
from bar import Bar
from transitions import Fade
from exploration import available_places, place_event, draw_place_hints
from locations import ROOM_LIGHT, NAMES, DOORS, guest_room, staff, tables, draw_room, draw_exit_hints, move_player, furniture
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT, ASSETS
from ui import HUD, DialogueBox, Button
from characters import create_characters, GUEST_POOL
from models import (Player, Visitor, Kitchen, GameDay, Dish, OrderStatus)
from settings import GAME_SETTINGS
from story import GUEST_TALKS, morris_conversation, character_conversation
from cast_ui import CastPanel
from campaign import CHAPTERS
from roster import WAITERS, ROLES
from story_ui import StoryPanel, wrap


VISITOR_NAMES = ['Луиза Эрве', 'Марк Вандер', 'Софи Лоран',
                 'Анри Дюваль', 'Клэр Монро', 'Жан Пьер', 'Эмили Роуз']

MAX_VISITORS = 3
SPAWN_MIN_INTERVAL = 8000
SPAWN_MAX_INTERVAL = 18000

CHAIRS = [
    (462,302),(838,302),(457,510),(838,510),
    (435,420),(843,425),
]

CHAR_SCALE = 0.1


class GameScene:
    def __init__(self, game, day_number=1):
        self.game = game
        self.story_panel = None
        self.cast_panel = None
        self.available_event = None
        self.story_cooldown_ms = 0
        self.location = 'hall'
        self.fade = Fade(duration=550,hold=2600)
        self.help_used = False
        self.force_end = False
        self.ended = False
        self.chapter = CHAPTERS[day_number]
        self.staff_keys = [WAITERS[(day_number - 1) % 7], WAITERS[(day_number + 1) % 7]]
        self.guest_serial = 0
        self.characters = create_characters()
        self.hud = HUD(get_font('georgia', 22, bold=True),
                       get_font('georgia', 16))
        self.dialogue = DialogueBox(get_font('georgia', 22, bold=True),
                                    get_font('georgia', 20))

        self.font = get_font('georgia', 18)
        self.font_big = get_font('georgia', 24, bold=True)
        self.font_small = get_font('georgia', 14)

        self.hud.btn_menu.callback = self._confirm_menu
        self.hud.btn_orders.callback = self._toggle_orders

        self.kitchen = Kitchen(150, 120)
        self.bar = Bar()
        self.player = Player(1150, 620)
        self.day = GameDay(day_number,
                           start_hour=0 if self.chapter.get('mode') == 'search' else 12,
                           end_hour=6 if self.chapter.get('mode') == 'search' else 21,
                           duration_ms=180000)
        self.hud.day = day_number
        self.hud.time = self.day.time_string

        self.dishes = Dish.load_menu()

        # Ротация гостей
        self.guest_pool = list(GUEST_POOL)
        self.guest_index = 0

        self.visitors = []
        self.spawn_timer = 0
        self.next_spawn_delay = self._random_spawn_delay()

        self.hint_text = 'WASD — идти · E — взаимодействовать рядом · клик — подойти к гостю'
        self.pending_action = None
        self.pending_visitor = None
        self.walk_path = []

        self.confirm_dialog = None
        self.orders_panel = None
        self.kitchen_panel = None

        self.finish_button = Button(1040, 78, 220, 34, 'СДАТЬ СМЕНУ',
                                    self.font_small, callback=self._finish_if_ready)

        self.cast_button = Button(670, 15, 180, 35, 'ПЕРСОНАЖИ · C',
                                  self.font_small, callback=self._open_cast)

        self.journal_button = Button(515, 15, 140, 35, 'ЖУРНАЛ · J',
                                     self.font_small, callback=self._journal)

        self.kitchen_icon = Button(380, 15, 120, 35, 'КУХНЯ',
                                   self.font_small, callback=self._kitchen_hint)

        try:
            self.bg = pygame.image.load(ASSETS['bg_restaurant']).convert()
            self.bg = pygame.transform.scale(self.bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except FileNotFoundError:
            self.bg = None
        if self.chapter.get('mode') != 'search':
            self.spawn_visitor()
            if self.visitors:
                visitor = self.visitors[0]
                visitor.x, visitor.y = CHAIRS[visitor.chair_index]
                visitor.state = 'sitting'
                visitor.facing = 'right' if visitor.x < 640 else 'left'

    def change_location(self, destination, animated=True):
        if destination not in [key for key, _ in DOORS[self.location]]:
            return False
        if self.fade.active:return False
        def arrive():
            self.location=destination
            self.player.x,self.player.y=(760,600) if destination=='kitchen' else (240,590)
            self.player.move_to(self.player.x,self.player.y)
            self.player.moving=False
            self.walk_path=[]
            self.pending_action=self.pending_visitor=None
            self.hint_text=NAMES[destination]+' · WASD — идти · E — взаимодействовать'
        thoughts={'hall':'Нужно собраться. Один столик, один заказ — со всем сразу я не справлюсь.',
                  'terrace':'Снаружи прохладнее. На несколько секунд можно просто перевести дыхание.',
                  'corridor':'Здесь тише, но задерживаться нельзя. Проверю, что мне нужно, и вернусь.',
                  'kitchen':'На кухне свой ритм. Сначала номер стола, потом готовое — и сразу к гостю.'}
        if animated:self.fade.start(arrive,thoughts[destination])
        else:arrive()
        return True

    def local_staff(self):
        actors=list(staff(self.location,self.staff_keys))
        event=next_beat(self)
        if event and event.get('room')==self.location:
            key=event.get('portrait')
            if key and key!='heroine' and key in self.characters and key not in [k for k,x,y in actors]:
                actors.append((key,750,330))
        return actors

    def open_available_story(self):
        event = self.game.story.due(self.day.number, self.day.elapsed, self.day.served)
        actor=next(((x,y) for k,x,y in self.local_staff() if event and k==event.get('portrait')),None)
        in_reach=not (event and event.get('room') and actor) or pygame.Vector2(self.player.x,self.player.y).distance_to(actor)<=115
        if (event and in_reach and self.story_cooldown_ms <= 0
                and (not event.get('room') or event['room'] == self.location)
                and self.player.holding_order is None and self.pending_action is None):
            self.story_panel = StoryPanel(self, event)
            self.available_event = None
            return True
        return False

    def interact_nearby(self):
        targets = []
        for destination, bounds in DOORS[self.location]:
            rect = pygame.Rect(bounds)
            targets.append((pygame.Vector2(rect.center), lambda d=destination: self.change_location(d)))
        for key, x, y in self.local_staff():
            targets.append((pygame.Vector2(x, y), lambda k=key: self._talk_character(k)))
        if self.location == 'kitchen':
            targets.append((pygame.Vector2(740, 470), self._toggle_kitchen))
        for visitor in self.visitors:
            if guest_room(visitor) == self.location and visitor.state not in ('entering', 'leaving', 'gone'):
                targets.append((pygame.Vector2(visitor.x, visitor.y), lambda v=visitor: self._interact_visitor(v)))
        for place in available_places(self.location):
            targets.append((pygame.Vector2(place.point), lambda p=place: self.inspect_place(p)))
        origin = pygame.Vector2(self.player.x, self.player.y)
        if targets:
            point, callback = min(targets, key=lambda pair: origin.distance_to(pair[0]))
            if origin.distance_to(point) <= 115:
                callback()
                return
        self.hint_text = 'Подойди ближе к гостю, двери, сотруднику или раздаче и нажми E.'

    def inspect_place(self, place):
        if place.room != self.location:
            return False
        if self.player.holding_order is not None:
            self.hint_text = 'Сначала отнесу заказ. Потом посмотрю.'
            return False
        self.pending_action = self.pending_visitor = None
        self.player.move_to(self.player.x, self.player.y)
        event = place_event(place)
        if event['id'] in self.game.story.seen:
            self.dialogue.show('Делоне', place.note, self.characters['heroine'])
        else:
            self.story_panel = StoryPanel(self, event)
        return True

    def _interact_visitor(self, visitor):
        self.pending_action, self.pending_visitor = 'visitor', visitor
        self._execute_pending_action()

    def _request_help(self, key):
        if key not in WAITERS:
            return 'Этот сотрудник не входит в смену официантов.'
        name, kind = ROLES[key][1:]
        if self.help_used:
            return 'Коллега уже помог в этой смене. Дальше — своими силами.'
        if self.game.story.trust.get(name, 0) < 1:
            return 'Сначала познакомься с коллегой: нужно хотя бы 1 очко доверия.'
        if kind == 'rush':
            orders = [o for o in self.kitchen.queue if o.status == OrderStatus.COOKING]
            if not orders:
                return 'На кухне пока нет готовящихся заказов. Помощь не потрачена.'
            for order in orders:
                order.cook_progress += 4000
            self.kitchen.update(0)
            message = f'{name} помогает на раздаче: готовка всех текущих блюд ускорена на 4 секунды.'
        else:
            guests = [v for v in self.visitors if v.state == 'waiting']
            if not guests:
                return 'Сейчас никто не ждёт еду. Помощь не потрачена.'
            for visitor in guests:
                visitor.patience = min(100, visitor.patience + 25)
            message = f'{name} прикрывает зал: терпение ожидающих гостей восстановлено на 25.'
        self.help_used = True
        return message

    @property
    def ready_to_finish(self):
        return (self.game.story.chapter_complete(self.day.number)
                and self.day.served >= self.chapter['target'])

    def _after_story(self, event):
        self.story_cooldown_ms=1800 if self.chapter.get('mode')=='search' else 10000
        if event and event.get('finish') and event['id'] in self.game.story.seen:
            self.force_end = True

    def _finish_if_ready(self):
        if self.ready_to_finish:
            self._finish_shift()
        else:
            self.hint_text = 'Сначала заверши события главы и обслужи нужное число гостей.'

    def _finish_shift(self):
        if self.ended:
            return
        self.ended = True
        self.game.story.record_shift(self.day.number, self.day.earned + self.day.tips)
        self.game.end_day({
            'served': self.day.served, 'orders': self.day.served,
            'errors': self.day.errors, 'left': self.day.left,
            'earned': self.day.earned, 'tips': self.day.tips,
        }, self.day.number)

    def _open_cast(self):
        self.orders_panel = None
        self.kitchen_panel = None
        self.cast_panel = CastPanel(self)

    def _talk_character(self, key):
        if key=='atsuko' and self._serve_bar():return
        main=next_beat(self)
        if main and main.get('portrait')==key and main.get('room')==self.location and self.day.served>=main.get('served',0):
            self.story_panel=StoryPanel(self,main)
            return
        optional=next((e for e in CAMPAIGN_EVENTS if e.get('optional') and
                       e['day']==self.day.number and e.get('portrait')==key and
                       e['id'] not in self.game.story.seen and
                       all(r in self.game.story.seen for r in e.get('after',[]))),None)
        if optional and self.player.holding_order is None:
            self.story_panel=StoryPanel(self,optional)
            return
        event = character_conversation(key, self.day.number)
        if event['id'] in self.game.story.seen:
            self.dialogue.show(event['speaker'], 'Вы уже поговорили. Пора возвращаться к делам.',
                               character=self.characters[key])
        else:
            self.story_panel = StoryPanel(self, event)

    def _serve_bar(self):
        pending=[v.order for v in self.visitors if v.order and
                 v.order.status==OrderStatus.ACCEPTED and
                 all(d.type=='drink' for d in v.order.dishes)]
        if pending:
            for order in pending:self.bar.submit(order)
            numbers=', '.join('№'+str(o.visitor.chair_index+1) for o in pending)
            text=f'Напитки для {numbers}? Принято. Я приготовлю — вернёшься и заберёшь у меня, не у Морриса.'
        elif any(o.status==OrderStatus.READY for o in self.bar.orders):
            if self.player.holding_order:
                text='Сначала отнеси свой поднос, потом заберёшь напитки. У тебя всё ещё только две руки.'
            else:
                order=self.bar.pickup();self.player.holding_order=order
                text=f'Готово. Столик №{order.visitor.chair_index+1}, не перепутай. Отнеси, пока не остыло.'
        elif self.bar.orders:text='Ещё минутку, я помню про твой заказ. Пока можешь проверить столики.'
        else:return False
        self.dialogue.show('Ацуко',text,character=self.characters['atsuko'])
        return True

    def _journal(self):
        self.story_panel = StoryPanel(self)

    def _random_spawn_delay(self):
        return random.randint(SPAWN_MIN_INTERVAL, SPAWN_MAX_INTERVAL)

    def _get_next_guest_key(self):
        key = self.guest_pool[self.guest_index]
        self.guest_index += 1
        if self.guest_index >= len(self.guest_pool):
            self.guest_index = 0
        return key

    def _confirm_menu(self):
        self.confirm_dialog = ConfirmDialog(self.font, self._go_to_menu, self._cancel_menu)

    def _go_to_menu(self):
        self.confirm_dialog = None
        self.orders_panel = None
        self.kitchen_panel = None
        self.cast_panel = None
        self.game.change_scene('menu')

    def _cancel_menu(self):
        self.confirm_dialog = None

    def _toggle_orders(self):
        if self.orders_panel:
            self.orders_panel = None
        else:
            self.orders_panel = OrdersPanel(self.font, self.font_small, self.visitors, self.characters)

    def _talk_morris(self):
        event = morris_conversation(self.day.number)
        if event['id'] in self.game.story.seen:
            self.dialogue.show('Моррис', 'Сначала отнеси готовое. Если что-то понадобится — я на кухне.',
                               character=self.characters['morris'])
        else:
            self.story_panel = StoryPanel(self, event)

    def _kitchen_hint(self):
        self.hint_text = 'К раздаче: дверь «Коридор к кухне» → «Кухня» → E у стойки.'

    def _toggle_kitchen(self):
        if self.kitchen_panel:
            self.kitchen_panel = None
        else:
            self.kitchen_panel = KitchenPanel(self.font, self.font_small, self.kitchen,
                                              self.characters['morris'], self._talk_morris)

    def _draw_chibi_centered(self, surface, character, center_x, center_y, scale):
        character.draw_chibi_centered(surface, center_x, center_y, scale)

    def handle_event(self, event):
        if self.fade.active:return
        if self.story_panel:
            self.story_panel.handle_event(event)
            return
        if self.dialogue.visible:
            if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1) or (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e)):
                self.dialogue.advance()
            return
        if self.confirm_dialog:
            self.confirm_dialog.handle_event(event)
            return
        if self.cast_panel:
            self.cast_panel.handle_event(event)
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_c:
            self._open_cast()
            return
        if self.cast_button.handle_event(event):
            return
        if self.finish_button.handle_event(event):
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_j:
            self._journal()
            return
        if self.journal_button.handle_event(event):
            return
        if self.kitchen_icon.handle_event(event):
            return
        if self.hud.btn_menu.handle_event(event):
            return
        if self.hud.btn_orders.handle_event(event):
            return

        if self.orders_panel:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not self.orders_panel.rect.collidepoint(event.pos):
                    self.orders_panel = None
            return

        if self.kitchen_panel:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_e, pygame.K_ESCAPE):
                self.kitchen_panel = None
                return
            if self.kitchen_panel.talk_button.handle_event(event):
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                priority = self.kitchen_panel.get_priority_order(event.pos)
                if priority:
                    if self.kitchen.prioritize(priority):
                        self.hint_text = 'Срочный заказ первым займёт освободившееся место. Раз за смену.'
                    else:
                        self.hint_text = 'Приоритет уже использован или заказ не в очереди.'
                    return
                order = self.kitchen_panel.get_clicked_order(event.pos)
                if order:
                    if order.status == OrderStatus.READY:
                        if self.player.holding_order is None:
                            self.kitchen.queue.remove(order)
                            self.player.holding_order = order
                            self.hint_text = f'Взял заказ для {order.visitor.name}. Неси к гостю!'
                        else:
                            self.hint_text = 'Руки заняты другим заказом.'
                    else:
                        self.hint_text = 'Это блюдо ещё готовится...'
                elif (not self.kitchen_panel.rect.collidepoint(event.pos) and
                      not self.kitchen_icon.rect.collidepoint(event.pos)):
                    self.kitchen_panel = None
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_e:
            self.interact_nearby()
            return
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return

        mx, my = event.pos
        for key, x, y in self.local_staff():
            if abs(mx-x)<48 and -105<=my-y<=42:
                self.queue_interaction('staff',key,(x,y),(1005,355) if key=='atsuko' else (x,y))
                return

        for place in available_places(self.location):
            if pygame.Rect(place.bounds).collidepoint(event.pos):
                self.queue_interaction('place',place,place.point)
                return
        if self.location=='kitchen' and pygame.Rect(600,330,285,110).collidepoint(event.pos):
            self.queue_interaction('service',None,(740,470))
            return

        for v in self.visitors:
            if guest_room(v) != self.location:
                continue
            if v.state in ('gone', 'leaving', 'entering'):
                continue
            if abs(mx-v.x)<48 and -105<=my-v.y<=35:
                if not self.set_destination(v.x+95,v.y):return
                self.pending_action = 'visitor'
                self.pending_visitor = v
                if self.player.holding_order and self.player.holding_order.visitor is v:
                    self.hint_text = f'Несу заказ к столику №{v.chair_index + 1}...'
                else:
                    self.hint_text = f'Иду к столику №{v.chair_index + 1}...'
                return

        if 280 <= my <= 630:
            self.pending_action = self.pending_visitor = None
            self.set_destination(max(25,min(mx,1250)),my)

    def queue_interaction(self,kind,payload,point,destination=None):
        point=tuple(point)
        if pygame.Vector2(self.player.x,self.player.y).distance_to(point)<=115:
            self.pending_action=(kind,payload,point,self.location)
            self._execute_pending_action()
            return True
        if not self.set_destination(*(destination or point)):return False
        self.pending_action=(kind,payload,point,self.location)
        return True

    def find_staff(self,key):
        actor=next(((x,y) for k,x,y in self.local_staff() if k==key),None)
        if actor:
            self.cast_panel=None
            self.queue_interaction('staff',key,actor,(1005,355) if key=='atsuko' else actor)
        else:self.hint_text='Сейчас этого сотрудника здесь нет. Сначала нужно найти его.'

    def set_destination(self,x,y):
        obstacles=[r for _,r in tables(self.location,CHAIRS)]+furniture(self.location)
        path=find_path((self.player.x,self.player.y),(x,y),obstacles)
        if not path:
            self.walk_path=[]
            self.pending_action=self.pending_visitor=None
            self.player.move_to(self.player.x,self.player.y)
            self.hint_text='Здесь не пройти. Попробую подойти с другой стороны.'
            return False
        self.walk_path=path
        point=self.walk_path.pop(0);self.player.move_to(*point)
        return True

    def _execute_pending_action(self):
        if self.pending_action is None:
            return

        action = self.pending_action
        if isinstance(action,tuple):
            kind,payload,point,room=action
            self.pending_action=None
            if self.location!=room or pygame.Vector2(self.player.x,self.player.y).distance_to(point)>115:
                self.hint_text='Подойду ближе, прежде чем начинать разговор.'
                return
            if kind=='staff':self._talk_character(payload)
            elif kind=='place':self.inspect_place(payload)
            elif kind=='service':self._toggle_kitchen()
            return

        if action == 'kitchen':
            if self.player.holding_order and self.player.holding_order.status == OrderStatus.ACCEPTED:
                self.player.holding_order.status = OrderStatus.COOKING
                self.kitchen.add(self.player.holding_order)
                self.player.holding_order = None
                self.hint_text = 'Заказ передан на кухню.'
            elif self.player.holding_order:
                self.hint_text = 'Сначала отнеси заказ гостю: поднос занят.'
            elif self.kitchen.has_ready():
                ready = self.kitchen.take_ready()
                if ready:
                    self.player.holding_order = ready
                    self.hint_text = f'Заказ для {ready.visitor.name} готов! Неси к гостю.'
            else:
                self.hint_text = 'На кухне нет готовых заказов.'

        elif action == 'visitor':
            v = self.pending_visitor
            # Сначала — доставка готового заказа
            if v and self.player.holding_order and self.player.holding_order.visitor is v:
                payment = v.deliver()
                if payment > 0:
                    self.day.earned += self.player.holding_order.cost
                    tip = payment - self.player.holding_order.cost
                    tip+=round(self.player.holding_order.cost*self.game.story.skills.get('empathy',0)*.01)
                    self.day.tips += tip
                    self.day.served += 1
                    self.hint_text = f'Получено {payment} монет (чаевые: {tip})!'
                else:
                    self.day.errors += 1
                    self.hint_text = 'Гость уже ушёл...'
                self.player.holding_order = None
            elif v and self.player.holding_order:
                order = self.player.holding_order
                if v.chair_index not in order.mistaken_places:
                    order.mistaken_places.add(v.chair_index)
                    self.day.errors += 1
                    order.visitor.patience = max(0, order.visitor.patience - 5)
                self.hint_text = f'Не то место! Неси заказ к №{order.visitor.chair_index + 1}. Блюдо осталось у тебя.'
            # Потом — приём нового заказа
            elif v and v.state == 'sitting' and v.order is None:
                v.state = 'thinking'
                v.think_timer = 0
                self.hint_text = f'{v.name} думает над заказом...'
            elif v and v.state in ('waiting', 'eating') and not getattr(v, 'chatted', False):
                speaker, text, choices = GUEST_TALKS[v.character_key]
                self.story_panel = StoryPanel(self, dict(
                    id=f'guest_{self.day.number}_{v.story_id}', arc='Разговор в зале',
                    speaker=speaker, text=text, choices=choices,
                    portrait=v.character_key, visitor=v))

        self.pending_action = None
        self.pending_visitor = None

    def spawn_visitor(self):
        occupied = set(v.chair_index for v in self.visitors
                       if v.state != 'gone')
        limit=1 if self.day.number==1 and self.day.served<1 else 2 if self.day.number<=2 else MAX_VISITORS
        if len(occupied) >= limit:
            return

        free = [i for i in range(len(CHAIRS)) if i not in occupied]
        if not free:
            return

        if self.guest_serial == 0:
            free = [i for i in free if i < 4]
        idx = random.choice(free)
        name = random.choice(VISITOR_NAMES)
        character_key = self._get_next_guest_key()
        # Team support buys time; attracting attention makes the shift harder.
        support = min(10, sum(self.game.story.trust.values()))
        patience = random.randint(40000, 70000) + support * 1500 - self.game.story.suspicion * 1000
        patience+=self.game.story.skills.get('service',0)*1000+self.game.story.skills.get('resolve',0)*500
        v = Visitor(name, idx, character_key, patience=patience)
        self.guest_serial += 1
        v.story_id = self.guest_serial
        self.visitors.append(v)

    def update(self, dt):
        if self.fade.active:
            self.fade.update(dt)
            return
        if self.story_panel or self.cast_panel or self.dialogue.visible or self.confirm_dialog or self.orders_panel or self.kitchen_panel:
            return
        if self.force_end:
            self._finish_shift()
            return
        event = self.game.story.due(self.day.number, self.day.elapsed, self.day.served)
        self.available_event = event
        self.story_cooldown_ms = max(0, self.story_cooldown_ms - dt)
        if self.open_available_story():
            return

        if self.chapter.get('mode') == 'search':
            self.day.update(dt)
            if self.game.story.chapter_complete(self.day.number):
                self._finish_shift()
            return
        old_position=(self.player.x,self.player.y)
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP])
        obstacles = [rect for _, rect in tables(self.location, CHAIRS)] + furniture(self.location)
        if dx or dy:self.walk_path=[]
        if self.player.reached_target() and self.walk_path:
            self.player.move_to(*self.walk_path.pop(0))
        movement_dt=dt*(1.4 if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] else 1)
        if move_player(self.player, dx, dy, movement_dt, obstacles):
            self.pending_action = self.pending_visitor = None
        else:
            tx, ty = self.player.target_x, self.player.target_y
            delta = pygame.Vector2(tx - self.player.x, ty - self.player.y)
            if delta.length() > 2:
                before = (self.player.x, self.player.y)
                move_player(self.player, delta.x, delta.y, min(dt, delta.length() / .28), obstacles)
                self.player.move_to(tx, ty)
                if dt > 0 and (self.player.x, self.player.y) == before:
                    self.player.move_to(self.player.x, self.player.y)
                    self.pending_action = self.pending_visitor = None
                    self.hint_text = 'Проход закрывает столик. Обойди его на WASD.'

        self.player.moving=old_position!=(self.player.x,self.player.y)
        if self.player.moving:
            self.player.walk_ms+=max(0,dt)
            if self.player.x!=old_position[0]:self.player.facing='right' if self.player.x>old_position[0] else 'left'
        if self.player.reached_target() and not self.walk_path and self.pending_action is not None:
            self._execute_pending_action()
            if self.story_panel:
                return

        # Обработка думающих посетителей
        for v in self.visitors:
            if v.state == 'thinking':
                v.update(dt, CHAIRS)
                if v.state == 'waiting':
                    dishes = v.choose_order(self.dishes, allow_combo=self.day.number >= 2)
                    v.take_order(dishes)
                    is_drink=all(d.type=='drink' for d in dishes)
                    if not is_drink:
                        v.order.status=OrderStatus.COOKING
                        self.kitchen.add(v.order)
                    dialogue_text = 'Можно ' + ' и '.join(d.name for d in dishes) + ', пожалуйста?'
                    dialogue_text += f' Место №{v.chair_index + 1}.'
                    guest_char = self.characters.get(v.character_key)
                    self.hint_text = f'{v.name}: ' + dialogue_text
                    self.hint_text=(f'Напитки №{v.chair_index+1}: передай заказ Ацуко у бара (E).' if is_drink else
                                    f'Стол №{v.chair_index+1}: заказ на кухне.')
                    break

        self.kitchen.update(dt)
        self.bar.update(dt)
        if self.player.holding_order:
            self.player.holding_order.age(dt)
        self.day.update(dt)

        self.spawn_timer += dt
        if self.spawn_timer >= self.next_spawn_delay:
            self.spawn_timer = 0
            self.next_spawn_delay = self._random_spawn_delay()
            self.spawn_visitor()

        for v in self.visitors:
            if v.state != 'thinking':
                v.update(dt, CHAIRS)

        for v in self.visitors:
            if v.state == 'gone' and v.order and v.order.status == OrderStatus.CANCELLED:
                self.day.left += 1
                self.day.errors += 1
        self.kitchen.queue = [o for o in self.kitchen.queue if o.status != OrderStatus.CANCELLED]
        if self.player.holding_order and self.player.holding_order.status == OrderStatus.CANCELLED:
            self.player.holding_order = None
            self.hint_text = 'Гость ушёл. Отменённый заказ убран.'
        self.visitors = [v for v in self.visitors if v.state != 'gone']

        self.hud.day = self.day.number
        self.hud.earned = self.day.earned
        self.hud.tips = self.day.tips
        self.hud.time = self.day.time_string

        if self.day.finished and self.ready_to_finish and not self.dialogue.visible:
            self._finish_shift()

    def draw(self, surface):
        draw_room(surface, self.location, CHAIRS)
        if self.walk_path or not self.player.reached_target():
            target=self.walk_path[-1] if self.walk_path else (self.player.target_x,self.player.target_y)
            pygame.draw.ellipse(surface,(201,179,126),(round(target[0]-12),round(target[1]+31),24,8),1)
        draw_world_cast(surface,self,CHAIRS)
        draw_exit_hints(surface,self.location,self.player)

        if self.player.holding_order:
            pygame.draw.circle(surface, COLORS['gold_light'],
                               (self.player.x + 10, self.player.y - 15), 6)
            pygame.draw.circle(surface, COLORS['gold'],
                               (self.player.x + 10, self.player.y - 15), 6, 2)

        if self.player.holding_order:
            order = self.player.holding_order
            label = self.font_small.render(
                f'Поднос → №{order.visitor.chair_index + 1} · {len(order.dishes)} бл. · {order.quality_label}',
                True, COLORS['gold_light'])
            surface.blit(label, (15, 650))

        draw_place_hints(surface, self.location, self.player)
        self.hud.draw(surface)
        self.kitchen_icon.draw(surface)
        self.journal_button.draw(surface)
        self.cast_button.draw(surface)
        draw_focus(surface,self)
        self.finish_button.text='СДАТЬ СМЕНУ' if self.ready_to_finish else 'СМЕНА ИДЁТ'
        self.finish_button.draw(surface)
        draw_footer(surface,self)
        draw_feedback(surface,self)

        if self.cast_panel:
            self.cast_panel.draw(surface)
        self.dialogue.draw(surface)

        if self.orders_panel:
            self.orders_panel.draw(surface)
        if self.kitchen_panel:
            self.kitchen_panel.draw(surface)
        if self.confirm_dialog:
            self.confirm_dialog.draw(surface)
        if self.story_panel:
            self.story_panel.draw(surface)

        self.fade.draw(surface)


class ConfirmDialog:
    def __init__(self, font, confirm_callback, cancel_callback):
        self.font = font
        self.confirm_callback = confirm_callback
        self.cancel_callback = cancel_callback
        self.rect = pygame.Rect(400, 250, 480, 200)
        self.btn_yes = Button(450, 380, 150, 40, 'ДА', font, callback=confirm_callback)
        self.btn_no = Button(680, 380, 150, 40, 'НЕТ', font, callback=cancel_callback)

    def handle_event(self, event):
        self.btn_yes.handle_event(event)
        self.btn_no.handle_event(event)

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLORS['panel_bg'], self.rect, border_radius=10)
        pygame.draw.rect(surface, COLORS['gold'], self.rect, width=3, border_radius=10)

        text = self.font.render('Вернуться в главное меню?', True, COLORS['cream'])
        text_rect = text.get_rect(center=(self.rect.centerx, self.rect.y + 50))
        surface.blit(text, text_rect)

        warning = self.font.render('Середина смены не сохранится.', True, COLORS['gold_light'])
        surface.blit(warning, warning.get_rect(center=(self.rect.centerx, self.rect.y + 95)))
        self.btn_yes.draw(surface)
        self.btn_no.draw(surface)


class OrdersPanel:
    def __init__(self, font, font_small, visitors, characters):
        self.font = font
        self.font_small = font_small
        self.visitors = visitors
        self.characters = characters
        self.rect = pygame.Rect(50, 100, 500, 550)

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLORS['panel_bg'], self.rect, border_radius=10)
        pygame.draw.rect(surface, COLORS['gold'], self.rect, width=3, border_radius=10)

        title = self.font.render('АКТИВНЫЕ ЗАКАЗЫ', True, COLORS['gold_light'])
        surface.blit(title, (self.rect.centerx - title.get_width() // 2, self.rect.y + 20))

        y = self.rect.y + 70
        active_orders = [v for v in self.visitors
                         if v.order and v.state not in ('gone', 'leaving')]

        if not active_orders:
            text = self.font_small.render('Нет активных заказов', True, COLORS['cream'])
            surface.blit(text, (self.rect.centerx - text.get_width() // 2, y + 100))
        else:
            for v in active_orders:
                card_width = 420
                card_height = 80
                card_x = self.rect.x + (self.rect.width - card_width) // 2
                card_y = y

                card_rect = pygame.Rect(card_x, card_y, card_width, card_height)
                pygame.draw.rect(surface, (40, 30, 60), card_rect, border_radius=40)
                pygame.draw.rect(surface, COLORS['gold'], card_rect, width=2, border_radius=40)

                char = self.characters.get(v.character_key)
                avatar_zone_size = 50
                avatar_x = card_x + 15
                avatar_y = card_y + (card_height - avatar_zone_size) // 2

                if char and char.chibi:
                    scale = 0.08
                    w = int(char.chibi.get_width() * scale)
                    h = int(char.chibi.get_height() * scale)
                    scaled = pygame.transform.scale(char.chibi, (w, h))
                    surf_x = avatar_x + (avatar_zone_size - w) // 2
                    surf_y = avatar_y + (avatar_zone_size - h) // 2
                    surface.blit(scaled, (surf_x, surf_y))

                text_x = card_x + 80

                name_text = self.font_small.render(f'Стол №{v.chair_index + 1}', True, COLORS['cream'])
                surface.blit(name_text, (text_x, card_y + 12))

                if v.order:
                    dish_names = ', '.join(d.name for d in v.order.dishes)
                    dish_price = sum(d.price for d in v.order.dishes)

                    dish_text = self.font_small.render(f'{len(v.order.dishes)} бл. · ' + dish_names[:23] + ('…' if len(dish_names) > 23 else ''), True, COLORS['gold'])
                    surface.blit(dish_text, (text_x, card_y + 36))

                    price_text = self.font_small.render(f'{dish_price} монет', True, COLORS['gold_light'])
                    price_x = card_x + card_width - price_text.get_width() - 15
                    surface.blit(price_text, (price_x, card_y + 36))

                status_map = {
                    OrderStatus.COOKING: 'Готовится',
                    OrderStatus.READY: 'Готов',
                    OrderStatus.ACCEPTED: 'В очереди'
                }
                status = status_map.get(v.order.status, '')
                status_text = self.font_small.render(status, True, COLORS['gold_light'])
                surface.blit(status_text, (text_x, card_y + 60))

                y += card_height + 20


class KitchenPanel:
    def __init__(self, font, font_small, kitchen, character, talk_callback):
        self.font, self.font_small = font, font_small
        self.kitchen, self.character = kitchen, character
        self.rect = pygame.Rect(35, 100, 660, 560)
        self.card_rects, self.priority_rects = [], []
        self.talk_button = Button(760, 580, 360, 45, 'ПОЗВАТЬ ПОВАРА',
                                  font_small, callback=talk_callback)

    def get_clicked_order(self, pos):
        return next((o for rect, o in self.card_rects if rect.collidepoint(pos)), None)

    def get_priority_order(self, pos):
        return next((o for rect, o in self.priority_rects if rect.collidepoint(pos)), None)

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        surface.blit(overlay, (0, 0))
        if self.character.full:
            from cast_ui import fit_sprite
            image, rect = fit_sprite(self.character.full, pygame.Rect(770, 175, 350, 375))
            if image:
                surface.blit(image, rect)
        label = self.font.render('Раздача · 2 места на кухне', True, COLORS['gold_light'])
        surface.blit(label, label.get_rect(center=(960, 145)))
        self.talk_button.draw(surface)
        pygame.draw.rect(surface, COLORS['panel_bg'], self.rect, border_radius=10)
        pygame.draw.rect(surface, COLORS['gold'], self.rect, 2, border_radius=10)
        used = 'использован' if self.kitchen.priority_used else 'доступен'
        title = self.font.render(f'КУХНЯ · срочный заказ: {used}', True, COLORS['gold_light'])
        surface.blit(title, (55, 118))
        self.card_rects, self.priority_rects = [], []
        if not self.kitchen.queue:
            surface.blit(self.font.render('Заказов пока нет', True, COLORS['cream']), (70, 200))
        for i, order in enumerate(self.kitchen.queue):
            card = pygame.Rect(55, 160 + i * 96, 620, 88)
            self.card_rects.append((card, order))
            color = (90, 190, 110) if order.status == OrderStatus.READY else COLORS['gold']
            pygame.draw.rect(surface, (40, 30, 60), card, border_radius=8)
            pygame.draw.rect(surface, color, card, 1, border_radius=8)
            text = f'Стол №{order.visitor.chair_index + 1} · {order.cost} монет'
            surface.blit(self.font_small.render(text, True, COLORS['gold_light']), (card.x + 12, card.y + 5))
            names = ' + '.join(d.name for d in order.dishes)
            for row, line in enumerate(wrap(names, self.font_small, 590)[:2]):
                surface.blit(self.font_small.render(line, True, COLORS['cream']), (card.x + 12, card.y + 24 + row * 16))
            if order.status == OrderStatus.ACCEPTED:
                status, progress = 'Ожидает свободное место', 0
                if not self.kitchen.priority_used:
                    button = pygame.Rect(card.right - 100, card.y + 53, 90, 27)
                    self.priority_rects.append((button, order))
                    pygame.draw.rect(surface, COLORS['red'], button, border_radius=5)
                    label = self.font_small.render('СРОЧНО', True, COLORS['gold_light'])
                    surface.blit(label, label.get_rect(center=button.center))
            elif order.status == OrderStatus.READY:
                status, progress = f'{order.quality_label} · нажми, чтобы взять', order.freshness
            else:
                status, progress = 'Готовится', min(1, order.cook_progress / max(1, order.total_cook_time))
            surface.blit(self.font_small.render(status, True, color), (card.x + 12, card.y + 56))
            bar = pygame.Rect(card.x + 12, card.bottom - 10, 470, 5)
            pygame.draw.rect(surface, (20, 20, 25), bar)
            pygame.draw.rect(surface, color, (bar.x, bar.y, int(bar.w * progress), bar.h))
