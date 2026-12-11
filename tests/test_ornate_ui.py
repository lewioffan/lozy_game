import unittest
import pygame
from ornate_ui import panel_art

class OrnateUITests(unittest.TestCase):
 def test_panel_has_translucent_burgundy_center_and_clear_corner(self):
  panel=panel_art((1232,218),dialogue=True)
  r,g,b,a=panel.get_at((600,100))
  self.assertGreater(r,g);self.assertGreater(b,g)
  self.assertGreater(a,180);self.assertLess(a,255)
  self.assertEqual(panel.get_at((0,0)).a,0)
 def test_button_states_are_distinct_and_cached(self):
  panels=[panel_art((200,50),state) for state in ('normal','hover','pressed')]
  self.assertEqual(len({pygame.image.tobytes(p,'RGBA') for p in panels}),3)
  self.assertIs(panels[0],panel_art((200,50),'normal'))
 def test_reyn_original_shading_preserved_away_from_matte(self):
  ref=pygame.image.load('assets/references/reyn-shaded-approved.png')
  for name in ('guest_blue_full','reyn_stern'):
   im=pygame.image.load('assets/images/'+name+'.png')
   # Only local expression and two identified matte areas may change.
   for y in range(768):
    for x in range(384):
     if im.get_at((x,y))!=ref.get_at((x,y)):
      self.assertTrue((155<=x<202 and 90<=y<140) or (190<=x<224 and 560<=y<730) or (249<=x<274 and 379<=y<457),(name,x,y))
