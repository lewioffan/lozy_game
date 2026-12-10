import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
import pygame
from exploration import PLACES, available_places, place_event
from story import StoryState
from story_ui import journal_entries
from scenes.game_scene import GameScene
from models import Visitor, OrderStatus
from savegame import read_checkpoint, write_checkpoint
from expressions import expression_for, PORTRAITS


class ObjectExplorationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1280,720))

    def setUp(self):
        self.state=StoryState()
        self.scene=GameScene(SimpleNamespace(story=self.state))

    def read_and_answer(self,index=0):
        panel=self.scene.story_panel
        while not panel.last_text_page:
            panel.advance()
        panel.select(panel.event['choices'][index])
        while not panel.last_text_page:
            panel.advance()
        panel.close()

    def test_four_optional_objects_not_known_in_advance(self):
        self.assertEqual(len(PLACES),4)
        for place in PLACES:
            self.assertNotIn(place.note,journal_entries(self.state))
            self.assertNotIn(place_event(place)['id'],self.state.seen)
            self.assertEqual(len(available_places(place.room)),1)

    def test_all_objects_add_only_their_observation_and_repeat_safely(self):
        for place in PLACES:
            self.scene.location=place.room
            before=list(self.state.clues)
            self.assertTrue(self.scene.inspect_place(place))
            self.assertEqual(before,self.state.clues)
            self.scene.draw(pygame.display.get_surface())
            self.read_and_answer()
            self.assertEqual(self.state.clues,before+[place.note])
            history=list(self.state.history)
            trust=dict(self.state.trust)
            self.assertTrue(self.scene.inspect_place(place))
            self.assertIsNone(self.scene.story_panel)
            self.assertTrue(self.scene.dialogue.visible)
            self.scene.draw(pygame.display.get_surface())
            self.scene.dialogue.hide()
            self.assertEqual(self.state.clues.count(place.note),1)
            self.assertEqual(self.state.history,history)
            self.assertEqual(self.state.trust,trust)

    def test_second_response_also_records_only_heard_facts(self):
        place=PLACES[0]
        self.scene.inspect_place(place)
        self.read_and_answer(1)
        self.assertEqual(self.state.clues,[place.note])

    def test_cannot_inspect_other_room_or_abandon_tray(self):
        self.assertFalse(self.scene.inspect_place(PLACES[1]))
        order=Visitor('Guest',0,'visitor_trade').take_order(self.scene.dishes[0])
        order.status=OrderStatus.READY
        self.scene.player.holding_order=order
        self.assertFalse(self.scene.inspect_place(PLACES[0]))
        self.assertIsNone(self.scene.story_panel)
        self.assertIs(self.scene.player.holding_order,order)
        self.assertEqual(self.state.clues,[])

    def test_nearby_e_works_click_and_hover_do_not(self):
        place=PLACES[0]
        self.scene.handle_event(pygame.event.Event(pygame.MOUSEMOTION,pos=place.point,rel=(0,0),buttons=(0,0,0)))
        self.assertIsNone(self.scene.story_panel)
        self.scene.player.x,self.scene.player.y=place.point[0],place.point[1]+65
        self.scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_e))
        self.assertEqual(self.scene.story_panel.event['id'],place_event(place)['id'])
        self.read_and_answer()
        self.scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(place.bounds[0]+2,place.bounds[1]+2),button=1))
        self.assertFalse(self.scene.dialogue.visible)
        self.scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_e))
        self.assertTrue(self.scene.dialogue.visible)

    def test_object_notes_survive_checkpoint(self):
        self.scene.inspect_place(PLACES[0]);self.read_and_answer()
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'save.json'
            write_checkpoint(self.state,2,path=path)
            restored,_=read_checkpoint(path)
            self.assertIn(PLACES[0].note,restored.clues)
            self.assertIn(place_event(PLACES[0])['id'],restored.seen)

    def test_new_emotions_are_tied_to_choices(self):
        expected=[('fireplace','bri','neutral','warm'),('spoons','reyn','stern','stern'),
                  ('liam_contacts','liam','wary','neutral'),('contract','faas','neutral','neutral')]
        for event_id,actor,opening,reply in expected:
            self.assertEqual(expression_for({'id':event_id}),opening)
            self.assertEqual(expression_for({'id':event_id},0),reply)
            self.assertIn(opening,{'neutral',*PORTRAITS[actor]})
            self.assertIn(reply,{'neutral',*PORTRAITS[actor]})
