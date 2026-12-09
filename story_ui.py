"""Modal story choices and paginated notebook. Simulation pauses underneath."""
import pygame
from fonts import get_font
from config import COLORS
from ui import Button
from cast_ui import draw_story_cast
from campaign import CHAPTERS


def wrap(text, font, width):
    lines, line = [], ''
    for word in text.split():
        candidate = f'{line} {word}'.strip()
        if line and font.size(candidate)[0] > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    return lines + ([line] if line else [])


class StoryPanel:
    def __init__(self, scene, event=None):
        self.scene, self.event = scene, event
        self.font = get_font('dejavusans', 20)
        self.title_font = get_font('dejavusans', 27, bold=True)
        self.buttons, self.page = [], 0
        self.reply = None
        self.pages = []
        if event:
            for i, option in enumerate(event['choices']):
                self.buttons.append(Button(325, 470 + i * 62, 870, 52,
                                           f"{i + 1}. {option['text']}", self.font,
                                           lambda o=option: self.select(o)))
        else:
            state = scene.game.story
            entries = [CHAPTERS[scene.day.number]['title'],
                       'САЙНТАУН · Записи Делоне',
                       'Сюжет: устройство в ресторан → банкет → пропажа Марты → поиски.',
                       'Глава 7 — поисковая: без обслуживания столов.',
                       'Заверши события и цель по гостям, затем нажми «СДАТЬ СМЕНУ».',
                       'Тигры — Олдрик; Вороны — Йохан;',
                       'Летучие Мыши — Артур; Гиены — Болдер.',
                       'Это заметки, а не доказательства.',
                       'Доверие команды: +1,5 с ожидания за очко (до +15 с).',
                       'Подозрение: −1 с ожидания за очко.',
                       'Повторный клик по ожидающему гостю — разговор.']
            entries += ['ДОВЕРИЕ: ' + (', '.join(f'{n}: {v}/10' for n, v in state.trust.items()) or 'знакомства только начинаются'),
                        f'ПОДОЗРЕНИЕ: {state.suspicion}/10',
                        f'Всего заработано за завершённые главы: {state.total_earned} монет.', state.direction,
                        'ЗАЦЕПКИ:'] + (state.clues or ['Пока нет.'])
            entries += ['ПОСЛЕДСТВИЯ ВЫБОРОВ:'] + state.history
            lines = []
            for text in entries:
                lines.extend(wrap(text, self.font, 850))
                lines.append('')
            self.pages = [lines[i:i + 11] for i in range(0, len(lines), 11)]
            self.buttons = [Button(325, 560, 200, 44, '← Назад', self.font, lambda: self.turn(-1)),
                            Button(550, 560, 200, 44, 'Далее →', self.font, lambda: self.turn(1)),
                            Button(975, 560, 220, 44, 'Закрыть · J', self.font, self.close)]

    def turn(self, delta):
        self.page = max(0, min(len(self.pages) - 1, self.page + delta))

    def close(self):
        self.scene.story_panel = None
        if self.event and hasattr(self.scene, '_after_story'):
            self.scene._after_story(self.event)

    def select(self, option):
        if self.reply is not None:
            return
        if self.scene.game.story.apply(self.event['id'], option):
            visitor = self.event.get('visitor')
            if visitor:
                visitor.patience = min(100, visitor.patience + option['patience'])
                visitor.chatted = True
        self.reply = option['reply']
        self.buttons = [Button(325, 560, 870, 48, 'Вернуться в зал · Enter', self.font, self.close)]

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.event:
                if self.reply is not None and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.close()
                elif self.reply is None and event.key in (pygame.K_1, pygame.K_2):
                    self.select(self.event['choices'][event.key - pygame.K_1])
            elif event.key in (pygame.K_j, pygame.K_ESCAPE):
                self.close()
        for button in list(self.buttons):
            if button.handle_event(event):
                break

    def draw(self, surface):
        veil = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        veil.fill((8, 12, 22, 225))
        surface.blit(veil, (0, 0))
        rect = pygame.Rect(300, 95, 920, 540)
        pygame.draw.rect(surface, COLORS['panel_bg'], rect, border_radius=14)
        pygame.draw.rect(surface, COLORS['gold'], rect, 2, border_radius=14)
        if self.event:
            keys = self.event.get('portraits', [self.event.get('portrait', '')])
            draw_story_cast(surface, self.scene.characters, keys, self.font)
            title = self.event['arc'] + ' · ' + self.event['speaker']
            lines = wrap(self.reply or self.event['text'], self.font, 850)
        else:
            title = f'Журнал · {self.page + 1}/{len(self.pages)}'
            lines = self.pages[self.page]
        title_font = self.title_font
        for size in range(27, 16, -1):
            title_font = get_font('ui', size, bold=True)
            if title_font.size(title)[0] <= 850:
                break
        surface.blit(title_font.render(title, True, COLORS['gold_light']), (325, 120))
        for i, line in enumerate(lines):
            surface.blit(self.font.render(line, True, COLORS['cream']), (325, 180 + i * 30))
        if self.event and self.event.get('source'):
            source_font = get_font('ui', 14)
            source_text = 'Адаптация · ' + self.event['source']
            surface.blit(source_font.render(source_text, True, COLORS['gold']), (325, 430))
        for button in self.buttons:
            button.draw(surface)
