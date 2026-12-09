import pygame
from fonts import get_font
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT, ASSETS
from ui import Button, Transition
from settings import GAME_SETTINGS


def draw_text_with_shadow(surface, text, font, x, y, fill_color,
                          shadow_color=(0, 0, 0), shadow_offset=3, shadow_alpha=140):
    shadow_surf = font.render(text, True, shadow_color)
    shadow_surf.set_alpha(shadow_alpha)
    surface.blit(shadow_surf, (x + shadow_offset, y + shadow_offset))
    main_surf = font.render(text, True, fill_color)
    surface.blit(main_surf, (x, y))


class SettingsDialog:
    """Модальное окно настроек поверх главного меню."""
    def __init__(self, font):
        self.font = font
        self.rect = pygame.Rect(SCREEN_WIDTH // 2 - 320, SCREEN_HEIGHT // 2 - 170, 640, 340)
        self.btn_toggle = Button(self.rect.x + 70, self.rect.y + 120, 500, 60,
                                 '', font, callback=self._toggle)
        self.btn_close = Button(self.rect.centerx - 120, self.rect.y + 250, 240, 50,
                                'ЗАКРЫТЬ', font, callback=self._close)
        self._update_toggle_text()

    def _update_toggle_text(self):
        state = 'ВКЛ' if GAME_SETTINGS['patience_enabled'] else 'ВЫКЛ'
        self.btn_toggle.text = f'ТЕРПЕНИЕ ГОСТЕЙ: {state}'

    def _toggle(self):
        GAME_SETTINGS['patience_enabled'] = not GAME_SETTINGS['patience_enabled']
        self._update_toggle_text()

    def _close(self):
        self.closed = True

    def handle_event(self, event):
        self.btn_toggle.handle_event(event)
        self.btn_close.handle_event(event)

    def draw(self, surface):
        # Затемнение
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        # Окно
        pygame.draw.rect(surface, COLORS['panel_bg'], self.rect, border_radius=12)
        pygame.draw.rect(surface, COLORS['gold'], self.rect, width=3, border_radius=12)

        title = self.font.render('НАСТРОЙКИ', True, COLORS['gold_light'])
        surface.blit(title, title.get_rect(center=(self.rect.centerx, self.rect.y + 50)))

        # Кнопка-переключатель: цвет зависит от состояния
        if GAME_SETTINGS['patience_enabled']:
            self.btn_toggle.hovered_color = (80, 200, 80)
        self.btn_toggle.draw(surface)
        # Перекрашиваем рамку в зелёный/красный поверх
        color = (80, 200, 80) if GAME_SETTINGS['patience_enabled'] else (220, 60, 60)
        pygame.draw.rect(surface, color, self.btn_toggle.rect, width=3, border_radius=8)

        hint = get_font('georgia', 14).render(
            'ВЫКЛ — гости ждут заказ сколько угодно', True, COLORS['cream'])
        surface.blit(hint, hint.get_rect(center=(self.rect.centerx, self.rect.y + 215)))

        self.btn_close.draw(surface)


class MainMenu:
    def __init__(self, game):
        self.game = game

        try:
            self.font_title = pygame.font.Font('assets/fonts/title.ttf', 90)
            self.font_subtitle = pygame.font.Font('assets/fonts/ui.ttf', 26)
            self.font_button = pygame.font.Font('assets/fonts/ui.ttf', 32)
            self.font_menu_label = pygame.font.Font('assets/fonts/ui.ttf', 22)
            self.font_small = pygame.font.Font('assets/fonts/ui.ttf', 18)
        except FileNotFoundError:
            self.font_title = get_font('georgia', 90, bold=True)
            self.font_subtitle = get_font('georgia', 26)
            self.font_button = get_font('georgia', 32, bold=True)
            self.font_menu_label = get_font('georgia', 22, bold=True)
            self.font_small = get_font('georgia', 18)

        self.transition = Transition()

        btn_w, btn_h = 320, 65
        btn_x = SCREEN_WIDTH - btn_w - 100
        self.notice = 'Автосохранение между главами. Темы: семейный конфликт, пропажа ребёнка.'
        self.buttons = [
            Button(btn_x, 300, btn_w, btn_h, 'ПРОДОЛЖИТЬ', self.font_button,
                   callback=self.continue_game),
            Button(btn_x, 380, btn_w, btn_h, 'НОВАЯ ИГРА', self.font_button,
                   callback=self.start_game),
            Button(btn_x, 460, btn_w, btn_h, 'НАСТРОЙКИ', self.font_button,
                   callback=self.open_settings),
            Button(btn_x, 540, btn_w, btn_h, 'ВЫХОД', self.font_button,
                   callback=self.quit_game),
        ]

        self.btn_center_x = btn_x + btn_w // 2
        self.menu_label_y = 260

        self.settings_dialog = None

        try:
            self.bg = pygame.image.load(ASSETS['bg_menu']).convert()
            self.bg = pygame.transform.scale(self.bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except FileNotFoundError:
            self.bg = None

    def continue_game(self):
        if not self.game.continue_game():
            self.notice = 'Сохранение не найдено или повреждено. Можно начать новую игру.'

    def start_game(self):
        if self.settings_dialog:
            return
        self.transition.start(lambda: self.game.change_scene('game'))

    def open_settings(self):
        self.settings_dialog = SettingsDialog(self.font_button)
        self.settings_dialog.closed = False

    def quit_game(self):
        self.game.running = False

    def handle_event(self, event):
        if self.transition.active:
            return

        # Окно настроек — перехватывает все события
        if self.settings_dialog:
            self.settings_dialog.handle_event(event)
            if getattr(self.settings_dialog, 'closed', False):
                self.settings_dialog = None
            return

        for btn in self.buttons:
            if btn.handle_event(event):
                return

    def draw(self, surface):
        if self.bg:
            surface.blit(self.bg, (0, 0))
        else:
            for y in range(SCREEN_HEIGHT):
                ratio = y / SCREEN_HEIGHT
                r = int(25 + 30 * ratio)
                g = int(18 + 20 * ratio)
                b = int(45 + 40 * ratio)
                pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        draw_text_with_shadow(surface, 'Нефритовые', self.font_title,
                              60, 60, (255, 255, 255), (0, 0, 0), 4, 180)
        draw_text_with_shadow(surface, 'ЛОЗЫ', self.font_title,
                              60, 155, (255, 255, 255), (0, 0, 0), 4, 180)
        draw_text_with_shadow(surface, '— РЕСТОРАН —', self.font_subtitle,
                              60, 250, COLORS['gold_light'], (0, 0, 0), 2, 160)

        menu_text = '— ГЛАВНОЕ МЕНЮ —'
        text_width = self.font_menu_label.size(menu_text)[0]
        label_x = self.btn_center_x - text_width // 2
        draw_text_with_shadow(surface, menu_text, self.font_menu_label,
                              label_x, self.menu_label_y,
                              COLORS['gold_light'], (0, 0, 0), 2, 160)

        for btn in self.buttons:
            btn.draw(surface)
        notice = self.font_small.render(self.notice, True, COLORS['cream'])
        if notice.get_width() > SCREEN_WIDTH - 40:
            notice = get_font('ui', 16).render(self.notice, True, COLORS['cream'])
        surface.blit(notice, notice.get_rect(center=(SCREEN_WIDTH // 2, 690)))

        self.transition.draw(surface)

        # Окно настроек поверх всего
        if self.settings_dialog:
            self.settings_dialog.draw(surface)

    def update(self, dt):
        self.transition.update()