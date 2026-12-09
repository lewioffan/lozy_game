import pygame
import random
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT, ASSETS
from ui import HUD, DialogueBox, Button
from characters import create_characters, GUEST_POOL
from models import (Player, Visitor, Kitchen, GameDay, Dish, OrderStatus)
from settings import GAME_SETTINGS


VISITOR_NAMES = ['Делоне Эрвье', 'Марк Вандер', 'Софи Лоран',
                 'Анри Дюваль', 'Клэр Монро', 'Жан Пьер', 'Эмили Роуз']

MAX_VISITORS = 5
SPAWN_MIN_INTERVAL = 8000
SPAWN_MAX_INTERVAL = 18000

CHAIRS = [
    (210, 340), (210, 430), (210, 520),
    (360, 340), (360, 430), (360, 520),
    (580, 340), (580, 430), (580, 520),
    (720, 340), (720, 430), (720, 520),
    (940, 340), (940, 430), (940, 520),
    (1090, 340), (1090, 430), (1090, 520),
]

CHAR_SCALE = 0.1


class GameScene:
    def __init__(self, game, day_number=1):
        self.game = game
        self.characters = create_characters()
        self.hud = HUD(pygame.font.SysFont('georgia', 22, bold=True),
                       pygame.font.SysFont('georgia', 16))
        self.dialogue = DialogueBox(pygame.font.SysFont('georgia', 22, bold=True),
                                    pygame.font.SysFont('georgia', 20))

        self.font = pygame.font.SysFont('georgia', 18)
        self.font_big = pygame.font.SysFont('georgia', 24, bold=True)
        self.font_small = pygame.font.SysFont('georgia', 14)

        self.hud.btn_menu.callback = self._confirm_menu
        self.hud.btn_orders.callback = self._toggle_orders

        self.kitchen = Kitchen(150, 120)
        self.player = Player(1150, 620)
        self.day = GameDay(day_number, start_hour=9, end_hour=23, duration_ms=840000)

        self.dishes = Dish.load_menu()

        # Ротация гостей
        self.guest_pool = list(GUEST_POOL)
        self.guest_index = 0

        self.visitors = []
        self.spawn_timer = 0
        self.next_spawn_delay = self._random_spawn_delay()

        self.hint_text = 'Кликни по посетителю, чтобы принять заказ.'
        self.pending_action = None
        self.pending_visitor = None

        self.confirm_dialog = None
        self.orders_panel = None
        self.kitchen_panel = None

        self.kitchen_icon = Button(380, 15, 120, 35, 'КУХНЯ',
                                   self.font_small, callback=self._toggle_kitchen)

        try:
            self.bg = pygame.image.load(ASSETS['bg_restaurant']).convert()
            self.bg = pygame.transform.scale(self.bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except FileNotFoundError:
            self.bg = None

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
        self.game.change_scene('menu')

    def _cancel_menu(self):
        self.confirm_dialog = None

    def _toggle_orders(self):
        if self.orders_panel:
            self.orders_panel = None
        else:
            self.orders_panel = OrdersPanel(self.font, self.font_small, self.visitors, self.characters)

    def _toggle_kitchen(self):
        if self.kitchen_panel:
            self.kitchen_panel = None
        else:
            self.kitchen_panel = KitchenPanel(self.font, self.font_small, self.kitchen)

    def _draw_chibi_centered(self, surface, character, center_x, center_y, scale):
        character.draw_chibi_centered(surface, center_x, center_y, scale)

    def handle_event(self, event):
        if self.kitchen_icon.handle_event(event):
            return
        if self.hud.btn_menu.handle_event(event):
            return
        if self.hud.btn_orders.handle_event(event):
            return

        if self.confirm_dialog:
            self.confirm_dialog.handle_event(event)
            return

        if self.orders_panel:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not self.orders_panel.rect.collidepoint(event.pos):
                    self.orders_panel = None
            return

        if self.kitchen_panel:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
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

        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return

        mx, my = event.pos

        if self.dialogue.visible:
            self.dialogue.hide()
            return

        if self.kitchen_icon.rect.collidepoint((mx, my)):
            self._toggle_kitchen()
            return

        for v in self.visitors:
            if v.state in ('gone', 'leaving', 'entering'):
                continue
            if abs(mx - v.x) < 30 and abs(my - v.y) < 30:
                self.player.move_to(v.x, v.y + 30)
                self.pending_action = 'visitor'
                self.pending_visitor = v
                if self.player.holding_order and self.player.holding_order.visitor is v:
                    self.hint_text = f'Несу заказ для {v.name}...'
                else:
                    self.hint_text = f'Иду к {v.name}...'
                return

    def _execute_pending_action(self):
        if self.pending_action is None:
            return

        action = self.pending_action

        if action == 'kitchen':
            if self.player.holding_order and self.player.holding_order.status == OrderStatus.ACCEPTED:
                self.player.holding_order.status = OrderStatus.COOKING
                self.kitchen.add(self.player.holding_order)
                self.player.holding_order = None
                self.hint_text = 'Заказ передан на кухню.'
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
                    self.day.tips += tip
                    self.day.served += 1
                    self.hint_text = f'Получено {payment} монет (чаевые: {tip})!'
                else:
                    self.day.errors += 1
                    self.hint_text = 'Гость уже ушёл...'
                self.player.holding_order = None
            # Потом — приём нового заказа
            elif v and v.state == 'sitting' and v.order is None:
                v.state = 'thinking'
                v.think_timer = 0
                self.hint_text = f'{v.name} думает над заказом...'

        self.pending_action = None
        self.pending_visitor = None

    def spawn_visitor(self):
        occupied = set(v.chair_index for v in self.visitors
                       if v.state not in ('gone', 'leaving', 'entering'))
        if len(occupied) >= MAX_VISITORS:
            return

        free = [i for i in range(len(CHAIRS)) if i not in occupied]
        if not free:
            return

        idx = random.choice(free)
        name = random.choice(VISITOR_NAMES)
        character_key = self._get_next_guest_key()
        patience = random.randint(40000, 70000)
        v = Visitor(name, idx, character_key, patience=patience)
        self.visitors.append(v)

    def update(self, dt):
        self.player.update()

        if self.player.reached_target() and self.pending_action is not None:
            self._execute_pending_action()

        # Обработка думающих посетителей
        for v in self.visitors:
            if v.state == 'thinking':
                v.update(dt, CHAIRS)
                if v.state == 'waiting':
                    dish = v.choose_dish(self.dishes)
                    v.take_order(dish)
                    v.order.status = OrderStatus.COOKING
                    self.kitchen.add(v.order)
                    dialogue_text = f'Я бы хотел {dish.name}, пожалуйста.'
                    guest_char = self.characters.get(v.character_key)
                    self.dialogue.show(v.name, dialogue_text, character=guest_char)
                    self.hint_text = f'{v.name} заказал {dish.name}. Заказ на кухне.'

        self.kitchen.update(dt)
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
            if v.state == 'gone':
                if v.order and v.order.status not in (OrderStatus.COMPLETED, OrderStatus.CANCELLED):
                    self.day.left += 1
                    self.day.errors += 1
        self.visitors = [v for v in self.visitors if v.state != 'gone']

        self.hud.day = self.day.number
        self.hud.earned = self.day.earned
        self.hud.tips = self.day.tips
        self.hud.time = self.day.time_string

        if self.day.finished:
            self.game.end_day({
                'served': self.day.served,
                'orders': self.day.served,
                'errors': self.day.errors,
                'left': self.day.left,
                'earned': self.day.earned,
                'tips': self.day.tips,
            }, self.day.number)

    def draw(self, surface):
        if self.bg:
            surface.blit(self.bg, (0, 0))
        else:
            surface.fill((60, 30, 20))

        # Посетители
        for v in self.visitors:
            if v.state == 'gone':
                continue

            guest_char = self.characters.get(v.character_key)
            if guest_char is None:
                guest_char = self.characters.get('red_girl')
            guest_char.draw_chibi_centered(surface, v.x, v.y, CHAR_SCALE)

            # Полоска терпения — только когда ждёт заказ
            if v.state == 'waiting' and GAME_SETTINGS['patience_enabled']:
                bar_w = 40
                bar_h = 6
                bar_x = v.x - bar_w // 2
                bar_y = v.y - 40
                pygame.draw.rect(surface, (40, 40, 40), (bar_x, bar_y, bar_w, bar_h))
                fill = int(bar_w * v.patience / 100)
                if v.patience > 50:
                    color = (80, 200, 80)
                elif v.patience > 20:
                    color = (220, 200, 60)
                else:
                    color = (220, 60, 60)
                pygame.draw.rect(surface, color, (bar_x, bar_y, fill, bar_h))

            # Статус
            status = {'entering': 'Идёт...', 'sitting': 'Ждёт',
                      'thinking': 'Думает...', 'waiting': 'Ждёт заказ',
                      'eating': 'Ест', 'leaving': 'Уходит'}.get(v.state, '')
            if v.order and v.order.status == OrderStatus.READY:
                status = 'Готово!'
            st = self.font_small.render(status, True, COLORS['cream'])
            st_x = v.x - st.get_width() // 2
            st_y = v.y - 55
            surface.blit(st, (st_x, st_y))

        # Официант
        self.characters['heroine'].draw_chibi_centered(surface,
                                                       self.player.x, self.player.y, CHAR_SCALE)

        if self.player.holding_order:
            pygame.draw.circle(surface, COLORS['gold_light'],
                               (self.player.x + 10, self.player.y - 15), 6)
            pygame.draw.circle(surface, COLORS['gold'],
                               (self.player.x + 10, self.player.y - 15), 6, 2)

        self.hud.draw(surface)
        self.kitchen_icon.draw(surface)

        hint = self.font.render(self.hint_text, True, COLORS['gold_light'])
        hint_bg = pygame.Surface((hint.get_width() + 20, 30), pygame.SRCALPHA)
        hint_bg.fill((0, 0, 0, 150))
        surface.blit(hint_bg, (10, SCREEN_HEIGHT - 35))
        surface.blit(hint, (20, SCREEN_HEIGHT - 32))

        active = len([v for v in self.visitors
                      if v.state not in ('gone', 'leaving', 'entering')])
        count_text = self.font.render(f'Посетителей: {active}/{MAX_VISITORS}',
                                      True, COLORS['cream'])
        surface.blit(count_text, (SCREEN_WIDTH - 200, SCREEN_HEIGHT - 35))

        self.dialogue.draw(surface)

        if self.orders_panel:
            self.orders_panel.draw(surface)
        if self.kitchen_panel:
            self.kitchen_panel.draw(surface)
        if self.confirm_dialog:
            self.confirm_dialog.draw(surface)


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

                name_text = self.font_small.render(v.name, True, COLORS['cream'])
                surface.blit(name_text, (text_x, card_y + 12))

                if v.order:
                    dish_names = ', '.join(d.name for d in v.order.dishes)
                    dish_price = sum(d.price for d in v.order.dishes)

                    dish_text = self.font_small.render(f'Заказ: {dish_names}', True, COLORS['gold'])
                    surface.blit(dish_text, (text_x, card_y + 36))

                    price_text = self.font_small.render(f'{dish_price} монет', True, COLORS['gold_light'])
                    price_x = card_x + card_width - price_text.get_width() - 15
                    surface.blit(price_text, (price_x, card_y + 36))

                status_map = {
                    OrderStatus.COOKING: 'Готовится',
                    OrderStatus.READY: 'Готов',
                    OrderStatus.ACCEPTED: 'Принят'
                }
                status = status_map.get(v.order.status, '')
                status_text = self.font_small.render(status, True, COLORS['gold_light'])
                surface.blit(status_text, (text_x, card_y + 60))

                y += card_height + 20


class KitchenPanel:
    def __init__(self, font, font_small, kitchen):
        self.font = font
        self.font_small = font_small
        self.kitchen = kitchen
        self.rect = pygame.Rect(50, 100, 450, 500)
        self.card_rects = []

    def get_clicked_order(self, pos):
        for rect, order in self.card_rects:
            if rect.collidepoint(pos):
                return order
        return None

    def draw(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLORS['panel_bg'], self.rect, border_radius=10)
        pygame.draw.rect(surface, COLORS['gold'], self.rect, width=3, border_radius=10)

        title = self.font.render('КУХНЯ', True, COLORS['gold_light'])
        surface.blit(title, (self.rect.centerx - title.get_width() // 2, self.rect.y + 15))

        y = self.rect.y + 70
        self.card_rects = []

        if not self.kitchen.queue:
            text = self.font_small.render('Нет заказов', True, COLORS['cream'])
            surface.blit(text, (self.rect.centerx - text.get_width() // 2, y + 50))
        else:
            for order in self.kitchen.queue:
                card_width = 380
                card_height = 80
                card_x = self.rect.x + (self.rect.width - card_width) // 2
                card_y = y

                card_rect = pygame.Rect(card_x, card_y, card_width, card_height)
                self.card_rects.append((card_rect, order))

                if order.status == OrderStatus.READY:
                    border_color = (80, 200, 80)
                else:
                    border_color = COLORS['gold']
                pygame.draw.rect(surface, (40, 30, 60), card_rect, border_radius=10)
                pygame.draw.rect(surface, border_color, card_rect, width=2, border_radius=10)

                dish_names = ', '.join(d.name for d in order.dishes)
                dish_text = self.font_small.render(dish_names, True, COLORS['cream'])
                surface.blit(dish_text, (card_x + 15, card_y + 8))

                visitor_text = self.font_small.render(f'Для: {order.visitor.name}', True, COLORS['gold'])
                surface.blit(visitor_text, (card_x + 15, card_y + 30))

                bar_x = card_x + 15
                bar_y = card_y + 52
                bar_w = card_width - 30
                bar_h = 22

                pygame.draw.rect(surface, (30, 30, 30), (bar_x, bar_y, bar_w, bar_h), border_radius=8)

                if order.status == OrderStatus.COOKING:
                    prog = min(order.cook_progress / order.total_cook_time, 1.0)
                    fill_w = int(bar_w * prog)
                    pygame.draw.rect(surface, COLORS['gold'], (bar_x, bar_y, fill_w, bar_h), border_radius=8)
                elif order.status == OrderStatus.READY:
                    pygame.draw.rect(surface, (80, 200, 80), (bar_x, bar_y, bar_w, bar_h), border_radius=8)
                    ready_text = self.font_small.render('ГОТОВО!', True, COLORS['white'])
                    rt_rect = ready_text.get_rect(center=(bar_x + bar_w // 2, bar_y + bar_h // 2))
                    surface.blit(ready_text, rt_rect)

                y += card_height + 15