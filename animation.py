"""Four-phase pixel walk: opposite feet and a restrained torso bob."""
import pygame


def walk_frame(sprite,phase):
    phase%=4
    if phase in (0,2):return sprite
    w,h=sprite.get_size();split=int(h*.76);middle=w//2
    result=pygame.Surface((w,h),pygame.SRCALPHA)
    bob=-1 if phase==1 else 0
    result.blit(sprite,(0,bob),pygame.Rect(0,0,w,split))
    step=5 if phase==1 else -5
    result.blit(sprite,(-2,split-max(0,step)),pygame.Rect(0,split,middle,h-split))
    result.blit(sprite,(middle+2,split-min(5,max(0,-step))),pygame.Rect(middle,split,w-middle,h-split))
    return result
