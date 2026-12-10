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
        self.pressed = False

    def draw(self, surface):
        if self.pressed:
            bg_color=(108,43,42)
            border_color=COLORS['gold_light']
            text_color=COLORS['cream']
        elif self.hovered:
            bg_color = (82, 39, 37)
            border_color = COLORS['gold_light']
            text_color = COLORS['gold_light']
        else:
            bg_color = (44,28,27)
            border_color = (158,140,99)
            text_color = COLORS['cream']

        pygame.draw.rect(surface, bg_color, self.rect, border_radius=8)
        pygame.draw.rect(surface, border_color, self.rect, width=1, border_radius=8)

        text_surf = self.font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONUP and event.button==1:
            self.pressed=False
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.callback:
                self.pressed=True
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
        self.page=0
        self.paragraph=0
        self.turns=[p.strip() for p in text.split('\n') if p.strip()] or ['…']

    def advance(self):
        from novel_ui import text_pages
        from fonts import get_dialogue_font
        key=getattr(self.character,'key','')
        if self.page<len(text_pages(self.turns[self.paragraph],get_dialogue_font(key)))-1:self.page+=1
        elif self.paragraph<len(self.turns)-1:self.paragraph+=1;self.page=0
        else:self.hide()

    def hide(self):
        self.visible = False
        self.character = None

    def draw(self, surface):
        if not self.visible:
            return

        from novel_ui import draw_novel
        key = getattr(self.character, 'key', '')
        draw_novel(surface, {key: self.character}, key,self.name,self.turns[self.paragraph],page=self.page,thought=(key=='heroine' and not self.turns[self.paragraph].startswith('—')))
