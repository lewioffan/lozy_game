import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
import pygame
from scenes.game_scene import GameScene,CHAIRS
from story import StoryState
from visitor_names import POOLS,FEMALE_NAMES,MALE_NAMES,repair_legacy_name
from locations import DOORS,draw_exit_hints,move_player
from room_art import furniture,room_background
from manual_saves import snapshot,restore
from work_models import model_frame

class WorldRepairTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):pygame.init();pygame.display.set_mode((1280,720))
 def scene(self):return GameScene(SimpleNamespace(story=StoryState()))
 def test_new_visitor_names_follow_sprite_pool(self):
  scene=self.scene()
  for key,pool in POOLS.items():
   scene.visitors=[];scene.guest_pool=[key];scene.guest_index=0;scene.spawn_visitor()
   self.assertEqual(scene.visitors[0].character_key,key)
   self.assertIn(scene.visitors[0].name,pool)
  self.assertIn(repair_legacy_name(FEMALE_NAMES[0],'visitor_student'),MALE_NAMES)
  self.assertEqual(repair_legacy_name('Особое имя','visitor_student'),'Особое имя')
 def test_exit_hint_draws_no_circle_or_label(self):
  surface=pygame.Surface((1280,720));surface.fill((71,55,41));before=pygame.image.tobytes(surface,'RGB')
  player=SimpleNamespace(x=100,y=550);draw_exit_hints(surface,'hall',player)
  self.assertEqual(before,pygame.image.tobytes(surface,'RGB'))
 def test_corridor_is_not_vertically_slice_stretched(self):
  raw=pygame.transform.scale(pygame.image.load('assets/images/scene_corridor.png'),(1280,720))
  self.assertEqual(pygame.image.tobytes(raw,'RGB'),pygame.image.tobytes(room_background('corridor'),'RGB'))
 def test_kitchen_model_has_separate_walk_frames(self):
  frames=[model_frame('heroine',i) for i in range(4)]
  self.assertTrue(all(f is not None and f.get_size()==(160,280) for f in frames))
  self.assertEqual(len({pygame.image.tobytes(f,'RGBA') for f in frames}),4)
  self.assertTrue(all(set(pygame.image.tobytes(f,'RGBA')[3::4])<={0,255} for f in frames))
  self.assertIsNotNone(model_frame('morris',0))
 def test_player_cannot_walk_into_counter_back_wall(self):
  scene=self.scene();scene.location='kitchen';scene.player.x,scene.player.y=740,500
  for _ in range(40):move_player(scene.player,0,-1,100,furniture('kitchen'))
  body=pygame.Rect(scene.player.x-12,scene.player.y+12,24,16)
  self.assertTrue(all(not body.colliderect(r) for r in furniture('kitchen')))
  self.assertGreaterEqual(scene.player.y,418)
 def test_both_stair_bases_and_door_behind_reception_work(self):
  scene=self.scene();scene.location='foyer'
  self.assertEqual(len([d for d,_ in DOORS['foyer'] if d=='upstairs']),2)
  for destination,bounds in DOORS['foyer']:
   if destination!='upstairs':continue
   stair_scene=self.scene();stair_scene.location='foyer'
   stair_scene.player.x,stair_scene.player.y=pygame.Rect(bounds).center
   self.assertTrue(stair_scene.try_stair_transition(-1))
   stair_scene.fade.update(stair_scene.fade.duration)
   self.assertEqual(stair_scene.location,'upstairs')
  self.assertTrue(scene.change_location('back_office',animated=False));self.assertEqual(scene.location,'back_office')
  self.assertTrue(scene.change_location('foyer',animated=False))
  self.assertLess(scene.player.y,360)
  body=pygame.Rect(scene.player.x-12,scene.player.y+12,24,16)
  self.assertTrue(all(not body.colliderect(r) for r in furniture('foyer')))
 def test_old_kitchen_save_repairs_blocked_position_and_guest_name(self):
  game=SimpleNamespace(story=StoryState(),scenes={});game.current_scene=GameScene(game)
  scene=game.current_scene;scene.location='kitchen';scene.player.x,scene.player.y=740,320
  visitor=scene.visitors[0];visitor.character_key='visitor_student';visitor.name=FEMALE_NAMES[0]
  data=snapshot(game);data['layout']=2
  loaded=restore(game,data)
  self.assertIn(loaded.visitors[0].name,MALE_NAMES)
  body=pygame.Rect(loaded.player.x-12,loaded.player.y+12,24,16)
  self.assertTrue(all(not body.colliderect(r) for r in furniture('kitchen')))
 def test_faas_clothes_have_no_semitransparent_alpha(self):
  for name,points in [('guest_hawaii_chibi.png',[(52,75),(52,85)]),('guest_hawaii_full.png',[(192,350),(192,500)])]:
   im=pygame.image.load('assets/images/'+name)
   self.assertTrue(set(pygame.image.tobytes(im,'RGBA')[3::4])<={0,255})
   for p in points:self.assertEqual(im.get_at(p).a,255,(name,p))
 def test_atsuko_is_clipped_behind_bar_top(self):
  scene=self.scene();surface=pygame.Surface((1280,720));clips=[]
  from characters import Character
  from world_cast import draw_world_cast
  def spy(character,surface,*args,**kwargs):
   if character.key=='atsuko':clips.append(surface.get_clip())
  with patch.object(Character,'draw_chibi_centered',spy):draw_world_cast(surface,scene,CHAIRS)
  self.assertTrue(clips);self.assertLessEqual(clips[0].bottom,302)
  self.assertEqual(surface.get_clip(),surface.get_rect())
