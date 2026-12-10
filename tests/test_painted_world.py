import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import unittest
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch
import pygame
from scenes.game_scene import GameScene
from story import StoryState
from campaign import CAMPAIGN_EVENTS
from locations import DOORS,draw_exit_hints
from scenic_objects import objects,layer
from room_art import room_background
from novel_ui import DIALOGUE_RECT,CHOICE_RECTS
from transitions import Fade


class PaintedWorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):pygame.init();pygame.display.set_mode((1280,720))

    def scene(self):
        scene=GameScene(SimpleNamespace(story=StoryState()))
        scene.game.story.seen.update(e['id'] for e in CAMPAIGN_EVENTS)
        return scene

    def test_far_character_click_never_moves_or_talks(self):
        scene=self.scene();key,x,y=scene.local_staff()[0]
        scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(x,y-75),button=1))
        self.assertIsNone(scene.story_panel);self.assertFalse(scene.dialogue.visible)
        self.assertIsNone(scene.pending_action)
        self.assertEqual(scene.walk_path,[])
        scene.player.x,scene.player.y=x,y
        scene.interact_nearby()
        self.assertTrue(scene.story_panel is not None or scene.dialogue.visible)

    def test_far_object_click_waits_for_arrival(self):
        scene=self.scene()
        scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(248,215),button=1))
        self.assertIsNone(scene.story_panel)
        self.assertIsNone(scene.pending_action)
        self.assertEqual(scene.walk_path,[])
        self.assertNotIn('place_service_cabinet',scene.game.story.seen)

    def test_doors_require_nearby_e_not_remote_click(self):
        scene=self.scene();rect=pygame.Rect(DOORS['hall'][0][1])
        scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=rect.center,button=1))
        self.assertEqual(scene.location,'hall');self.assertFalse(scene.fade.active)
        scene.player.x,scene.player.y=rect.center;scene.walk_path=[]
        scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_e))
        self.assertTrue(scene.fade.active)
        self.assertEqual(scene.fade.duration*2+scene.fade.hold,1000)
        self.assertFalse(scene.fade.thought)

    def test_story_conversation_does_not_open_across_room(self):
        scene=GameScene(SimpleNamespace(story=StoryState(seen={'contract'})))
        scene.location='corridor';scene.day.elapsed=8000
        self.assertFalse(scene.open_available_story())
        scene.player.x,scene.player.y=630,360
        self.assertTrue(scene.open_available_story())

    def test_full_width_dialogue_and_choices_immediately_above(self):
        self.assertGreater(DIALOGUE_RECT.width,1200)
        for rect in CHOICE_RECTS:
            self.assertLessEqual(rect.bottom,DIALOGUE_RECT.top)
            self.assertGreater(rect.left,780)
        self.assertLess(DIALOGUE_RECT.top-CHOICE_RECTS[-1].bottom,25)

    def test_painted_hall_has_no_generated_geometry_overlay(self):
        raw=pygame.image.load(str(Path('assets/images/scene_hall.png')))
        raw=pygame.transform.scale(raw,(1280,720))
        self.assertEqual(pygame.image.tobytes(raw,'RGB'),pygame.image.tobytes(room_background('hall'),'RGB'))
        image,bounds=layer('hall','bar')
        self.assertEqual(image.get_at((10,10)),room_background('hall').get_at((bounds.x+10,bounds.y+10)))

    def test_atsuko_feet_are_behind_painted_bar_front(self):
        scene=self.scene();_,x,y=next(a for a in scene.local_staff() if a[0]=='atsuko')
        bar=next(o for o in objects('hall') if o.key=='bar')
        self.assertGreater(y+41,min(p[1] for p in bar.polygon))
        self.assertLess(y+41,bar.depth)
        self.assertTrue(bar.polygon[0][0]<=x<=bar.polygon[1][0])

    def test_transition_black_hold_is_longer_and_runs_callback_once(self):
        fade=Fade(500,2000);calls=[];fade.start(lambda:calls.append(1),'Переведу дыхание.')
        fade.update(500);self.assertEqual(calls,[1]);self.assertEqual(fade.phase,'hold')
        fade.update(1500);self.assertEqual(fade.alpha,255)
        fade.update(500);fade.update(500)
        self.assertFalse(fade.active);self.assertEqual(calls,[1])

    def test_heroine_walk_has_visible_alternating_frames(self):
        scene=self.scene();character=scene.characters['heroine']
        a=pygame.Surface((240,240),pygame.SRCALPHA)
        b=pygame.Surface((240,240),pygame.SRCALPHA)
        character.draw_chibi_centered(a,120,150,.1,moving=True,animation_ms=140)
        character.draw_chibi_centered(b,120,150,.1,moving=True,animation_ms=420)
        self.assertNotEqual(pygame.image.tobytes(a,'RGBA'),pygame.image.tobytes(b,'RGBA'))
        self.assertTrue(all(frame.get_height()==136 for frame in character._world_frames.values()))

    def test_no_exit_hint_or_label_until_in_reach(self):
        surface=pygame.Surface((1280,720));scene=self.scene()
        scene.player.x,scene.player.y=640,500
        with patch('locations.get_font',wraps=__import__('fonts').get_font) as font:
            draw_exit_hints(surface,'hall',scene.player)
            font.assert_not_called()


if __name__=='__main__':unittest.main()
