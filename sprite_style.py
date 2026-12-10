"""A common 40x52 pixel grammar for every world character, not portraits."""
import pygame

# Authored source head/neck lines; mature source art needs a larger head here.
# Neck landmarks audited against the full source cast, not arbitrary crops.
HEAD_CUT={'heroine':.51,'bri':.53,'reyn':.51,'faas':.52,
          'phil':.53,'ruby':.51,'dori':.54,'julie':.53,'polly':.54,
          'iva':.55,'olli':.56,'morris':.60,'liam':.54,'atsuko':.50,
          'konrard':.38,'visitor_trade':.44,'visitor_night':.40,
          'visitor_island':.29,'visitor_artist':.43,'visitor_student':.44}
HEAD_RECT=pygame.Rect(6,2,28,24)
BODY_RECT=pygame.Rect(10,24,20,26)
FOOT_LINE=50


def body_parts(source,key):
    bounds=source.get_bounding_rect(min_alpha=10)
    source=source.subsurface(bounds)
    w,h=source.get_size()
    cut=max(1,min(h-1,round(h*HEAD_CUT[key])))
    return source.subsurface((0,0,w,cut)),source.subsurface((0,cut,w,h-cut))


def unified_chibi(source,key):
    bounds=source.get_bounding_rect(min_alpha=10)
    if not bounds.width or not bounds.height:return source
    head,body=body_parts(source,key)
    head=head.subsurface(head.get_bounding_rect(min_alpha=10))
    body=body.subsurface(body.get_bounding_rect(min_alpha=10))
    image=pygame.Surface((40,52),pygame.SRCALPHA)
    # Every actor has the SAME 24-pixel head and 26-pixel body/feet block.
    # Keep the original face aspect; never stretch a beard into the torso.
    ratio=min(HEAD_RECT.w/head.get_width(),HEAD_RECT.h/head.get_height())
    head=pygame.transform.scale(head,(max(1,round(head.get_width()*ratio)),HEAD_RECT.h))
    body=pygame.transform.scale(body,BODY_RECT.size)
    image.blit(body,BODY_RECT)
    image.blit(head,head.get_rect(midbottom=HEAD_RECT.midbottom))
    # Shared stepped palette and opaque pixel edges remove smooth/detail mismatch.
    for x in range(40):
        for y in range(52):
            r,g,b,a=image.get_at((x,y))
            if a<110:image.set_at((x,y),(0,0,0,0));continue
            image.set_at((x,y),(min(255,round(r/24)*24),min(255,round(g/24)*24),min(255,round(b/24)*24),255))
    return image


def ground_shadow(surface,x,y,width=34):
    shadow=pygame.Surface((width,10),pygame.SRCALPHA)
    pygame.draw.ellipse(shadow,(12,13,20,35),(0,0,width,10))
    pygame.draw.ellipse(shadow,(12,13,20,55),(4,2,width-8,6))
    surface.blit(shadow,(round(x-width/2),round(y-5)))
