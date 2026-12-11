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
        pygame.draw.rect(surface, COLORS['panel_bg'], self.rect, border_radius=8)
        pygame.draw.rect(surface, COLORS['gold'], self.rect, width=1, border_radius=8)

        title = self.font.render('НАСТРОЙКИ', True, COLORS['gold_light'])
        surface.blit(title, title.get_rect(center=(self.rect.centerx, self.rect.y + 50)))

        self.btn_toggle.draw(surface)

        hint = get_font('georgia', 14).render(
            'ВЫКЛ — гости ждут заказ сколько угодно', True, COLORS['cream'])
        surface.blit(hint, hint.get_rect(center=(self.rect.centerx, self.rect.y + 215)))

        self.btn_close.draw(surface)


class MainMenu:
    def __init__(self, game):
        self.game = game

        self.font_title=get_font('title',86)
        self.font_subtitle=get_font('ui',24)
        self.font_button=get_font('ui',25)
        self.font_menu_label=get_font('ui',17)
        self.font_small=get_font('ui',17)

        self.transition = Transition()

        btn_w,btn_h=350,50
        btn_x=810
        self.notice=''
        entries=[('Продолжить',self.continue_game),('Новая игра',self.start_game),
                 ('Загрузить',self.open_load),('Настройки',self.open_settings),('Выход',self.quit_game)]
        self.buttons=[Button(btn_x,300+i*62,btn_w,btn_h,label,self.font_button,fn) for i,(label,fn) in enumerate(entries)]
        self.btn_center_x=btn_x+btn_w//2
        self.menu_label_y=260

        self.settings_dialog = None

        try:
            self.bg = pygame.image.load('assets/images/scene_street.png').convert()
            self.bg = pygame.transform.scale(self.bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except FileNotFoundError:
            self.bg = None

    def open_load(self):
        if hasattr(self.game,'controls'):self.game.controls.open('load')

    def continue_game(self):
        if not self.game.continue_game():
            self.notice = 'Сохранение не найдено или повреждено. Можно начать новую игру.'

    def start_game(self):
        if self.settings_dialog:
            return
        from scenes.prologue import Prologue
        self.transition.start(lambda: setattr(self.game, 'current_scene', Prologue(self.game)))

    def open_settings(self):
        if hasattr(self.game,'controls'):
            self.game.controls.open('settings')
            return
        self.settings_dialog = SettingsDialog(self.font_button)
        self.settings_dialog.closed = False

    def quit_game(self):
        self.game.running = False

    def handle_event(self, event):
        if event.type==pygame.MOUSEBUTTONUP and event.button==1:
            for button in self.buttons:button.pressed=False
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
                b = int(16 + 20 * ratio)
                pygame.draw.line(surface, (r, g, b), (0, y), (SCREEN_WIDTH, y))

        veil=pygame.Surface((1280,720),pygame.SRCALPHA);veil.fill((21,13,12,100));surface.blit(veil,(0,0))
        panel=pygame.Surface((430,650),pygame.SRCALPHA);panel.fill((30,20,19,230));surface.blit(panel,(770,35))
        pygame.draw.rect(surface,(170,130,78),(770,35,430,650),1,border_radius=8)
        pygame.draw.line(surface,(185,145,88),(812,254),(1158,254))
        draw_text_with_shadow(surface,'Нефритовые',self.font_title,60,82,(242,218,173),shadow_offset=2)
        draw_text_with_shadow(surface,'лозы',self.font_title,64,162,(242,218,173),shadow_offset=2)
        surface.blit(self.font_subtitle.render('Истории за закрытыми дверями',True,(230,211,183)),(68,281))
        label=self.font_menu_label.render('ДОБРО ПОЖАЛОВАТЬ',True,(206,173,117))
        surface.blit(label,label.get_rect(center=(985,219)))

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