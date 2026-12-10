import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import pygame
from story import StoryState
from scenes.game_scene import GameScene, CHAIRS
from scenes.prologue import Prologue
from locations import move_player, guest_room
from models import Player


class ExplorationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1280,720))

    def setUp(self):
        self.scene = GameScene(SimpleNamespace(story=StoryState()))

    def test_seated_guest_visible_immediately(self):
        visitor = self.scene.visitors[0]
        self.assertEqual(guest_room(visitor), 'hall')
        self.assertEqual(visitor.state, 'sitting')
        self.assertEqual((visitor.x, visitor.y), CHAIRS[visitor.chair_index])

    def test_room_route_and_render(self):
        self.assertFalse(self.scene.change_location('kitchen'))
        for room in ['corridor','kitchen','corridor','hall','terrace','hall']:
            self.assertTrue(self.scene.change_location(room))
            self.scene.update(self.scene.fade.duration)
            self.scene.update(self.scene.fade.hold)
            self.scene.update(self.scene.fade.duration)
            self.assertEqual(self.scene.location, room)
            self.scene.draw(pygame.display.get_surface())

    def test_hover_never_opens_talk(self):
        self.scene.game.story.seen.add('contract')
        self.scene.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=(1020,220), rel=(0,0), buttons=(0,0,0)))
        self.assertIsNone(self.scene.story_panel)
        self.assertFalse(self.scene.dialogue.visible)

    def test_e_interacts_with_nearby_visitor(self):
        visitor = self.scene.visitors[0]
        self.scene.player.x, self.scene.player.y = visitor.x + 60, visitor.y
        self.scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e))
        self.assertEqual(visitor.state, 'thinking')

    def test_story_waits_for_room_then_opens_automatically(self):
        scene = self.scene
        scene.game.story.seen.add('contract')
        scene.day.elapsed = 6000
        scene.update(0)
        self.assertIsNone(scene.story_panel)
        scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
        self.assertIsNone(scene.story_panel)
        scene.change_location('corridor')
        scene.update(scene.fade.duration)
        scene.update(scene.fade.hold)
        scene.update(scene.fade.duration)
        scene.player.x,scene.player.y=630,360
        scene.update(0)
        self.assertEqual(scene.story_panel.event['id'], 'first_shift')

    def test_movement_normalized_and_furniture_blocks(self):
        a, b = Player(500,500), Player(500,500)
        move_player(a, 1, 0, 100, [])
        move_player(b, 1, 1, 100, [])
        self.assertAlmostEqual(pygame.Vector2(a.x-500,a.y-500).length(),
                               pygame.Vector2(b.x-500,b.y-500).length())
        c = Player(500,500)
        move_player(c, 1, 0, 100, [pygame.Rect(520,500,50,60)])
        self.assertEqual(c.x, 500)

    def test_prologue_conversation_choices_and_entry(self):
        game = SimpleNamespace(change_scene=lambda name: setattr(self, 'entered', name))
        intro = Prologue(game)
        intro.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=(100,100)))
        self.assertEqual(intro.page,0)
        choices = 0
        for _ in range(150):
            intro.update(3000)
            intro.draw(pygame.display.get_surface())
            if intro.buttons:
                old_page = intro.page
                intro.advance()
                self.assertEqual(intro.page, old_page)
                intro.buttons[0].callback()
                choices += 1
            else:
                intro.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
            if hasattr(self, 'entered'):
                break
        self.assertEqual(choices, 2)
        self.assertEqual(self.entered, 'game')
