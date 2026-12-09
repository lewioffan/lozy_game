import pygame
from config import ASSETS, SCREEN_HEIGHT


class Character:
    def __init__(self, name, full_path, chibi_path):
        self.name = name
        self.full = self._load(full_path)
        self.chibi = self._load(chibi_path)

    def _load(self, path):
        try:
            img = pygame.image.load(path).convert_alpha()
            return self._remove_solid_bg(img)
        except FileNotFoundError:
            return None

    def _remove_solid_bg(self, image):
        """Убирает и белый, и чёрный фон — делает прозрачным."""
        image = image.convert_alpha()
        for x in range(image.get_width()):
            for y in range(image.get_height()):
                pixel = image.get_at((x, y))
                r, g, b = pixel[0], pixel[1], pixel[2]
                # Белый фон
                if r > 240 and g > 240 and b > 240:
                    image.set_at((x, y), (0, 0, 0, 0))
                # Чёрный фон
                elif r < 15 and g < 15 and b < 15:
                    image.set_at((x, y), (0, 0, 0, 0))
        return image

    def draw_chibi_centered(self, surface, center_x, center_y, scale):
        """Рисует чиби с центром в точке (center_x, center_y)."""
        if self.chibi is None:
            pygame.draw.rect(surface, (100, 100, 200),
                             (center_x - 15, center_y - 20, 30, 40))
            return
        w = int(self.chibi.get_width() * scale)
        h = int(self.chibi.get_height() * scale)
        scaled = pygame.transform.scale(self.chibi, (w, h))
        surface.blit(scaled, (center_x - w // 2, center_y - h // 2))

    def draw_full_left(self, surface, max_height=420):
        """Рисует взрослую модельку слева в диалоге (ноги внизу экрана)."""
        if self.full is None:
            return
        scale = max_height / self.full.get_height()
        w = int(self.full.get_width() * scale)
        h = int(self.full.get_height() * scale)
        scaled = pygame.transform.scale(self.full, (w, h))
        x = 20
        y = SCREEN_HEIGHT - 20 - h
        surface.blit(scaled, (x, y))


def create_characters():
    return {
        'heroine': Character('Официантка',
                             ASSETS['heroine_full'],
                             ASSETS['heroine_chibi']),
        'red_girl': Character('Рыжая гостья',
                              ASSETS['guest_red_full'],
                              ASSETS['guest_red_chibi']),
        'blue_girl': Character('Синеволосая гостья',
                               ASSETS['guest_blue_full'],
                               ASSETS['guest_blue_chibi']),
        'hawaii_guy': Character('Парень в гавайке',
                                ASSETS['guest_hawaii_full'],
                                ASSETS['guest_hawaii_chibi']),
    }


GUEST_POOL = ['red_girl', 'blue_girl', 'hawaii_guy']