"""Offline art pass. Run with requirements-art.txt; runtime never imports Pillow.

Uses active assets, not untracked cache originals. Already processed files are
skipped by output hashes, making repeated runs non-destructive.
"""
from pathlib import Path
import sys
import json
import hashlib
from PIL import Image, ImageFilter, ImageDraw
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from characters import CAST_ASSETS,GUEST_POOL
from expressions import PORTRAITS
IMAGES=ROOT/'assets/images'
MANIFEST=ROOT/'docs/cast-art-standard.json'
NEAREST=Image.Resampling.NEAREST
INK=(40,32,30,255)


def active_assets():
    entries={}
    for key,(_,full,chibi) in CAST_ASSETS.items():
        entries[full+'.png']=(key,'full')
        entries[chibi+'.png']=(key,'chibi')
    for key in GUEST_POOL:
        entries[key+'.png']=(key,'full')
        entries[key+'_chibi.png']=(key,'chibi')
    for key,variants in PORTRAITS.items():
        for name in variants.values():entries[name]=(key,'full')
    for key,states in json.loads((ROOT/'data/visual_states.json').read_text()).items():
        for name in states.values():entries[name]=(key,'state')
    return entries


def clean(image):
    image=image.convert('RGBA')
    remove_key=all(image.getpixel(p)[3]>128 for p in ((0,0),(image.width-1,0),(0,image.height-1),(image.width-1,image.height-1)))
    for y in range(image.height):
        for x in range(image.width):
            r,g,b,a=image.getpixel((x,y))
            # Transparent RGB is also zeroed: no hidden matte during resampling.
            if a<128 or (remove_key and r>120 and b>90 and g<r*.55 and b>r*.6):
                image.putpixel((x,y),(0,0,0,0))
            else:
                # Neutralize violet spill/shadows, not white shirts or pink hair.
                if b>r*1.05 and r>g*1.3 and b>g*1.5:
                    l=round((r+g+b)/3);r,g,b=l,round(l*.9),round(l*.85)
                image.putpixel((x,y),(r,g,b,255))
    return image


def chibi(image):
    if image.size!=(80,104):
        image=image.crop(image.getbbox())
        # The corrected Ollie source has its neck at 52% of visible height.
        split=round(image.height*.52)
        head=image.crop((0,0,image.width,split));body=image.crop((0,split,image.width,image.height))
    else:
        head=image.crop((0,4,80,52));body=image.crop((0,52,80,100))
    head=head.crop(head.getbbox());body=body.crop(body.getbbox())
    out=Image.new('RGBA',(80,104))
    out.paste(body.resize((36,56),NEAREST),(22,44))
    out.paste(head.resize((44,42),NEAREST),(18,4))
    return out


def outline(image):
    alpha=image.getchannel('A')
    interior=alpha.filter(ImageFilter.MinFilter(3))
    for y in range(image.height):
        for x in range(image.width):
            if alpha.getpixel((x,y)) and not interior.getpixel((x,y)):
                image.putpixel((x,y),INK)
    return image


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    entries=active_assets()
    old=json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    if old and all(old.get('assets',{}).get(n,{}).get('sha256')==digest(IMAGES/n) for n in entries):
        print('All active assets match standard; no changes.');return
    prepared={}
    for name,(key,kind) in entries.items():
        image=clean(Image.open(IMAGES/name))
        if old.get('assets',{}).get(name,{}).get('sha256')==digest(IMAGES/name):
            prepared[name]=image.resize((192,384),NEAREST) if kind=='full' else image
            continue
        if kind=='full':image=image.resize((192,384),NEAREST)
        else:image=chibi(image)
        prepared[name]=outline(image)
    # One shared 256-colour palette across the ENTIRE active cast, no dithering.
    atlas=Image.new('RGB',(192*10,384*((len(prepared)+9)//10)),INK[:3])
    for i,image in enumerate(prepared.values()):atlas.paste(image,(i%10*192,i//10*384),image)
    palette=atlas.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    outputs={}
    for name,image in prepared.items():
        alpha=image.getchannel('A')
        image=image.convert('RGB').quantize(palette=palette,dither=Image.Dither.NONE).convert('RGBA')
        image.putalpha(alpha)
        # Zero transparent RGB after palette conversion as well.
        blank=Image.new('RGBA',image.size);blank.paste(image,(0,0),alpha);image=blank
        if entries[name][1]=='full':image=image.resize((384,768),NEAREST)
        outputs[name]=image
    # Actual identical pixels, not alpha compositing, across back/head-turn pairs.
    for key in ('heroine','olli','atsuko'):
        base=outputs[key+'_back.png'];turn=outputs[key+'_turn.png']
        turn.paste(base.crop((0,44,80,104)),(0,44))
    metrics={}
    for name,image in outputs.items():
        image.save(IMAGES/name)
        metrics[name]={'character':entries[name][0],'kind':entries[name][1],
                       'size':list(image.size),'bounds':list(image.getbbox()),
                       'colors':len(image.getcolors(image.width*image.height)),
                       'sha256':digest(IMAGES/name)}
    MANIFEST.write_text(json.dumps({'version':1,'palette_colors':256,
        'full_logical_size':[192,384],'full_output_size':[384,768],
        'chibi_head':[18,4,44,42],'chibi_body':[22,44,36,56],
        'assets':metrics},ensure_ascii=False,indent=2)+'\n')
    print('Reworked',len(metrics),'active assets.')


if __name__=='__main__':main()
