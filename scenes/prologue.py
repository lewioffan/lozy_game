"""A quiet, linear opening before the contract's first decision."""
import pygame
from config import COLORS, ASSETS
from fonts import get_font
from story_ui import wrap


class Prologue:
    pages = [
        ('Утро · квартира Делоне', 'На столе остывает чай. Рядом — счета за лекарства и листок с адресом «Нефритовых лоз». Делоне ещё раз пересчитывает деньги. До конца месяца их не хватит.'),
        ('Марта', '«Ты сегодня на собеседование?» — спрашивает Марта из прихожей. Делоне кивает и поправляет сестре воротник. «Да. Напиши, когда вернёшься из школы». Дверь закрывается; квартира становится непривычно тихой.'),
        ('У входа в «Лозы» · Олли', '«Делоне? Всё-таки пришла». Знакомый голос помогает выдохнуть. Олли придерживает дверь. «Не волнуйся. Сначала поговоришь с Фаасом, а потом я покажу, что где находится».'),
        ('Делоне', 'За дверью звенят бокалы и пахнет свежим хлебом. Пока это просто новая работа. Делоне расправляет плечи и идёт вслед за Олли.\nВпереди — собеседование, первый выбор и первая смена.'),
    ]

    def __init__(self, game):
        self.game, self.page = game, 0
        self.font = get_font('ui', 25)
        self.title = get_font('ui', 32, bold=True)
        self.bg = pygame.transform.scale(pygame.image.load(ASSETS['bg_menu']).convert(), (1280, 720))

    def handle_event(self, event):
        if ((event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e))
                or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1)):
            self.page += 1
            if self.page == len(self.pages):
                self.game.change_scene('game')

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.blit(self.bg, (0, 0))
        shade = pygame.Surface((1280, 720), pygame.SRCALPHA)
        shade.fill((12, 14, 24, 205))
        surface.blit(shade, (0, 0))
        title, text = self.pages[self.page]
        surface.blit(self.title.render(title, True, COLORS['gold_light']), (100, 225))
        for i, line in enumerate(wrap(text, self.font, 1050)):
            surface.blit(self.font.render(line, True, COLORS['cream']), (100, 300 + i * 38))
        surface.blit(self.font.render(f'{self.page + 1} / {len(self.pages)}     Клик / Enter — далее', True,
                                      COLORS['gold_light']), (100, 615))
