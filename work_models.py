"""Kitchen-only full-height world models with separate baked movement frames."""
from functools import lru_cache
from pathlib import Path
import pygame
from sprite_style import ground_shadow
ROOT=Path(__file__).resolve().parent

@lru_cache(maxsize=48)
def model_frame(key,phase=0):
 path=ROOT/'assets/images'/f'{key}_work_{phase}.png'
 if not path.exists():return None
 return pygame.image.load(str(path)).convert_alpha()


def draw_work_model(surface,character,x,y,facing=None,moving=False,animation_ms=0,ambient=None):
 phase=int(animation_ms//140)%4 if moving else 0
 sprite=model_frame(character.key,phase if character.key=='heroine' else 0)
 if sprite is None:
  # Other staff may join a kitchen story scene; retain their actual full model.
  image=character.full;bounds=image.get_bounding_rect();image=image.subsurface(bounds)
  ratio=min(144/image.get_width(),264/image.get_height())
  image=pygame.transform.scale(image,(round(image.get_width()*ratio),round(image.get_height()*ratio)))
  sprite=pygame.Surface((160,280),pygame.SRCALPHA);sprite.blit(image,image.get_rect(midbottom=(80,276)))
 if facing and facing!=character.native_facing:sprite=pygame.transform.flip(sprite,True,False)
 if ambient:
  sprite=sprite.copy();sprite.fill((*ambient,255),special_flags=pygame.BLEND_RGBA_MULT)
 ground_shadow(surface,x,y+39,width=62)
 surface.blit(sprite,(round(x-80),round(y+41-280)))
