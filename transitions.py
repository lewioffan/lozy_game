"""Time-based fade; callbacks change location only at full black."""
import pygame


class Fade:
    def __init__(self,duration=220):
        self.duration=duration
        self.elapsed=0
        self.phase=None
        self.callback=None

    @property
    def active(self):
        return self.phase is not None

    @property
    def alpha(self):
        if not self.active:return 0
        fraction=min(1,self.elapsed/self.duration)
        return round(255*(fraction if self.phase=='out' else 1-fraction))

    def start(self,callback):
        if self.active:return False
        self.phase='out';self.elapsed=0;self.callback=callback
        return True

    def update(self,dt):
        if not self.active:return
        self.elapsed+=max(0,dt)
        if self.elapsed>=self.duration:
            if self.phase=='out':
                callback=self.callback;self.callback=None
                self.phase='in';self.elapsed=0
                callback()
            else:
                self.phase=None;self.elapsed=0

    def draw(self,surface):
        if self.active:
            veil=pygame.Surface(surface.get_size())
            veil.fill((0,0,0));veil.set_alpha(self.alpha)
            surface.blit(veil,(0,0))
