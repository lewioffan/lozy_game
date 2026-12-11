"""Offline canonicalization and honest alpha/state QA; no gameplay changes."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import json
import hashlib
import sys
from pathlib import Path
from collections import Counter
import pygame
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from characters import CAST_ASSETS,GUEST_POOL
from expressions import PORTRAITS
from sprite_style import unified_chibi


def clean(image):
    image=image.convert_alpha()
    key=pygame.mask.from_threshold(image,(255,0,255,255),(70,70,70,255))
    mask=key.to_surface(surface=pygame.Surface(image.get_size(),pygame.SRCALPHA),
        setcolor=(255,255,255,0),unsetcolor=(255,255,255,255))
    image.blit(mask,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    # Remove ONLY white matte connected to a still-opaque corner.
    white=pygame.mask.from_threshold(image,(255,255,255,255),(20,20,20,255))
    for point in ((0,0),(image.get_width()-1,0),(0,image.get_height()-1),(image.get_width()-1,image.get_height()-1)):
        if image.get_at(point).a and white.get_at(point):
            component=white.connected_component(point)
            alpha=component.to_surface(surface=pygame.Surface(image.get_size(),pygame.SRCALPHA),setcolor=(255,255,255,0),unsetcolor=(255,255,255,255))
            image.blit(alpha,(0,0),special_flags=pygame.BLEND_RGBA_MULT)
    return image


def edge_finish(image):
    mask=pygame.mask.from_surface(image,1)
    for component in mask.connected_components():
        for x,y in component.outline():
            r,g,b,a=image.get_at((x,y))
            if a<96:image.set_at((x,y),(0,0,0,0))
            elif min(r,g,b)>190 and max(r,g,b)-min(r,g,b)<30:
                image.set_at((x,y),(70,62,69,a))
            elif min(r,b)>85 and max(1,g)*1.65<min(r,b) and abs(r-b)<85:
                # Only exposed spill; pink hair and enclosed violet fabric stay.
                image.set_at((x,y),(47,42,51,a))
    return image


def canonical_full(image):
    image=clean(image);bounds=image.get_bounding_rect(min_alpha=10)
    if not bounds.width:raise ValueError('Empty portrait')
    image=image.subsurface(bounds)
    scale=min(344/image.get_width(),720/image.get_height())
    size=(max(1,round(image.get_width()*scale)),max(1,round(image.get_height()*scale)))
    image=pygame.transform.scale(image,size)
    out=pygame.Surface((384,768),pygame.SRCALPHA)
    out.blit(image,image.get_rect(midbottom=(192,744)))
    return edge_finish(out)


def quantize(image):
    for x in range(image.get_width()):
        for y in range(image.get_height()):
            r,g,b,a=image.get_at((x,y))
            if not a:continue
            image.set_at((x,y),(min(255,round(r/8)*8),min(255,round(g/8)*8),min(255,round(b/8)*8),255))
    return image


def report(image):
    mask=pygame.mask.from_surface(image,1);bounds=image.get_bounding_rect(min_alpha=10)
    magenta=sum(1 for x in range(image.get_width()) for y in range(image.get_height())
                if (lambda c: c.a > 0 and c.r > 230 and c.g < 35 and c.b > 230)(image.get_at((x,y))))
    exposed_white=0;exposed_purple=0
    # outline() visits only the outside contour, missing closed leg/handle gaps.
    # Inspect every alpha boundary, including inner holes and diagonal edges.
    w,h=image.get_size()
    for y in range(h):
        for x in range(w):
            r,g,b,a=image.get_at((x,y))
            if not a:continue
            if not any(not (0<=x+dx<w and 0<=y+dy<h) or not image.get_at((x+dx,y+dy)).a
                       for dx,dy in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1))):continue
            exposed_white+=bool(min(r,g,b)>190 and max(r,g,b)-min(r,g,b)<30)
            exposed_purple+=bool(min(r,b)>85 and max(1,g)*1.65<min(r,b) and abs(r-b)<85)
    return dict(size=list(image.get_size()),bounds=list(bounds),foot=bounds.bottom,
                opaque_pixels=mask.count(),transparent_pixels=image.get_width()*image.get_height()-mask.count(),
                corner_alpha=[image.get_at(p).a for p in ((0,0),(image.get_width()-1,0),(0,image.get_height()-1),(image.get_width()-1,image.get_height()-1))],
                pure_magenta_pixels=magenta,exposed_white=exposed_white,exposed_purple=exposed_purple)


def main():
    pygame.init();pygame.display.set_mode((1,1))
    images=ROOT/'assets/images';backup=ROOT/'.cache/part1-originals';backup.mkdir(parents=True,exist_ok=True)
    entries={}
    def process(name,kind,key):
        path=images/(name+'.png');original=path.read_bytes()
        if not (backup/path.name).exists():(backup/path.name).write_bytes(original)
        image=pygame.image.load(str(path)).convert_alpha();before=report(image)
        out=canonical_full(image) if kind=='portrait' else edge_finish(quantize(unified_chibi(clean(image),key)))
        out=edge_finish(quantize(out));pygame.image.save(out,str(path))
        entries[path.name]=dict(kind=kind,character=key,before=before,after=report(out),source_sha256=hashlib.sha256(original).hexdigest())
    for key,(_,full,chibi) in CAST_ASSETS.items():
        process(full,'portrait',key);process(chibi,'chibi',key)
    for key in GUEST_POOL:
        process(key,'portrait',key);process(key+'_chibi','chibi',key)
    for key,variants in PORTRAITS.items():
        for filename in variants.values():process(Path(filename).stem,'portrait',key)
    states={}
    for key,cut in [('heroine',.50),('olli',.48),('atsuko',.52),('morris',.46)]:
        for pose in ('back','turn'):
            source=ROOT/'.cache/state-sources'/f'{key}_{pose}_source.png'
            if not source.exists():continue
            image=clean(pygame.image.load(str(source)).convert_alpha())
            b=image.get_bounding_rect(min_alpha=10);image=image.subsurface(b)
            split=round(image.get_height()*cut)
            head=image.subsurface((0,0,image.get_width(),split));head=head.subsurface(head.get_bounding_rect(min_alpha=10))
            body=image.subsurface((0,split,image.get_width(),image.get_height()-split));body=body.subsurface(body.get_bounding_rect(min_alpha=10))
            out=pygame.Surface((80,104),pygame.SRCALPHA)
            out.blit(pygame.transform.scale(body,(40,52)),(20,48))
            head=pygame.transform.scale(head,(min(56,round(head.get_width()*48/head.get_height())),48))
            out.blit(head,head.get_rect(midbottom=(40,52)))
            if pose=='turn':
                # Reuse the actual back-view torso, hands, feet and garment pixels.
                base=pygame.image.load(str(images/f'{key}_back.png')).convert_alpha()
                out.blit(base,(0,52),pygame.Rect(0,52,80,52))
            out=edge_finish(quantize(out))
            if pose=='turn':
                for x in range(80):
                    for y in range(52,104):out.set_at((x,y),base.get_at((x,y)))
            path=images/f'{key}_{pose}.png';pygame.image.save(out,str(path))
            entries[path.name]=dict(kind='map_state',character=key,after=report(out))
            states.setdefault(key,{})[pose]=path.name
    (ROOT/'data/visual_states.json').write_text(json.dumps(states,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (ROOT/'docs/part1-art-audit.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Audited',len(entries),'active assets; state sets:',states)
    pygame.quit()


if __name__=='__main__':
    raise SystemExit('Historical exporter retired; use tools/restore_pixel_cast.py SOURCE_DIRECTORY.')
