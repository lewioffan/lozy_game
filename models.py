import json
import math
import random
import pygame
from enum import Enum
from settings import GAME_SETTINGS


class OrderStatus(Enum):
    NONE = 'нет'
    ACCEPTED = 'Принят'
    COOKING = 'Готовится'
    READY = 'Готов'
    DELIVERED = 'Доставлен'
    COMPLETED = 'Завершён'
    CANCELLED = 'Отменён'


class Dish:
    def __init__(self, data):
        self.id = data['id']
        self.name = data['name']
        self.price = data['price']
        self.cook_time = data['cook_time']
        self.type = data['type']
        self.chance = data.get('chance', 10)

    @staticmethod
    def load_menu(path='data/menu.json'):
        with open(path, 'r', encoding='utf-8') as f:
            return [Dish(d) for d in json.load(f)]


class Order:
    def __init__(self, visitor, dishes):
        self.visitor = visitor
        self.dishes = dishes
        self.status = OrderStatus.ACCEPTED
        self.ready_age_ms = 0
        self.mistaken_places = set()
        self.cook_progress = 0
        self.total_cook_time = sum(d.cook_time for d in dishes)

    @property
    def cost(self):
        return sum(d.price for d in self.dishes)

    @property
    def freshness(self):
        return max(0.4, 1.0 - self.ready_age_ms / 50000)

    @property
    def quality_label(self):
        if self.freshness >= .85:
            return 'Горячее'
        if self.freshness >= .6:
            return 'Остывает'
        return 'Остыло'

    def age(self, dt):
        if self.status == OrderStatus.READY:
            self.ready_age_ms += max(0, dt)

    def update_cooking(self, dt):
        if self.status != OrderStatus.COOKING:
            return
        self.cook_progress += dt
        if self.cook_progress >= self.total_cook_time:
            self.status = OrderStatus.READY

    def cancel(self):
        self.status = OrderStatus.CANCELLED


class Visitor:
    def __init__(self, name, chair_index, character_key, patience=60000):
        self.name = name
        self.chair_index = chair_index
        self.character_key = character_key  # ключ персонажа из GUEST_POOL
        self.patience = 100.0
        self.max_patience_ms = patience
        self.order = None
        self.state = 'entering'
        self.facing = 'left'
        self.walk_ms = 0
        self.x = 1250
        self.y = 650
        self.target_x = 0
        self.target_y = 0
        self.eat_timer = 0
        self.think_timer = 0

    def update(self, dt, chairs):
        if self.state in ('entering','leaving'):self.walk_ms += max(0,dt)
        cx, cy = chairs[self.chair_index]
        self.target_x, self.target_y = cx, cy

        if self.state == 'entering':
            speed = 1-math.exp(-max(0,dt)/200)
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            if abs(dx) < 3 and abs(dy) < 3:
                self.x, self.y = cx, cy
                self.facing = 'right' if cx < 640 else 'left'
                self.state = 'sitting'
            else:
                self.x += dx * speed
                self.y += dy * speed

        elif self.state == 'sitting':
            self.facing = 'right' if self.x < 640 else 'left'

        elif self.state == 'thinking':
            self.think_timer += dt
            if self.think_timer > 1500:
                self.think_timer = 0
                self.state = 'waiting'

        elif self.state == 'waiting':
            if GAME_SETTINGS['patience_enabled']:
                self.patience -= (dt / self.max_patience_ms) * 100
                if self.patience <= 0:
                    self.patience = 0
                    self.state = 'leaving'
                    if self.order:
                        self.order.cancel()

        elif self.state == 'eating':
            self.eat_timer += dt
            if self.eat_timer > 4000:
                self.state = 'leaving'

        elif self.state == 'leaving':
            self.facing = 'right'
            dx = 1280 - self.x
            dy = 700 - self.y
            speed=1-math.exp(-max(0,dt)/150)
            self.x += dx*speed
            self.y += dy*speed
            if abs(dx) < 20 and abs(dy) < 20:
                self.state = 'gone'

    def choose_dish(self, dishes):
        weights = [d.chance for d in dishes]
        chosen = random.choices(dishes, weights=weights, k=1)[0]
        return chosen

    def choose_order(self, dishes, allow_combo=False):
        first = self.choose_dish(dishes)
        rest = [dish for dish in dishes if dish.id != first.id and dish.type==first.type]
        if allow_combo and rest and random.random() < .45:
            return [first, self.choose_dish(rest)]
        return [first]

    def take_order(self, dish):
        if self.order is not None:
            return None
        self.order = Order(self, list(dish) if isinstance(dish, (list, tuple)) else [dish])
        return self.order

    def deliver(self):
        if not self.order or self.order.status != OrderStatus.READY:
            return 0
        if self.patience <= 0:
            self.order.cancel()
            return 0
        self.order.status = OrderStatus.DELIVERED
        payment = self.order.cost
        tip = int(payment * (self.patience / 100) * 0.3 * self.order.freshness)
        self.order.status = OrderStatus.COMPLETED
        self.order = None
        self.state = 'eating'
        return payment + tip


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.target_x = x
        self.target_y = y
        self.speed = 0.12
        self.holding_order = None
        self.walk_ms = 0
        self.moving = False
        self.facing = 'left'
        self.rect = pygame.Rect(x, y, 40, 40)

    def move_to(self, x, y):
        self.target_x = x
        self.target_y = y

    def update(self):
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        if abs(dx) > 2 or abs(dy) > 2:
            self.x += dx * self.speed
            self.y += dy * self.speed
        self.rect.topleft = (self.x, self.y)

    def reached_target(self):
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        return abs(dx) < 5 and abs(dy) < 5


class Kitchen:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.queue = []
        self.capacity = 2
        self.priority_used = False

    def _start_next(self):
        available = self.capacity - sum(o.status == OrderStatus.COOKING for o in self.queue)
        for order in self.queue:
            if available <= 0:
                break
            if order.status == OrderStatus.ACCEPTED:
                order.status = OrderStatus.COOKING
                available -= 1

    def add(self, order):
        if order.status == OrderStatus.CANCELLED:
            return
        if order in self.queue:
            return
        order.status = OrderStatus.ACCEPTED
        self.queue.append(order)
        self._start_next()

    def prioritize(self, order):
        if self.priority_used or order not in self.queue or order.status != OrderStatus.ACCEPTED:
            return False
        first_waiting = next((o for o in self.queue if o.status == OrderStatus.ACCEPTED), None)
        if first_waiting is order:
            return False
        self.queue.remove(order)
        self.queue.insert(0, order)
        self.priority_used = True
        return True

    def update(self, dt):
        self.queue = [o for o in self.queue if o.status != OrderStatus.CANCELLED]
        self._start_next()
        for order in list(self.queue):
            if order.status == OrderStatus.READY:
                order.age(dt)
            else:
                order.update_cooking(dt)
        self._start_next()

    def take_ready(self):
        for order in self.queue:
            if order.status == OrderStatus.READY:
                self.queue.remove(order)
                return order
        return None

    def has_ready(self):
        return any(o.status == OrderStatus.READY for o in self.queue)


class GameDay:
    def __init__(self, number, start_hour=9, end_hour=23, duration_ms=840000):
        self.number = number
        self.start_hour = start_hour
        self.end_hour = end_hour
        self.duration = duration_ms
        self.elapsed = 0
        self.earned = 0
        self.tips = 0
        self.served = 0
        self.errors = 0
        self.left = 0

    def update(self, dt):
        self.elapsed += dt

    @property
    def finished(self):
        return self.elapsed >= self.duration

    @property
    def time_string(self):
        progress = min(self.elapsed / self.duration, 1.0)
        total_game_minutes = int(progress * (self.end_hour - self.start_hour) * 60)
        hour = self.start_hour + total_game_minutes // 60
        minute = total_game_minutes % 60
        return f'{hour:02d}:{minute:02d}'