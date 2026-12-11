"""A lived-in morning and a phone conversation, authored one voice per turn."""
from pathlib import Path
import pygame
from config import ASSETS
from fonts import get_dialogue_font
from characters import create_characters
from dialogue_turns import Turn
from novel_ui import draw_novel, text_pages, ChoiceButton, CHOICE_RECTS, DIALOGUE_RECT
from transitions import Fade


def beat(speaker,portrait,text,remote=False,location='home',choices=(),thought=None):
    thought=(portrait=='heroine') if thought is None else thought
    return dict(turn=Turn(speaker,portrait,text,remote,thought),location=location,choices=choices)


class Prologue:
    from chapter_one import OPENING as _opening
    pages=[dict(turn=Turn(**page['turn']),location=page['location'],
                choices=tuple((label,[Turn(**turn) for turn in turns]) for label,turns in page['choices']))
           for page in _opening]


    def __init__(self,game):
        self.game=game;self.page=0;self.text_page=0
        self.reply=None;self.responses=[];self.response_index=0
        self.characters=create_characters();self.fade=Fade(duration=200,hold=600)
        self.bg=pygame.transform.scale(pygame.image.load(str(Path(__file__).resolve().parents[1]/'assets/images/scene_street.png')).convert(),(1280,720))
        self.home=pygame.transform.scale(pygame.image.load(str(Path(__file__).resolve().parents[1]/'assets/images/scene_home.png')).convert(),(1280,720))
        self.buttons=[];self._buttons()

    @property
    def current_turn(self):
        return self.responses[self.response_index] if self.responses else self.pages[self.page]['turn']

    @property
    def text(self):return self.current_turn.text

    @property
    def last_text_page(self):
        return self.text_page>=len(text_pages(self.text,get_dialogue_font(self.current_turn.portrait)))-1

    def _buttons(self):
        choices=self.pages[self.page]['choices']
        self.buttons=([ChoiceButton(CHOICE_RECTS[i],f'{i+1}. {text}',lambda r=reply:self.select(r))
                       for i,(text,reply) in enumerate(choices)]
                      if choices and not self.responses and self.last_text_page else [])

    def select(self,responses):
        self.responses=list(responses);self.reply=True;self.response_index=0;self.text_page=0
        self._buttons()

    def _next(self):
        self.page+=1;self.text_page=0;self.responses=[];self.reply=None;self.response_index=0
        self._buttons()

    def advance(self):
        if self.fade.active:return
        if not self.last_text_page:self.text_page+=1
        elif self.responses and self.response_index<len(self.responses)-1:
            self.response_index+=1;self.text_page=0
        elif self.pages[self.page]['choices'] and not self.responses:return
        elif self.page+1==len(self.pages):
            callback=lambda:self.game.change_scene('game')
            if hasattr(self.game,'transition_to'):self.game.transition_to(callback)
            else:callback()
            return
        elif self.pages[self.page+1]['location']!=self.pages[self.page]['location']:
            self.fade.start(self._next);return
        else:self._next();return
        self._buttons()

    def handle_event(self,event):
        if self.fade.active:return
        if event.type==pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN,pygame.K_SPACE,pygame.K_e):self.advance();return
            if event.key in (pygame.K_1,pygame.K_2) and self.buttons:
                self.buttons[event.key-pygame.K_1].callback();return
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and DIALOGUE_RECT.collidepoint(event.pos):
            self.advance();return
        for button in list(self.buttons):button.handle_event(event)

    def update(self,dt):self.fade.update(dt)

    def draw(self,surface):
        home=self.pages[self.page]['location']=='home'
        if self.pages[self.page]['location']=='before':
            surface.fill((13,24,29))
            for y in range(450):pygame.draw.line(surface,(13+y//40,24+y//60,29+y//75),(0,y),(1280,y))
        else:surface.blit(self.home if home else self.bg,(0,0))
        turn=self.current_turn
        expression='neutral'
        cast=dict(self.characters)
        if home:cast['heroine']=self.characters['heroine_home']
        draw_novel(surface,cast,turn.portrait,turn.speaker,turn.text,self.text_page,self.buttons,
                   'Утро · дома' if home else 'Вечер · у «Лоз»',expression,remote=turn.remote,thought=turn.thought)
        self.fade.draw(surface)
