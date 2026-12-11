"""Story scenes and a notebook limited to what Delone has actually learned."""
import pygame
from fonts import get_font, get_dialogue_font
from config import COLORS
from ui import Button
from expressions import expression_for
from dialogue_turns import turns_for
from social_choices import with_consequences, consequence_text
from novel_ui import wrap, text_pages, draw_novel, ChoiceButton, CHOICE_RECTS, DIALOGUE_RECT


def journal_entries(state):
    # No outline, future chapters, hidden factions, route labels or source notes.
    from progression import profile_entries
    return ['Записи Делоне']+profile_entries(state)+['']+(list(state.clues) or ['Пока нечего записывать.'])


class StoryPanel:
    def __init__(self, scene, event=None):
        event=with_consequences(event,scene.game.story) if event else None
        self.scene, self.event = scene, event
        self.effect_label = ''
        self._font = get_font('ui', 20)
        self.turn_index = 0
        self.turns = turns_for(event) if event else []
        self.title_font = get_font('ui', 27, True)
        self.buttons, self.page, self.text_page = [], 0, 0
        self.reply = None
        self.reply_index = None
        self.pages = []
        if event:
            keys = event.get('portraits', [event.get('portrait', '')])
            scene.game.story.met.update(k for k in keys if k and not k.startswith('visitor_'))
            self._build_choices()
        else:
            lines = []
            from objectives import current_objective
            goal=current_objective(scene)
            entries=['Сейчас: '+goal.title,goal.reason,'Разговоры с коллегами и осмотр предметов — по желанию.','']+journal_entries(scene.game.story)
            for entry in entries:
                lines.extend(wrap(entry, self.font, 1000))
                lines.append('')
            self.pages = [lines[i:i+12] for i in range(0,len(lines),12)] or [[]]
            self.buttons = [Button(70, 610, 180, 44, '← Назад', self.font, lambda: self.turn(-1)),
                            Button(270, 610, 180, 44, 'Далее →', self.font, lambda: self.turn(1)),
                            Button(990, 610, 200, 44, 'Закрыть · J', self.font, self.close)]

    @property
    def font(self):
        return get_dialogue_font(self.current_turn.portrait) if self.event else self._font

    @property
    def current_turn(self):
        return self.turns[self.turn_index]

    @property
    def current_text(self):
        return self.current_turn.text

    @property
    def last_text_page(self):
        return (self.turn_index == len(self.turns)-1 and
                self.text_page >= len(text_pages(self.current_text,self.font))-1)

    def _build_choices(self):
        if not self.last_text_page:
            self.buttons = []
        elif self.reply is not None:
            self.buttons = [ChoiceButton(CHOICE_RECTS[0], 'Далее · Enter', self.close)]
        else:
            self.buttons = [ChoiceButton(CHOICE_RECTS[i], f"{i+1}. {option['text']}" + (' ['+__import__('progression').requirement_label(option)+']' if option.get('requires') else ''),
                                        lambda o=option: self.select(o))
                            for i, option in enumerate(self.event['choices'])]

    def turn(self, delta):
        self.page = max(0, min(len(self.pages)-1, self.page+delta))

    def close(self):
        self.scene.story_panel = None
        if self.event and hasattr(self.scene, '_after_story'):
            self.scene._after_story(self.event)

    def select(self, option):
        if self.reply is not None or not self.last_text_page:
            return
        # Callers may hold the unprepared manuscript option: always resolve to
        # the canonical prepared choice so checks and growth cannot be bypassed.
        option=next((o for o in self.event['choices'] if o['text']==option.get('text') and o['reply']==option.get('reply')),None)
        if option is None:return
        from progression import requirements_met,requirement_label
        if not requirements_met(self.scene.game.story,option):
            self.effect_label='Нужно: '+requirement_label(option)
            return
        if self.scene.game.story.apply(self.event['id'], option):
            self.effect_label=consequence_text(option)
            visitor = self.event.get('visitor')
            if visitor:
                visitor.patience = min(100, visitor.patience + option['patience'])
                visitor.chatted = True
        self.reply_index = self.event['choices'].index(option)
        self.reply, self.text_page = option['reply'], 0
        self.turn_index = 0
        self.turns = turns_for(self.event,self.reply_index)
        self._build_choices()

    def advance(self):
        if not self.last_text_page:
            if self.text_page < len(text_pages(self.current_text,self.font))-1:
                self.text_page += 1
            else:
                self.turn_index += 1
                self.text_page = 0
            self._build_choices()
        elif self.reply is not None:
            self.close()

    def handle_event(self, event):
        if not self.event:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_j, pygame.K_ESCAPE):
                self.close()
                return
        else:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e):
                    self.advance()
                    return
                if self.last_text_page and self.reply is None and event.key in (pygame.K_1, pygame.K_2):
                    index = event.key-pygame.K_1
                    if index < len(self.event['choices']):
                        self.select(self.event['choices'][index])
                    return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and DIALOGUE_RECT.collidepoint(event.pos):
                self.advance()
                return
        for button in list(self.buttons):
            if button.handle_event(event):
                break

    def draw(self, surface):
        if self.event:
            turn=self.current_turn
            cast=self.scene.characters
            if self.event['id'] in ('home_bills','family_visit'):
                from room_art import room_background
                surface.blit(room_background('home'),(0,0))
                cast=dict(cast);cast['heroine']=cast['heroine_home']
            draw_novel(surface,cast,turn.portrait,turn.speaker,
                       turn.text,self.text_page,self.buttons,
                       expression=expression_for(self.event,self.reply_index) if turn.portrait==self.event.get('portrait') else 'neutral',
                       remote=turn.remote,thought=turn.thought)
            if self.effect_label:
                label=get_font('ui',14).render(self.effect_label,True,COLORS['gold_light'])
                surface.blit(label,(42,420))
            return
        veil = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        veil.fill((8,12,22,235))
        surface.blit(veil,(0,0))
        rect = pygame.Rect(35,85,1210,590)
        pygame.draw.rect(surface, COLORS['panel_bg'], rect, border_radius=14)
        pygame.draw.rect(surface, COLORS['gold_dark'], rect, 2, border_radius=14)
        surface.blit(self.title_font.render(f'Блокнот · {self.page+1}/{len(self.pages)}',True,COLORS['gold_light']), (70,110))
        for i,line in enumerate(self.pages[self.page]):
            surface.blit(self.font.render(line,True,COLORS['cream']),(70,163+i*31))
        for button in self.buttons:
            button.draw(surface)
