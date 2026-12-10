"""Validate shipped PNGs without the offline Pillow toolchain."""
import json
import hashlib
import unittest
from pathlib import Path
import pygame
from characters import CAST_ASSETS,GUEST_POOL
from expressions import PORTRAITS

class CastArtStandardTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  pygame.init();pygame.display.set_mode((1,1))
  cls.manifest=json.loads(Path('docs/cast-art-standard.json').read_text())
 def test_every_active_asset_is_reviewed_and_current(self):
  expected=set()
  for _,full,chibi in CAST_ASSETS.values():expected.update((full+'.png',chibi+'.png'))
  for key in GUEST_POOL:expected.update((key+'.png',key+'_chibi.png'))
  for variants in PORTRAITS.values():expected.update(variants.values())
  for states in json.loads(Path('data/visual_states.json').read_text()).values():expected.update(states.values())
  self.assertEqual(set(self.manifest['assets']),expected)
  for name,entry in self.manifest['assets'].items():
   self.assertEqual(hashlib.sha256((Path('assets/images')/name).read_bytes()).hexdigest(),entry['sha256'],name)
 def test_fulls_share_actual_two_pixel_grid(self):
  for name,entry in self.manifest['assets'].items():
   if entry['kind']!='full':continue
   image=pygame.image.load('assets/images/'+name)
   self.assertEqual(image.get_size(),(384,768))
   reconstructed=pygame.transform.scale(pygame.transform.scale(image,(192,384)),(384,768))
   self.assertEqual(pygame.image.tobytes(image,'RGBA'),pygame.image.tobytes(reconstructed,'RGBA'),name)
 def test_binary_alpha_and_shared_palette(self):
  colors=set()
  for name in self.manifest['assets']:
   image=pygame.image.load('assets/images/'+name)
   raw=pygame.image.tobytes(image,'RGBA')
   self.assertTrue(set(raw[3::4])<={0,255},name)
   colors.update(zip(raw[0::4],raw[1::4],raw[2::4],raw[3::4]))
   w,h=image.get_size()
   for p in ((0,0),(w-1,0),(0,h-1),(w-1,h-1)):self.assertEqual(image.get_at(p).a,0,name)
  self.assertLessEqual(len(colors),257)
 def test_all_contours_have_no_white_or_purple_matte(self):
  for name in self.manifest['assets']:
   image=pygame.image.load('assets/images/'+name)
   for component in pygame.mask.from_surface(image).connected_components():
    for point in component.outline():
     r,g,b,a=image.get_at(point)
     self.assertFalse(min(r,g,b)>190 and max(r,g,b)-min(r,g,b)<30,(name,point))
     self.assertFalse(min(r,b)>85 and max(1,g)*1.65<min(r,b) and abs(r-b)<85,(name,point))
 def test_back_and_turn_share_entire_torso(self):
  for key in ('heroine','olli','atsuko'):
   images=[pygame.image.load(f'assets/images/{key}_{pose}.png') for pose in ('back','turn')]
   self.assertEqual(pygame.image.tobytes(images[0].subsurface((0,44,80,60)),'RGBA'),pygame.image.tobytes(images[1].subsurface((0,44,80,60)),'RGBA'))
