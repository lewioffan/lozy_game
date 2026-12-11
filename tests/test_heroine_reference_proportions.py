import unittest
import pygame
from expressions import expression_for

class HeroineReferenceTests(unittest.TestCase):
 def test_olli_and_liam_match_heroine_head_and_body_spans(self):
  for key in ('heroine','olli','liam'):
   im=pygame.image.load(f'assets/images/{key}_chibi.png')
   def span(y):
    xs=[x for x in range(104) if im.get_at((x,y)).a]
    return max(xs)-min(xs)+1 if xs else 0
   head=max(span(y) for y in range(10,58))
   body=max(span(y) for y in range(73,100))
   self.assertTrue(49<=head<=56,(key,head))
   self.assertLessEqual(body,head*.85,(key,head,body))
   self.assertEqual(im.get_bounding_rect().bottom,132)
   self.assertEqual(len(pygame.mask.from_surface(im).connected_components()),1,key)
 def test_reyn_expressions_share_all_body_pixels_and_have_local_faces(self):
  a=pygame.image.load('assets/images/guest_blue_full.png')
  b=pygame.image.load('assets/images/reyn_stern.png')
  self.assertEqual(pygame.image.tobytes(a.subsurface((0,140,384,628)),'RGBA'),pygame.image.tobytes(b.subsurface((0,140,384,628)),'RGBA'))
  changed=[]
  for y in range(140):
   for x in range(384):
    if a.get_at((x,y))!=b.get_at((x,y)):
     changed.append((x,y));self.assertTrue(155<=x<202 and 90<=y<140,(x,y))
  self.assertGreater(len(changed),10)
  self.assertLess(len(changed),600)
 def test_reyn_dialogue_reactions_use_both_expressions(self):
  self.assertEqual(expression_for({'id':'character_reyn_1'}),'stern')
  self.assertEqual(expression_for({'id':'character_reyn_1'},0),'neutral')
