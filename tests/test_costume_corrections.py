import json,hashlib,unittest
from pathlib import Path
import pygame
from characters import create_characters
from expressions import PORTRAITS,expression_for
from locations import DOORS

class CostumeCorrectionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):pygame.init();pygame.display.set_mode((1280,720))
 def test_approved_files_are_locked(self):
  data=json.loads(Path('data/visual_design_locks.json').read_text())
  for name,sha in data['files'].items():self.assertEqual(hashlib.sha256((Path('assets/images')/name).read_bytes()).hexdigest(),sha,name)
 def test_atsuko_has_four_distinct_faces_and_identical_body(self):
  cast=create_characters();images=[cast['atsuko'].full]+[cast['atsuko'].portrait_for(k) for k in ('amused','concerned','focused')]
  bodies=[pygame.image.tobytes(im.subsurface((0,165,384,603)),'RGBA') for im in images]
  self.assertTrue(all(body==bodies[0] for body in bodies))
  self.assertEqual(len({pygame.image.tobytes(im,'RGBA') for im in images}),4)
  approved=pygame.image.load('assets/references/atsuko-approved.png')
  changed=[]
  for y in range(768):
   for x in range(384):
    if images[0].get_at((x,y))!=approved.get_at((x,y)):
     if 140<=x<242 and 65<=y<158:continue # authored facial expressions; costume untouched
     changed.append((x,y))
     self.assertEqual(images[0].get_at((x,y)),(42,32,31,255))
     self.assertTrue(any(0<=x+dx<384 and 0<=y+dy<768 and not approved.get_at((x+dx,y+dy)).a for dx,dy in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1))))
  self.assertLessEqual(len(changed),102)  # matte only; no costume redesign
 def test_liam_uniform_is_the_restored_one_for_both_expressions(self):
  cast=create_characters();approved=pygame.image.load('assets/references/liam-approved.png')
  expected=pygame.image.tobytes(approved.subsurface((0,220,384,548)),'RGBA')
  for mood in ('neutral','wary'):
   self.assertEqual(pygame.image.tobytes(cast['liam'].portrait_for(mood).subsurface((0,220,384,548)),'RGBA'),expected)
 def test_atsuko_expression_changes_are_used(self):
  self.assertEqual(expression_for({'id':'bar_intro'},0),'amused')
  self.assertEqual(expression_for({'id':'bar_intro'},1),'focused')
  self.assertEqual(expression_for({'id':'character_atsuko_7','day':7}),'concerned')
 def test_island_guest_face_is_complete(self):
  image=pygame.image.load('assets/images/visitor_island_chibi.png')
  for y in range(30,52):
   for x in range(49,69):self.assertEqual(image.get_at((x,y)).a,255,(x,y))
 def test_street_entries_match_new_front_door_and_terrace_gate(self):
  entries=dict(DOORS['street']);self.assertGreater(pygame.Rect(entries['foyer']).centerx,500)
  self.assertGreater(pygame.Rect(entries['terrace']).centerx,1100)
