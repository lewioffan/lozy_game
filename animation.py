"""Four-phase pixel walk: opposite feet and a restrained torso bob."""
import pygame


def walk_frame(sprite,phase):
    phase%=4
    if phase in (0,2):return sprite
    w,h=sprite.get_size();split=int(h*.76);middle=w//2
    result=pygame.Surface((w+4,h+6),pygame.SRCALPHA)
    bob=-1 if phase==1 else 0
    result.blit(sprite,(2,bob),pygame.Rect(0,0,w,split))
    step=2 if phase==1 else -2
    result.blit(sprite,(1,split+step),pygame.Rect(0,split,middle,h-split))
    result.blit(sprite,(2+middle,split-step),pygame.Rect(middle,split,w-middle,h-split))
    return result
