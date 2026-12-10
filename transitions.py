"""Time-based fade; callbacks change location only at full black."""
import pygame


class Fade:
    def __init__(self,duration=220,hold=0):
        self.duration=duration
        self.hold=hold
        self.thought=''
        self.elapsed=0
        self.phase=None
        self.callback=None

    @property
    def active(self):
        return self.phase is not None

    @property
    def alpha(self):
        if not self.active:return 0
        if self.phase=='hold':return 255
        fraction=min(1,self.elapsed/self.duration)
        return round(255*(fraction if self.phase=='out' else 1-fraction))

    def start(self,callback,thought=''):
        if self.active:return False
        self.phase='out';self.elapsed=0;self.callback=callback;self.thought=thought
        return True

    def update(self,dt):
        if not self.active:return
        self.elapsed+=max(0,dt)
        if self.elapsed>=(self.hold if self.phase=='hold' else self.duration):
            if self.phase=='out':
                callback=self.callback;self.callback=None
                self.phase='hold' if self.hold else 'in';self.elapsed=0
                callback()
            elif self.phase=='hold':self.phase='in';self.elapsed=0
            else:
                self.phase=None;self.elapsed=0

    def draw(self,surface):
        if self.active:
            veil=pygame.Surface(surface.get_size())
            veil.fill((0,0,0));veil.set_alpha(self.alpha)
            surface.blit(veil,(0,0))

            if self.phase=='hold' and self.thought:
                from fonts import get_dialogue_font
                from novel_ui import wrap
                font=get_dialogue_font('heroine',23)
                lines=wrap(self.thought[:int(self.elapsed*.06)],font,850)
                for i,line in enumerate(lines):
                    label=font.render(line,True,(219,218,201))
                    surface.blit(label,label.get_rect(center=(surface.get_width()//2,330+i*32)))
