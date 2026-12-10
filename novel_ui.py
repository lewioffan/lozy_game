"""Shared waist-up visual-novel composition with paginated text and side choices."""
import pygame
from config import COLORS
from fonts import get_font, get_dialogue_font
from ui import Button
from reading import READER

DIALOGUE_RECT = pygame.Rect(24, 486, 1232, 218)
CHOICE_RECTS = [pygame.Rect(816, 324 + i * 76, 438, 68) for i in range(2)]


def wrap(text, font, width):
    result = []
    for paragraph in text.split('\n'):
        line = ''
        for word in paragraph.split():
            candidate = (line + ' ' + word).strip()
            if line and font.size(candidate)[0] > width:
                result.append(line)
                line = word
            else:
                line = candidate
        result.append(line)
    return result or ['']


def text_pages(text, font):
    lines = wrap(text, font, 1176)
    return [lines[i:i + 4] for i in range(0, len(lines), 4)]


class ChoiceButton(Button):
    def __init__(self, rect, text, callback):
        super().__init__(*rect, text, get_dialogue_font('heroine',19), callback)

    def draw(self, surface):
        pygame.draw.rect(surface, (53, 76, 72) if self.hovered else (24, 42, 42), self.rect, border_radius=10)
        pygame.draw.rect(surface, COLORS['gold'], self.rect, 2, border_radius=10)
        font = self.font
        for size in range(19, 13, -1):
            font=get_dialogue_font('heroine',size)
            lines = wrap(self.text, font, self.rect.width - 30)
            if len(lines) * (size + 5) <= self.rect.height - 16:
                break
        y = self.rect.centery - len(lines) * (font.get_height() + 3) // 2
        for line in lines:
            label = font.render(line, True, COLORS['cream'])
            surface.blit(label, label.get_rect(centerx=self.rect.centerx, y=y))
            y += font.get_height() + 3


def draw_portrait(surface, character, expression='neutral', remote=False):
    if character is None or character.full is None:
        if remote:
            pygame.draw.circle(surface,(11,10,17),(290,230),65)
            pygame.draw.ellipse(surface,(11,10,17),(145,290,290,315))
        return
    image = character.portrait_for(expression)
    if remote:
        mask=pygame.mask.from_surface(image,10)
        image=mask.to_surface(surface=pygame.Surface(image.get_size(),pygame.SRCALPHA),
                              setcolor=(11,10,17,255),unsetcolor=(0,0,0,0))
    bounds = image.get_bounding_rect(min_alpha=10)
    if not bounds.width or not bounds.height:
        return
    # Crop feet/legs, enlarge the upper body instead of squeezing a full figure.
    crop = pygame.Rect(bounds.x, bounds.y, bounds.width, max(1, int(bounds.height * .53)))
    image = image.subsurface(crop)
    factor = min(490 / crop.width, 540 / crop.height)
    sprite = pygame.transform.scale(image, (int(crop.width*factor), int(crop.height*factor)))
    import math
    breath=0 if remote else round(math.sin(pygame.time.get_ticks()/800)*2)
    surface.blit(sprite,sprite.get_rect(midbottom=(290,605+breath)))


def draw_novel(surface, characters, portrait, speaker, text, page=0, buttons=(), location='', expression='neutral', remote=False, thought=False):
    font = get_dialogue_font(portrait)
    pages = text_pages(text, font)
    page = min(page, len(pages)-1)
    veil = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    veil.fill((9, 10, 20, 125))
    surface.blit(veil, (0,0))
    if not thought:draw_portrait(surface,characters.get(portrait),expression,remote)
    # Box drawn after the portrait intentionally covers its lower edge.
    panel = pygame.Surface(DIALOGUE_RECT.size, pygame.SRCALPHA)
    pygame.draw.rect(panel,(18,32,34,245),panel.get_rect(),border_radius=14)
    surface.blit(panel, DIALOGUE_RECT)
    pygame.draw.rect(surface, (181,155,100), DIALOGUE_RECT, 1, border_radius=14)
    surface.blit(get_dialogue_font('heroine',23).render(speaker, True, COLORS['gold_light']), (52, 499))
    READER.show(speaker,pages[page],(speaker,text,page,portrait,thought))
    for i, line in enumerate(READER.shown_lines()):
        surface.blit(font.render(line, True, COLORS['cream']), (52, 539 + i * 27))
    if READER.complete:
        for button in buttons:button.draw(surface)
    return len(pages)
