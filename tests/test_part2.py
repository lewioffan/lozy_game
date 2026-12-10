import unittest
from types import SimpleNamespace
import pygame
from story import StoryState, character_conversation, choice
from locations import DOORS,NAMES
from scenes.game_scene import GameScene
from social_choices import with_consequences
from progression import requirements_met,relationship_status

class PartTwoTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  pygame.init();pygame.display.set_mode((1280,720))
 def test_floor_and_character_click_never_moves(self):
  s=GameScene(SimpleNamespace(story=StoryState()))
  old=(s.player.x,s.player.y,s.player.target_x,s.player.target_y)
  for point in ((640,600),(300,315),(1110,335)):
   s.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=point,button=1))
   self.assertEqual((s.player.x,s.player.y,s.player.target_x,s.player.target_y),old)
   self.assertEqual(s.walk_path,[])
  self.assertFalse(s.set_destination(600,600))
 def test_map_reciprocal_and_rooms_exist(self):
  self.assertEqual(sum(d=='upstairs' for d,_ in DOORS['foyer']),2)
  rooms=[k for k in NAMES if k.startswith('staff_room_')]
  self.assertEqual(len(rooms),4)
  for origin,exits in DOORS.items():
   for destination,_ in exits:
    self.assertIn(origin,[key for key,_ in DOORS[destination]])
 def test_all_rooms_render(self):
  s=GameScene(SimpleNamespace(story=StoryState()))
  surface=pygame.Surface((1280,720))
  for room in NAMES:
   s.location=room;s.draw(surface)
 def test_stats_migrate_and_cap_at_five(self):
  state=StoryState(skills={'service':9,'empathy':3,'resolve':0})
  self.assertEqual(state.skills['service'],5)
  option=choice('a','b');option['skills']={'service':10,'empathy':10}
  state.apply('test',option)
  self.assertEqual(state.skills['service'],5);self.assertEqual(state.skills['empathy'],5)
 def test_real_dialogue_gate_and_open_alternative(self):
  state=StoryState()
  event=with_consequences(character_conversation('liam',2),state)
  self.assertFalse(requirements_met(state,event['choices'][0]))
  self.assertTrue(requirements_met(state,event['choices'][1]))
  self.assertFalse(state.apply(event['id'],event['choices'][0]))
  self.assertNotIn(event['id'],state.seen)
  state.skills['service']=2
  self.assertTrue(state.apply(event['id'],event['choices'][0]))
 def test_service_does_not_change_relationships(self):
  from models import Visitor,OrderStatus
  s=GameScene(SimpleNamespace(story=StoryState()))
  visitor=Visitor('Гость',0,'visitor_trade');s.visitors=[visitor]
  order=visitor.take_order(s.dishes[0]);order.status=OrderStatus.READY
  s.player.holding_order=order
  s._interact_visitor(visitor)
  self.assertEqual(s.game.story.trust,{})
  self.assertTrue(s.note_done)
 def test_relationship_statuses(self):
  self.assertEqual([relationship_status(v) for v in (-1,0,1,3,7)],['Конфликт','Настороженность','Нейтралитет','Рабочее доверие','Теплота'])
