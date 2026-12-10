"""Optional character introductions; named cast never enter the guest queue."""
import pygame
from config import COLORS
from fonts import get_font
from ui import Button
from roster import WAITERS, ROLES

NEW_CAST = ('liam', 'atsuko', 'konrard')
GALLERY_CAST = NEW_CAST + ('phil', 'ruby', 'dori', 'julie', 'polly', 'iva', 'olli', 'morris', 'bri', 'reyn', 'faas')


def fit_sprite(image, box):
    """Tight-alpha fit prevents generated whitespace from changing apparent size."""
    bounds = image.get_bounding_rect(min_alpha=10)
    if not bounds.width or not bounds.height:
        return None, None
    sprite = image.subsurface(bounds)
    factor = min(box.width / bounds.width, box.height / bounds.height)
    sprite = pygame.transform.scale(sprite, (max(1, int(bounds.width * factor)),
                                              max(1, int(bounds.height * factor))))
    return sprite, sprite.get_rect(midbottom=box.midbottom)


def draw_story_cast(surface, characters, keys, font):
    """Fit one or two portraits inside the reserved left column."""
    width = 280 // len(keys)
    for i, key in enumerate(keys):
        character = characters.get(key)
        if character is None:
            continue
        box = pygame.Rect(10 + i * width, 240, width - 8, 420)
        if character.full:
            sprite, target = fit_sprite(character.full, box)
            if sprite:
                surface.blit(sprite, target)
        name = font.render(character.name, True, COLORS['cream'])
        surface.blit(name, name.get_rect(center=(box.centerx, 685)))


class CastPanel:
    def __init__(self, scene):
        self.scene = scene
        self.font = get_font('ui', 22)
        self.small = get_font('ui', 16)
        self.page = 0
        self.notice = ''
        self._build_buttons()

    @property
    def pages(self):
        return max(1, (len(self.known_keys) + 2) // 3)

    @property
    def known_keys(self):
        return tuple(k for k in GALLERY_CAST if k in self.scene.game.story.met)

    @property
    def visible_keys(self):
        return self.known_keys[self.page * 3:self.page * 3 + 3]

    def turn(self, delta):
        self.page = max(0, min(self.pages - 1, self.page + delta))
        self._build_buttons()

    def help(self, key):
        self.notice = self.scene._request_help(key)

    def _build_buttons(self):
        self.buttons = [Button(1040, 40, 190, 40, 'ЗАКРЫТЬ · C', self.small, self.close)]
        for i, key in enumerate(self.visible_keys):
            self.buttons.append(Button(70 + i * 405, 530, 330, 42, 'НАЙТИ НА КАРТЕ', self.font,
                                       lambda k=key: self.scene.find_staff(k)))

        for i, key in enumerate(self.visible_keys):
            if key in WAITERS:
                self.buttons.append(Button(70 + i * 405, 585, 330, 38, 'ПРИКРЫТЬ СМЕНУ', self.small,
                                           lambda k=key: self.help(k)))
        self.buttons.extend([
            Button(580, 40, 80, 36, '←', self.font, lambda: self.turn(-1)),
            Button(780, 40, 80, 36, '→', self.font, lambda: self.turn(1))])

    def close(self):
        self.scene.cast_panel = None

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_c, pygame.K_ESCAPE):
            self.close()
            return
        for button in self.buttons:
            if button.handle_event(event):
                return

    def draw(self, surface):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((8, 12, 22, 242))
        surface.blit(overlay, (0, 0))
        title = self.font.render('ПЕРСОНАЖИ', True, COLORS['gold_light'])
        surface.blit(title, (50, 48))
        page_label = self.small.render(f'{self.page + 1} / {self.pages}', True, COLORS['cream'])
        surface.blit(page_label, page_label.get_rect(center=(720, 58)))
        for i, key in enumerate(self.visible_keys):
            x = 50 + i * 405
            card = pygame.Rect(x, 110, 370, 540)
            pygame.draw.rect(surface, COLORS['panel_bg'], card, border_radius=12)
            pygame.draw.rect(surface, COLORS['gold_dark'], card, 2, border_radius=12)
            character = self.scene.characters[key]
            name = self.font.render(character.name, True, COLORS['gold_light'])
            surface.blit(name, name.get_rect(center=(card.centerx, 145)))
            role = {'morris': 'Шеф-повар', 'olli': 'Старший официант', 'atsuko': 'Бар', 'konrard': 'Охрана', 'faas': 'Бухгалтерия', 'bri': 'Руководство', 'reyn': 'Руководство'}.get(key, 'Сотрудник')
            from progression import relationship_status
            status=relationship_status(self.scene.game.story.trust.get(character.name,0))
            surface.blit(self.small.render(status,True,COLORS['cream']),(x+18,487))
            note='Помнит мои границы.' if f'social_{key}_boundaries' in self.scene.game.story.flags else 'Мы помогали друг другу.' if f'social_{key}_cooperate' in self.scene.game.story.flags else 'Пока только знакомимся.'
            surface.blit(self.small.render(note,True,COLORS['cream']),(x+18,510))
            role_label = self.small.render(role, True, COLORS['cream'])
            surface.blit(role_label, role_label.get_rect(center=(card.centerx, 177)))
            for image, box in [(character.full, pygame.Rect(x + 110, 200, 225, 310)),
                               (character.chibi, pygame.Rect(x + 20, 380, 88, 130))]:
                if image:
                    sprite, target = fit_sprite(image, box)
                    if sprite:
                        surface.blit(sprite, target)
        notice = self.notice or 'Здесь остаются те, с кем я уже познакомилась.'
        text = self.small.render(notice, True, COLORS['gold_light'])
        surface.blit(text, text.get_rect(center=(640, 685)))
        for button in self.buttons:
            button.draw(surface)
