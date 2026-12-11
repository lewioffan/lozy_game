"""Quiet jade/brass UI: one intention, one marker, no quest wall."""
import math
import pygame
from fonts import get_font
from novel_ui import wrap
from config import COLORS
from objectives import current_objective,direction_point


def draw_focus(surface,scene):
    goal=current_objective(scene)
    rect=pygame.Rect(20,72,985,50)
    from ornate_ui import draw_panel
    draw_panel(surface,rect)
    title_font=get_font('ui',20,True)
    surface.blit(title_font.render(goal.title,True,(248,228,184)),(38,86))
    point=direction_point(scene,goal)
    if point and not scene.story_panel and not scene.dialogue.visible:
        x,y=point;y=max(205,y-67)
        bob=round(math.sin(pygame.time.get_ticks()/350)*3)
        pygame.draw.polygon(surface,(40,34,31),[(x,y-12+bob),(x+9,y+bob),(x,y+12+bob),(x-9,y+bob)])
        pygame.draw.polygon(surface,(236,200,126),[(x,y-8+bob),(x+5,y+bob),(x,y+8+bob),(x-5,y+bob)],2)
    # Optional inspection hints remain only in reach. The one gold diamond is
    # reserved for the CURRENT goal, not every possible conversation.


def draw_footer(surface,scene):
    rect=pygame.Rect(0,679,1280,41)
    pygame.draw.rect(surface,(15,23,28),rect)
    pygame.draw.line(surface,(78,87,77),(0,679),(1280,679))
    text='WASD — идти   Shift — быстрее   E — взаимодействовать   J — блокнот'
    surface.blit(get_font('ui',14).render(text,True,(185,193,182)),(20,690))
    label=f"Обслужено {scene.day.served}/{scene.chapter['target']}"
    surface.blit(get_font('ui',14).render(label,True,(219,196,148)),(1090,690))


def draw_feedback(surface,scene):
    """Brief service feedback; never turn the permanent tracker into a log."""
    now=pygame.time.get_ticks()
    if getattr(scene,'_feedback_last',None)!=scene.hint_text:
        scene._feedback_last=scene.hint_text;scene._feedback_since=now
    text=scene.hint_text
    if now-scene._feedback_since>4200 or 'WASD' in text:return
    font=get_font('ui',16)
    lines=wrap(text,font,1050)[:2]
    width=min(1090,max(font.size(line)[0] for line in lines)+26)
    panel=pygame.Surface((width,12+len(lines)*22),pygame.SRCALPHA)
    panel.fill((18,25,30,226))
    surface.blit(panel,(20,630))
    for i,line in enumerate(lines):surface.blit(font.render(line,True,(230,215,182)),(33,636+i*22))
