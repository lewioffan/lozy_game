import unittest
import pygame
from tools.part1_art import report

class InnerSpriteGapTests(unittest.TestCase):
 def test_audit_detects_white_on_closed_inner_boundary(self):
  image=pygame.Surface((15,15),pygame.SRCALPHA);image.fill((30,30,30,255))
  image.fill((255,255,255,255),(4,4,7,7));image.fill((0,0,0,0),(5,5,5,5))
  self.assertGreater(report(image)['exposed_white'],0)
 def test_reyn_negative_spaces_are_transparent_in_both_states(self):
  for name in ('guest_blue_full','reyn_stern'):
   image=pygame.image.load('assets/images/'+name+'.png')
   for point in ((207,640),(200,610),(258,429),(263,442)):
    self.assertEqual(image.get_at(point).a,0,(name,point))
 def test_review_includes_inner_edges_for_every_active_sprite(self):
  import json
  from pathlib import Path
  audit=json.loads(Path('docs/cast-edge-audit.json').read_text())
  for name in audit:
   result=report(pygame.image.load('assets/images/'+name))
   self.assertEqual(result['exposed_white']+result['exposed_purple']+result['pure_magenta_pixels'],0,name)
