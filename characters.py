import math
import json
from pathlib import Path
from functools import lru_cache
import pygame
from sprite_style import unified_chibi, ground_shadow
from config import ASSETS, SCREEN_HEIGHT
from expressions import PORTRAITS, NATIVE_FACING
from animation import walk_frame


class Character:
    def __init__(self, name, full_path, chibi_path):
        self.name = name
        self.full = self._load(full_path)
        self.chibi = self._load(chibi_path) if chibi_path else None
        self.world_chibi = self.chibi
        self.expressions = {'neutral': self.full}
        self.native_facing = 'right'
        self._world_frames = {}
        self._walk_frames = {}
        self.states = {}

    def _load(self,path):
        return load_character_image(path)

    def _remove_solid_bg(self, image):
        """Remove only near-white background connected to a corner, not clothing.

        Preserve authored transparency and black outlines, hair and uniforms.
        Mask components run in SDL rather than a Python loop over every pixel.
        """
        image = image.convert_alpha()
        corners = [(0, 0), (image.get_width() - 1, 0),
                   (0, image.get_height() - 1),
                   (image.get_width() - 1, image.get_height() - 1)]
        if any(image.get_at(pos).a == 0 for pos in corners):
            return image
        white = pygame.mask.from_threshold(image, (255, 255, 255, 255),
                                           (20, 20, 20, 255))
        background = pygame.Mask(image.get_size())
        for pos in corners:
            if white.get_at(pos) and not background.get_at(pos):
                background.draw(white.connected_component(pos), (0, 0))
        alpha = background.to_surface(surface=pygame.Surface(image.get_size(), pygame.SRCALPHA), setcolor=(255, 255, 255, 0),
                                      unsetcolor=(255, 255, 255, 255))
        image.blit(alpha, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return image

    def portrait_for(self, expression='neutral'):
        return self.expressions.get(expression) or self.full

    def draw_chibi_centered(self, surface, center_x, center_y, scale, facing=None, moving=False, animation_ms=0, ambient=None, state='idle'):
        """Рисует чиби с центром в точке (center_x, center_y)."""
        if self.chibi is None:
            pygame.draw.rect(surface, (100, 100, 200),
                             (center_x - 15, center_y - 20, 30, 40))
            return
        facing = facing or self.native_facing
        cache_key=facing if state=='idle' else (state,facing)
        if cache_key not in self._world_frames:
            # Scale the common canvas, not individual opaque bounds: preserving
            # the neck and foot lines is essential to matching proportions.
            sprite=self.states.get(state,self.world_chibi)
            scaled=sprite.copy() if sprite.get_size()==(104,136) else pygame.transform.scale(sprite,(104,136))
            if facing != self.native_facing:
                scaled = pygame.transform.flip(scaled, True, False)
            self._world_frames[cache_key] = scaled
        sprite = self._world_frames[cache_key]
        if moving:
            phase=int(animation_ms//140)%4
            key=(cache_key,phase)
            if key not in self._walk_frames:self._walk_frames[key]=walk_frame(sprite,phase)
            sprite=self._walk_frames[key]
        ground_shadow(surface,center_x,center_y+39,width=48)
        if not moving:
            # Tiny breathing/weight shift, deterministically staggered per actor.
            now=pygame.time.get_ticks()+sum(map(ord,self.name))*31
            breath=round(math.sin(now/650)*1)
            # Translation only: never squash the anatomy for idle breathing.
            center_y+=breath
        if ambient:
            sprite=sprite.copy();sprite.fill((*ambient,255),special_flags=pygame.BLEND_RGBA_MULT)
        surface.blit(sprite,(round(center_x-sprite.get_width()/2),round(center_y+41-sprite.get_height())))

    def draw_full_left(self, surface, max_height=420):
        """Рисует взрослую модельку слева в диалоге (ноги внизу экрана)."""
        if self.full is None:
            return
        scale = max_height / self.full.get_height()
        w = int(self.full.get_width() * scale)
        h = int(self.full.get_height() * scale)
        scaled = pygame.transform.scale(self.full, (w, h))
        x = 20
        y = SCREEN_HEIGHT - 20 - h
        surface.blit(scaled, (x, y))


# Public legacy asset keys remain aliases; only anonymous visitors enter the queue.
CAST_ASSETS = {
    'heroine': ('Делоне Эрвье', 'heroine_full', 'heroine_chibi'),
    'bri': ('Бри', 'guest_red_full', 'guest_red_chibi'),
    'reyn': ('Рейн', 'guest_blue_full', 'guest_blue_chibi'),
    'faas': ('Фаас', 'guest_hawaii_full', 'guest_hawaii_chibi'),
    'phil': ('Фил', 'phil_full', 'phil_chibi'),
    'ruby': ('Руби', 'ruby_full', 'ruby_chibi'),
    'dori': ('Дори', 'dori_full', 'dori_chibi'),
    'julie': ('Джули', 'julie_full', 'julie_chibi'),
    'polly': ('Полли', 'polly_full', 'polly_chibi'),
    'iva': ('Айва', 'iva_full', 'iva_chibi'),
    'olli': ('Олли', 'olli_full', 'olli_chibi'),
    'morris': ('Моррис', 'morris_full', 'morris_chibi'),
    'liam': ('Лиам', 'liam_full', 'liam_chibi'),
    'atsuko': ('Ацуко', 'atsuko_full', 'atsuko_chibi'),
    'konrard': ('Конрард', 'konrard_full', 'konrard_chibi'),
}
GUEST_POOL = ['visitor_trade', 'visitor_night', 'visitor_island', 'visitor_artist', 'visitor_student']


def create_characters():
    characters = {key: Character(name, ASSETS[full], ASSETS[chibi])
                  for key, (name, full, chibi) in CAST_ASSETS.items()}
    for old, key in [('red_girl', 'bri'), ('blue_girl', 'reyn'), ('hawaii_guy', 'faas')]:
        characters[old] = characters[key]
    for key in GUEST_POOL:
        path = f'assets/images/{key}.png'
        characters[key] = Character('Посетитель', path, f'assets/images/{key}_chibi.png')
    for key, character in characters.items():
        if key not in ('red_girl', 'blue_girl', 'hawaii_guy'):
            character.key = key
            if character.chibi is not None:character.world_chibi=unified_chibi(character.chibi,key)
            for state,filename in state_registry().get(key,{}).items():
                image=character._load(str(Path(__file__).resolve().parent/'assets/images'/filename))
                if image is not None:character.states[state]=image
            character.native_facing = NATIVE_FACING.get(key, 'right')
            for expression, filename in PORTRAITS.get(key, {}).items():
                image = character._load(f'assets/images/{filename}')
                if image is not None:
                    character.expressions[expression] = image
    mother=Character('Мама','assets/images/mother_full.png',None)
    mother.key='mother'
    characters['mother']=mother
    home=Character('Делоне','assets/images/heroine_home_full.png','assets/images/heroine_home_chibi.png')
    home.key='heroine_home';home.native_facing='left'
    characters['heroine_home']=home
    return characters


@lru_cache(maxsize=128)
def load_character_image(path):
    """Read-only source surfaces shared across scenes; transformed frames are local."""
    try:
        image=pygame.image.load(path).convert_alpha()
        return Character._remove_solid_bg(None,image)
    except FileNotFoundError:
        return None


@lru_cache(maxsize=1)
def state_registry():
    path=Path(__file__).resolve().parent/'data/visual_states.json'
    if not path.exists():return {}
    return json.loads(path.read_text(encoding='utf-8'))
