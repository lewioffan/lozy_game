"""Regression checks for the specific anatomy and face issues reported in play."""
import unittest
from pathlib import Path
import pygame

class TargetedCastRepairTests(unittest.TestCase):
 def load(self,name,source=False):
  base=Path('assets/references/targeted-repair-sources' if source else 'assets/images')
  return pygame.image.load(str(base/(name+'.png')))
 def test_phil_redraw_has_heroine_scale_head(self):
  im=self.load('phil_chibi')
  widths=[]
  for y in range(10,59):
   xs=[x for x in range(104) if im.get_at((x,y)).a]
   if xs:widths.append(max(xs)-min(xs)+1)
  self.assertTrue(49<=max(widths)<=56)
 def test_konrard_shorter_legs_without_enlarging_head(self):
  new=self.load('konrard_chibi');old=self.load('konrard_chibi',True)
  self.assertEqual(new.get_bounding_rect().bottom,132)
  self.assertEqual(new.get_bounding_rect().height,old.get_bounding_rect().height-15)
  self.assertEqual(new.get_bounding_rect().top,25)  # short stance retained after width matching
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
