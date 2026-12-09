import pygame
from fonts import get_font
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT
from ui import Button


class EndDayScene:
    def __init__(self, game, stats, day_number):
        self.game = game
        self.stats = stats
        self.day_number = day_number

        self.font_title = get_font('georgia', 48, bold=True)
        self.font_text = get_font('georgia', 26)
        self.font_big = get_font('georgia', 36, bold=True)
        self.font_small = get_font('georgia', 20)

        # Кнопки
        btn_w, btn_h = 280, 55
        center_x = SCREEN_WIDTH // 2
        btn_y = SCREEN_HEIGHT - 130

        self.btn_continue = Button(
            center_x - btn_w - 10, btn_y, btn_w, btn_h,
            'ПРОДОЛЖИТЬ', self.font_text,
            callback=self._continue
        )
        self.btn_menu = Button(
            center_x + 10, btn_y, btn_w, btn_h,
            'В МЕНЮ', self.font_text,
            callback=self._to_menu
        )

    def _continue(self):
        """Переход к следующему дню или в меню если день 10."""
        if self.day_number >= 10:
            # После 10-го дня — в главное меню
            self.game.change_scene('menu')
        else:
            # Следующий день
            self.game.start_next_day(self.day_number + 1)

    def _to_menu(self):
        self.game.change_scene('menu')

    def update(self, dt):
        """Пустой метод — нужен чтобы game.py не падал."""
        pass

    def handle_event(self, event):
        self.btn_continue.handle_event(event)
        self.btn_menu.handle_event(event)

    def draw(self, surface):
        # Затемнение фона
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        # Панель статистики
        panel_w, panel_h = 620, 480
        panel = pygame.Rect(
            (SCREEN_WIDTH - panel_w) // 2,
            (SCREEN_HEIGHT - panel_h) // 2 - 30,
            panel_w, panel_h
        )
        pygame.draw.rect(surface, COLORS['panel_bg'], panel, border_radius=12)
        pygame.draw.rect(surface, COLORS['gold'], panel, width=3, border_radius=12)

        # Заголовок
        title = self.font_title.render('ДЕНЬ ЗАВЕРШЁН', True, COLORS['gold_light'])
        title_rect = title.get_rect(centerx=panel.centerx, y=panel.y + 20)
        surface.blit(title, title_rect)

        # Номер дня
        day_label = self.font_small.render(f'День {self.day_number} из 10', True, COLORS['cream'])
        surface.blit(day_label, day_label.get_rect(centerx=panel.centerx, y=panel.y + 75))

        # Разделитель
        pygame.draw.line(surface, COLORS['gold'],
                         (panel.x + 40, panel.y + 100),
                         (panel.x + panel_w - 40, panel.y + 100), 2)

        # Статистика
        rows = [
            ('Обслужено посетителей:', str(self.stats.get('served', 0))),
            ('Заработано:', f"{self.stats.get('earned', 0)} монет"),
            ('Чаевые:', f"{self.stats.get('tips', 0)} монет"),
            ('Ушло гостей:', str(self.stats.get('left', 0))),
        ]

        y = panel.y + 120
        for label, value in rows:
            lbl = self.font_text.render(label, True, COLORS['cream'])
            val = self.font_text.render(value, True, COLORS['gold_light'])
            surface.blit(lbl, (panel.x + 50, y))
            surface.blit(val, (panel.x + panel_w - 50 - val.get_width(), y))
            y += 45

        # Разделитель
        pygame.draw.line(surface, COLORS['gold'],
                         (panel.x + 40, y),
                         (panel.x + panel_w - 40, y), 2)
        y += 20

        # Итого
        total = self.stats.get('earned', 0) + self.stats.get('tips', 0)
        total_lbl = self.font_big.render('ИТОГО:', True, COLORS['gold_light'])
        total_val = self.font_big.render(f'{total} монет', True, COLORS['gold_light'])
        surface.blit(total_lbl, (panel.x + 50, y))
        surface.blit(total_val, (panel.x + panel_w - 50 - total_val.get_width(), y))

        # Подсказка если последний день
        if self.day_number >= 10:
            end_text = self.font_small.render('Конец первой арки. Поиски Марты продолжаются.', True, COLORS['gold_light'])
            surface.blit(end_text, end_text.get_rect(centerx=panel.centerx, y=panel.y + panel_h - 25))

        route = self.game.story.direction
        label = self.font_small.render(route, True, COLORS['gold_light'])
        surface.blit(label, label.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 20)))

        saved = getattr(self.game, 'save_notice', '') or (
            'Автосохранение: первая арка завершена.' if self.day_number >= 10
            else 'Автосохранение: продолжение с начала следующей главы.')
        save_label = self.font_small.render(saved, True, COLORS['cream'])
        surface.blit(save_label, save_label.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 55)))

        # Кнопки
        self.btn_continue.draw(surface)
        self.btn_menu.draw(surface)