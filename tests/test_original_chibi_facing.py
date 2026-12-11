import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import pygame
from characters import create_characters,Character
from facing import staff_facing,visitor_facing
from scenes.game_scene import GameScene,CHAIRS
from story import StoryState
from world_cast import draw_world_cast

class OriginalChibiFacingTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):pygame.init();pygame.display.set_mode((1280,720))
 def test_restored_designs_use_only_original_pixels_and_contour_ink(self):
  methods=json.loads(Path('docs/cohesive-chibi-methods.json').read_text())
  for name in methods:
   old=pygame.image.load('assets/references/dori-repaired-approved.png' if name=='dori_chibi.png' else 'assets/references/cohesive-existing/'+name)
   new=pygame.image.load('assets/images/'+name)
   def colors(im):
    raw=pygame.image.tobytes(im,'RGBA')
    return {tuple(raw[i:i+4]) for i in range(0,len(raw),4)}
   self.assertTrue(colors(new)<=colors(old)|{(0,0,0,0),(42,32,31,255)},name)
 def test_all_cast_have_both_mirrored_runtime_directions(self):
  surface=pygame.Surface((250,180))
  for key,char in create_characters().items():
   if not char.chibi:continue
   char.draw_chibi_centered(surface,100,110,.1,facing='left')
   char.draw_chibi_centered(surface,100,110,.1,facing='right')
   self.assertEqual(pygame.image.tobytes(pygame.transform.flip(char._world_frames['left'],True,False),'RGBA'),pygame.image.tobytes(char._world_frames['right'],'RGBA'),key)
 def test_staff_look_at_player_from_either_side(self):
  self.assertEqual(staff_facing(600,450,SimpleNamespace(x=430,y=450)),'left')
  self.assertEqual(staff_facing(600,450,SimpleNamespace(x=770,y=450)),'right')
  self.assertEqual(staff_facing(300,300,SimpleNamespace(x=1000,y=600)),'right')
  self.assertEqual(staff_facing(1000,300,SimpleNamespace(x=300,y=600)),'left')
 def test_stationary_visitors_turn_but_walking_direction_is_retained(self):
  visitor=SimpleNamespace(x=500,y=450,state='waiting',facing='left')
  self.assertEqual(visitor_facing(visitor,SimpleNamespace(x=650,y=450)),'right')
  self.assertEqual(visitor.facing,'left') # no mutation of movement state
  visitor.state='leaving'
  self.assertEqual(visitor_facing(visitor,SimpleNamespace(x=650,y=450)),'left')
 def test_world_renderer_passes_changed_direction_to_staff(self):
  scene=GameScene(SimpleNamespace(story=StoryState()));scene.location='corridor'
  surface=pygame.Surface((1280,720));record=[]
  def capture(character,surface,*args,**kwargs):
   if character.key=='olli':record.append(kwargs.get('facing'))
  with patch.object(Character,'draw_chibi_centered',capture):
   scene.player.x,scene.player.y=450,360;draw_world_cast(surface,scene,CHAIRS)
   scene.player.x,scene.player.y=810,360;draw_world_cast(surface,scene,CHAIRS)
  self.assertEqual(record,['left','right'])
