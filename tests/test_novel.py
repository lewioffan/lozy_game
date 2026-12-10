import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import pygame
from campaign import CAMPAIGN_EVENTS
from story import StoryState
from story_ui import StoryPanel, journal_entries
from scenes.game_scene import GameScene, CHAIRS
from locations import tables
from cast_ui import CastPanel
from novel_ui import DIALOGUE_RECT
from savegame import read_checkpoint, write_checkpoint


class NovelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1280,720))

    def setUp(self):
        self.state = StoryState()
        self.scene = GameScene(SimpleNamespace(story=self.state))

    def finish_reading(self, panel):
        while not panel.last_text_page:
            panel.advance()

    def test_notebook_has_no_future_outline(self):
        text = '\n'.join(journal_entries(self.state))
        for word in ['Марта','банкет','полиция','Тигры','Олдрик','рукопис','фанфик','PDF','стр.']:
            self.assertNotIn(word, text)
        event = CAMPAIGN_EVENTS[0]
        panel = StoryPanel(self.scene,event)
        self.assertEqual(self.state.clues, [])
        self.finish_reading(panel)
        panel.select(event['choices'][0])
        self.assertIn('договор', '\n'.join(journal_entries(self.state)).lower())
        self.assertNotIn('Марта', '\n'.join(journal_entries(self.state)))

    def test_unknown_characters_stay_out_of_gallery(self):
        self.assertEqual(CastPanel(self.scene).known_keys, ('olli',))
        panel = StoryPanel(self.scene,next(e for e in CAMPAIGN_EVENTS if e['id']=='bar_intro'))
        self.assertIn('atsuko',self.state.met)
        self.assertIn('atsuko',CastPanel(self.scene).known_keys)
        self.assertNotIn('bri',CastPanel(self.scene).known_keys)
        panel.draw(pygame.display.get_surface())

    def test_known_people_persist(self):
        self.state.met.update({'morris','atsuko'})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'save.json'
            write_checkpoint(self.state,2,path=path)
            restored,_=read_checkpoint(path)
            self.assertEqual(restored.met,self.state.met)

    def test_choices_are_right_of_dialogue_and_source_never_passed_to_renderer(self):
        for event in CAMPAIGN_EVENTS:
            panel=StoryPanel(self.scene,dict(event,source='SECRET MANUSCRIPT FILE'))
            self.finish_reading(panel)
            for button in panel.buttons:
                self.assertLessEqual(button.rect.bottom,DIALOGUE_RECT.top)
                self.assertGreater(button.rect.left,DIALOGUE_RECT.centerx)
                self.assertLessEqual(button.rect.right,1280)
                self.assertLessEqual(button.rect.bottom,720)
            with patch('story_ui.draw_novel') as render:
                panel.draw(pygame.display.get_surface())
                self.assertNotIn('SECRET MANUSCRIPT FILE',str(render.call_args))

    def test_scene_cooldown_prevents_back_to_back_modals(self):
        self.state.seen.add('contract')
        self.scene.day.elapsed=6000
        self.scene.location='corridor'
        self.scene.player.x,self.scene.player.y=630,360
        self.scene.story_cooldown_ms=2000
        self.scene.update(1000)
        self.assertIsNone(self.scene.story_panel)
        self.scene.update(1000)
        self.assertEqual(self.scene.story_panel.event['id'],'first_shift')

    def test_service_condition_is_required(self):
        self.state.seen.update({'contract','first_shift','bar_intro'})
        self.scene.day.elapsed=40000
        self.scene.update(0)
        self.assertIsNone(self.scene.story_panel)
        self.scene.day.served=1
        self.scene.update(0)
        self.assertIsNone(self.scene.story_panel)
        self.scene._talk_character('polly')
        self.assertEqual(self.scene.story_panel.event['id'],'training')

    def test_reduced_table_count(self):
        self.assertEqual(len(tables('hall',CHAIRS)),4)
        self.assertEqual(len(tables('terrace',CHAIRS)),2)
        self.assertEqual(len(CHAIRS),6)

    def test_bri_and_guest_assets_have_transparent_edges(self):
        from characters import create_characters
        cast=create_characters()
        for key in ['bri','visitor_trade','visitor_night','visitor_island']:
            for image in [cast[key].full,cast[key].chibi]:
                w,h=image.get_size()
                for point in [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]:
                    self.assertEqual(image.get_at(point).a,0,(key,point))
                self.assertGreater(image.get_bounding_rect().height,90 if image.get_size()==(80,104) else 100)

    def test_long_text_requires_reading_before_choice(self):
        panel=StoryPanel(self.scene,CAMPAIGN_EVENTS[0])
        self.assertFalse(panel.last_text_page)
        self.assertEqual(panel.buttons,[])
        panel.select(panel.event['choices'][0])
        self.assertNotIn('contract',self.state.seen)
        self.finish_reading(panel)
        self.assertEqual(len(panel.buttons),2)
