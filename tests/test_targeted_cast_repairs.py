"""Regression checks for the specific anatomy and face issues reported in play."""
import unittest
from pathlib import Path
import pygame

class TargetedCastRepairTests(unittest.TestCase):
 def load(self,name,source=False):
  base=Path('assets/references/targeted-repair-sources' if source else 'assets/images')
  return pygame.image.load(str(base/(name+'.png')))
 def test_slimmer_bodies_preserve_heads(self):
  for name in ('phil_chibi',):  # Ollie/Liam now have whole heroine-referenced redraws
   new=self.load(name);old=self.load(name,True)
   self.assertEqual(pygame.image.tobytes(new.subsurface((0,0,104,49)),'RGBA'),pygame.image.tobytes(old.subsurface((0,0,104,49)),'RGBA'))
   body=pygame.Rect(0,70,104,62)
   self.assertLess(pygame.mask.from_surface(new.subsurface(body)).count(),pygame.mask.from_surface(old.subsurface(body)).count()*.86)
 def test_konrard_shorter_legs_without_enlarging_head(self):
  new=self.load('konrard_chibi');old=self.load('konrard_chibi',True)
  self.assertEqual(new.get_bounding_rect().bottom,132)
  self.assertEqual(new.get_bounding_rect().height,old.get_bounding_rect().height-15)
  self.assertEqual(pygame.image.tobytes(new.subsurface((0,15,104,85)),'RGBA'),pygame.image.tobytes(old.subsurface((0,0,104,85)),'RGBA'))
 def test_whole_turns_have_one_connected_silhouette_and_no_seam(self):
  for name in ('heroine_turn','olli_turn'):
   im=self.load(name);mask=pygame.mask.from_surface(im)
   self.assertEqual(len(mask.connected_components()),1,name)
   self.assertEqual(im.get_bounding_rect().bottom,132)
   # The former split at y=64 created a discontinuity across neck/torso.
   for y in range(50,75):
    row=[x for x in range(104) if im.get_at((x,y)).a]
    nextrow=[x for x in range(104) if im.get_at((x,y+1)).a]
    self.assertGreater(len(row),20,(name,y))
    self.assertLess(abs(sum(row)/len(row)-sum(nextrow)/len(nextrow)),6,(name,y))
 def test_olli_faces_are_lossless_historical_texture(self):
  for name in ('olli_full','olli_warm','olli_serious'):
   box=pygame.Rect(150,72,75,80)
   self.assertEqual(pygame.image.tobytes(self.load(name).subsurface(box),'RGBA'),pygame.image.tobytes(self.load(name,True).subsurface(box),'RGBA'))
 def test_faas_has_no_white_in_two_pixel_contour_band(self):
  im=self.load('guest_hawaii_chibi')
  for y in range(2,134):
   for x in range(2,102):
    r,g,b,a=im.get_at((x,y))
    if a and min(r,g,b)>175 and max(r,g,b)-min(r,g,b)<45:
     self.assertFalse(any(not im.get_at((x+dx,y+dy)).a for dx in range(-2,3) for dy in range(-2,3)),(x,y))
