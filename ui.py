import pygame
from fonts import get_font
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT


class Button:
    def __init__(self, x, y, width, height, text, font, callback=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.callback = callback
        self.hovered = False

    def draw(self, surface):
        if self.hovered:
            bg_color = (60, 40, 80)
            border_color = COLORS['gold_light']
            text_color = COLORS['gold_light']
        else:
            bg_color = COLORS['panel_bg']
            border_color = COLORS['gold']
            text_color = COLORS['cream']

        pygame.draw.rect(surface, bg_color, self.rect, border_radius=6)
        pygame.draw.rect(surface, border_color, self.rect, width=2, border_radius=6)

        text_surf = self.font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.callback:
                self.callback()
                return True
        return False


class Transition:
    def __init__(self):
        self.active = False
        self.alpha = 0
        self.target_alpha = 0
        self.speed = 8
        self.callback = None

    def start(self, callback):
        self.active = True
        self.target_alpha = 255
        self.callback = callback

    def update(self):
        if not self.active:
            return
        if self.target_alpha == 255:
            self.alpha = min(self.alpha + self.speed, 255)
            if self.alpha >= 255:
                if self.callback:
                    self.callback()
                self.target_alpha = 0
        else:
            self.alpha = max(self.alpha - self.speed, 0)
            if self.alpha <= 0:
                self.active = False

    def draw(self, surface):
        if self.alpha > 0:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, self.alpha))
            surface.blit(overlay, (0, 0))


class HUD:
    def __init__(self, font_ui, font_small):
        self.font = font_ui
        self.font_small = font_small
        # Единый шрифт для всех значений панели
        self.font_value = get_font('georgia', 26, bold=True)
        self.day = 1
        self.earned = 0
        self.tips = 0
        self.time = '09:00'

        self.btn_menu = Button(20, 15, 200, 35, 'В МЕНЮ', self.font_small, callback=None)
        self.btn_orders = Button(240, 15, 120, 35, 'ЗАКАЗЫ', self.font_small, callback=None)

    def _draw_icon_clock(self, surface, cx, cy, color):
        """Иконка часов, центрированная в точке (cx, cy)."""
        r = 11
        pygame.draw.circle(surface, color, (cx, cy), r, 2)
        # Стрелки
        pygame.draw.line(surface, color, (cx, cy), (cx, cy - 6), 2)
        pygame.draw.line(surface, color, (cx, cy), (cx + 4, cy), 2)

    def _draw_icon_coin(self, surface, cx, cy, gold, dark):
        """Иконка монеты, центрированная в точке (cx, cy)."""
        r = 11
        pygame.draw.circle(surface, gold, (cx, cy), r)
        pygame.draw.circle(surface, dark, (cx, cy), r, 2)
        sym = self.font_small.render('$', True, dark)
        surface.blit(sym, sym.get_rect(center=(cx, cy)))

    def draw(self, surface):
        # Фон панели
        panel = pygame.Rect(0, 0, SCREEN_WIDTH, 60)
        pygame.draw.rect(surface, COLORS['red_dark'], panel)
        pygame.draw.line(surface, COLORS['gold'], (0, 60), (SCREEN_WIDTH, 60), 2)

        # Кнопки слева
        self.btn_menu.draw(surface)
        self.btn_orders.draw(surface)

        # === ПРАВАЯ СЕКЦИЯ: три ровных блока (сдвинуты влево) ===
        cy = 30
        value_color = COLORS['gold_light']

        # Блоки фиксированной ширины, отступ от правого края ~15px
        block1 = (885, 1005)    # ДЕНЬ
        block2 = (1015, 1145)   # ВРЕМЯ
        block3 = (1155, 1265)   # МОНЕТЫ (широкий, чтобы влезало 4-значное число)

        # Разделители между блоками
        pygame.draw.line(surface, COLORS['gold_dark'], (1010, 12), (1010, 48), 2)
        pygame.draw.line(surface, COLORS['gold_dark'], (1150, 12), (1150, 48), 2)

        # Блок 1: ДЕНЬ
        day_text = self.font_value.render(f'День {self.day}', True, value_color)
        surface.blit(day_text, day_text.get_rect(center=((block1[0] + block1[1]) // 2, cy)))

        # Блок 2: часы + время
        time_text = self.font_value.render(self.time, True, value_color)
        gap = 10
        total_w = 22 + gap + time_text.get_width()
        start_x = (block2[0] + block2[1]) // 2 - total_w // 2
        self._draw_icon_clock(surface, start_x + 11, cy, value_color)
        surface.blit(time_text, time_text.get_rect(center=(start_x + 22 + gap + time_text.get_width() // 2, cy)))

        # Блок 3: монета + сумма
        total = self.earned + self.tips
        coins_text = self.font_value.render(f'{total}', True, value_color)
        total_w3 = 22 + gap + coins_text.get_width()
        start_x3 = (block3[0] + block3[1]) // 2 - total_w3 // 2
        self._draw_icon_coin(surface, start_x3 + 11, cy, COLORS['gold'], COLORS['red_dark'])
        surface.blit(coins_text, coins_text.get_rect(center=(start_x3 + 22 + gap + coins_text.get_width() // 2, cy)))


class DialogueBox:
    def __init__(self, font_name, font_text, width=1000, height=200):
        self.width = width
        self.height = height
        # Сдвигаем диалог вправо, чтобы слева было место для модельки
        self.rect = pygame.Rect(
            220,
            SCREEN_HEIGHT - height - 20,
            width, height
        )
        self.font_name = font_name
        self.font_text = font_text
        self.name = ''
        self.text = ''
        self.visible = False
        self.character = None  # взрослая моделька для отображения слева

    def show(self, name, text, character=None):
        self.name = name
        self.text = text
        self.character = character
        self.visible = True

    def hide(self):
        self.visible = False
        self.character = None

    def draw(self, surface):
        if not self.visible:
            return

        # Сначала рисуем взрослую модельку слева (поверх фона, под диалогом)
        if self.character:
            self.character.draw_full_left(surface, max_height=420)

        # Фон диалога
        pygame.draw.rect(surface, COLORS['red_dark'], self.rect)
        pygame.draw.rect(surface, COLORS['gold'], self.rect, width=3)

        for corner in [self.rect.topleft, self.rect.topright,
                       self.rect.bottomleft, self.rect.bottomright]:
            pygame.draw.circle(surface, COLORS['gold_light'], corner, 6)

        # Табличка с именем
        name_box = pygame.Rect(self.rect.x + 20, self.rect.y - 25, 300, 30)
        pygame.draw.rect(surface, COLORS['panel_bg'], name_box)
        pygame.draw.rect(surface, COLORS['gold'], name_box, width=2)
        name_surf = self.font_name.render(self.name, True, COLORS['gold_light'])
        surface.blit(name_surf, (name_box.x + 15, name_box.y + 3))

        # Текст
        words = self.text.split(' ')
        lines = []
        current_line = ''
        for word in words:
            test = current_line + word + ' '
            if self.font_text.size(test)[0] < self.width - 60:
                current_line = test
            else:
                lines.append(current_line)
                current_line = word + ' '
        if current_line:
            lines.append(current_line)

        y = self.rect.y + 40
        for line in lines:
            txt = self.font_text.render(line.strip(), True, (255, 255, 255))
            surface.blit(txt, (self.rect.x + 30, y))
            y += 35