"""A common 40x52 pixel grammar for every world character, not portraits."""
import pygame

# Authored source head/neck lines; mature source art needs a larger head here.
HEAD_CUT={'olli':.44,'iva':.44,'morris':.44,'liam':.53,
          'atsuko':.44,'konrard':.30,'heroine':.52,'visitor_artist':.45,'visitor_night':.43,
          'visitor_island':.43,'visitor_trade':.46,'visitor_student':.43}


def unified_chibi(source,key):
    bounds=source.get_bounding_rect(min_alpha=10)
    if not bounds.width or not bounds.height:return source
    source=source.subsurface(bounds)
    w,h=source.get_size();cut=max(1,min(h-1,round(h*HEAD_CUT.get(key,.52))))
    head=source.subsurface((0,0,w,cut))
    head=head.subsurface(head.get_bounding_rect(min_alpha=10))
    body=source.subsurface((0,cut,w,h-cut))
    body=body.subsurface(body.get_bounding_rect(min_alpha=10))
    image=pygame.Surface((40,52),pygame.SRCALPHA)
    # Same head size, neck, short body and feet line across the entire cast.
    head=pygame.transform.scale(head,(min(30,max(21,round(head.get_width()*22/head.get_height()))),22))
    body=pygame.transform.scale(body,(min(27,max(18,round(body.get_width()*28/body.get_height()))),28))
    image.blit(body,body.get_rect(midbottom=(20,50)))
    image.blit(head,head.get_rect(midbottom=(20,24)))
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
