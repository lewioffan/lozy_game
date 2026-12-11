import json
import unittest
from pathlib import Path
from types import SimpleNamespace
import pygame
from characters import CAST_ASSETS,GUEST_POOL
from locations import DOORS,tables,staff
from room_art import furniture
from wayfinding import clear,find_path
from scenes.game_scene import GameScene,CHAIRS
from story import StoryState
from manual_saves import snapshot,restore

class CohesiveCourtyardTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):pygame.init();pygame.display.set_mode((1280,720))
 def test_every_remaining_base_has_documented_method_and_common_head_span(self):
  methods=json.loads(Path('docs/cohesive-chibi-methods.json').read_text())
  names={chibi+'.png' for key,(_,_,chibi) in CAST_ASSETS.items() if key not in ('heroine','olli','liam')}
  names.update(key+'_chibi.png' for key in GUEST_POOL)
  self.assertEqual(len(names),17)
  self.assertTrue(names<=methods.keys())
  self.assertEqual(sum(e['method']=='whole authored redraw' for e in methods.values()),0)
  for name in names:
   im=pygame.image.load('assets/images/'+name)
   neck=74 if 'konrard' in name else 59
   widths=[]
   for y in range(10,neck):
    xs=[x for x in range(104) if im.get_at((x,y)).a]
    if xs:widths.append(max(xs)-min(xs)+1)
   self.assertTrue(49<=max(widths)<=56,(name,max(widths)))
   self.assertEqual(im.get_bounding_rect().bottom,132,name)
   mask=pygame.mask.from_surface(im)
   self.assertGreater(max(c.count() for c in mask.connected_components())/mask.count(),.95,name)
 def test_courtyard_exits_staff_and_tables_are_reachable(self):
  obstacles=[r for _,r in tables('terrace',CHAIRS)]+furniture('terrace')
  self.assertFalse(clear((650,330),obstacles)) # no walking through rear fence
  start=(650,610)
  targets=[pygame.Rect(r).center for _,r in DOORS['terrace']]
  targets += [CHAIRS[i] for i,_ in tables('terrace',CHAIRS)]
  targets += [(x,y) for _,x,y in staff('terrace',('olli','liam'))]
  for target in targets:
   self.assertTrue(clear(target,obstacles),target)
   self.assertTrue(find_path(start,target,obstacles),target)
 def test_street_gate_and_hall_have_reciprocal_clear_arrivals(self):
  game=SimpleNamespace(story=StoryState());scene=GameScene(game)
  for source in ('street','hall'):
   scene.location=source
   self.assertTrue(scene.change_location('terrace',animated=False))
   obstacles=[r for _,r in tables('terrace',CHAIRS)]+furniture('terrace')
   self.assertTrue(clear((scene.player.x,scene.player.y),obstacles))
   self.assertTrue(scene.change_location(source,animated=False))
 def test_layout_four_save_moves_player_out_of_new_fence(self):
  game=SimpleNamespace(story=StoryState(),scenes={});scene=GameScene(game);game.current_scene=scene
  scene.location='terrace';scene.player.x,scene.player.y=650,330
  data=snapshot(game);data['layout']=4
  loaded=restore(game,data)
  self.assertTrue(clear((loaded.player.x,loaded.player.y),furniture('terrace')))
  self.assertEqual(snapshot(game)['layout'],5)
