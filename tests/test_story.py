import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import unittest
from story import StoryState, EVENTS, GUEST_TALKS


class StoryTests(unittest.TestCase):
    def test_schedule_and_once(self):
        state = StoryState()
        self.assertEqual(state.due(1, 0)['id'], 'contract')
        for event in EVENTS:
            self.assertIsNone(state.due(event['day'], -1))
            self.assertTrue(state.apply(event['id'], event['choices'][0]))
            before = (state.suspicion, len(state.history), dict(state.trust))
            self.assertFalse(state.apply(event['id'], event['choices'][0]))
            self.assertEqual(before, (state.suspicion, len(state.history), state.trust))
        self.assertIsNone(state.due(1, 999999))

    def test_bounds_and_directions(self):
        state = StoryState()
        for i in range(30):
            from story import choice
            state.apply(str(i), choice('test', 'reply', {'Олли': 1}, 1, 'one clue'))
        self.assertEqual(state.suspicion, 10)
        self.assertEqual(state.trust['Олли'], 10)
        self.assertEqual(len(state.clues), 1)
        self.assertIn('коллективе', state.direction)
        state.clues = ['a', 'b', 'c', 'd']
        self.assertIn('Следовательница', state.direction)

    def test_content_valid(self):
        self.assertEqual(len({e['id'] for e in EVENTS}), len(EVENTS))
        for event in EVENTS:
            self.assertEqual(len(event['choices']), 2)
        self.assertEqual(set(GUEST_TALKS), {'visitor_trade', 'visitor_night', 'visitor_island', 'visitor_artist', 'visitor_student'})


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import pygame
        pygame.init()
        pygame.display.set_mode((1280, 720))

    def setUp(self):
        from types import SimpleNamespace
        self.game = SimpleNamespace(story=StoryState())
        from scenes.game_scene import GameScene
        self.scene = GameScene(self.game)

    def test_modal_pauses_and_choice(self):
        import pygame
        scene = self.scene
        scene.location='upstairs'
        scene.player.x,scene.player.y=750,550
        scene.update(100)
        self.assertIsNotNone(scene.story_panel)
        scene.draw(pygame.display.get_surface())
        scene.update(90000)
        self.assertEqual(scene.day.elapsed, 0)
        while not scene.story_panel.last_text_page:
            scene.story_panel.advance()
        scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1))
        self.assertIn('read_contract', self.game.story.flags)
        self.assertIn('contract', self.game.story.seen)
        scene.draw(pygame.display.get_surface())
        while scene.story_panel:
            scene.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RETURN))
        self.assertIsNone(scene.story_panel)
        scene._journal()
        for i in range(len(scene.story_panel.pages)):
            scene.story_panel.page = i
            scene.draw(pygame.display.get_surface())

    def test_guest_conversation_and_delivery(self):
        from models import OrderStatus
        scene = self.scene
        scene.spawn_visitor()
        visitor = scene.visitors[0]
        visitor.state = 'waiting'
        visitor.patience = 50
        visitor.take_order(scene.dishes[0])
        scene.pending_action, scene.pending_visitor = 'visitor', visitor
        scene._execute_pending_action()
        while not scene.story_panel.last_text_page:scene.story_panel.advance()
        scene.story_panel.select(scene.story_panel.event['choices'][0])
        self.assertEqual(visitor.patience, 70)
        scene.story_panel.close()
        visitor.order.status = OrderStatus.READY
        scene.player.holding_order = visitor.order
        scene.pending_action, scene.pending_visitor = 'visitor', visitor
        scene._execute_pending_action()
        self.assertEqual(scene.day.served, 1)
        self.assertGreater(scene.day.tips, 0)

    def test_morris_kitchen_conversation_once_per_day(self):
        import pygame
        scene = self.scene
        scene._toggle_kitchen()
        self.assertIsNotNone(scene.kitchen_panel)
        scene.draw(pygame.display.get_surface())
        button = scene.kitchen_panel.talk_button
        scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                            button=1, pos=button.rect.center))
        self.assertEqual(scene.story_panel.event['portrait'], 'morris')
        scene.draw(pygame.display.get_surface())
        while not scene.story_panel.last_text_page:scene.story_panel.advance()
        scene.story_panel.select(scene.story_panel.event['choices'][0])
        scene.story_panel.close()
        self.assertEqual(self.game.story.trust['Моррис'], 2)
        scene._talk_morris()
        self.assertTrue(scene.dialogue.visible)
        self.assertIsNone(scene.story_panel)
        self.assertEqual(self.game.story.trust['Моррис'], 2)
        scene.dialogue.hide()
        scene.day.number = 2
        scene._talk_morris()
        self.assertEqual(scene.story_panel.event['id'], 'morris_kitchen_2')

    def test_new_cast_panel_pauses_and_conversations_once(self):
        import pygame
        from cast_ui import NEW_CAST
        scene = self.scene
        self.game.story.met.update(NEW_CAST)
        scene._open_cast()
        panel = scene.cast_panel
        scene.draw(pygame.display.get_surface())
        scene.update(50000)
        self.assertEqual(scene.day.elapsed, 0)
        for i, key in enumerate(NEW_CAST):
            button = panel.buttons[i + 1]
            scene.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                                button=1, pos=button.rect.center))
            self.assertIsNone(scene.story_panel)
            scene.cast_panel=panel
            scene._talk_character(key)
            self.assertEqual(scene.story_panel.event['portrait'],key)
            scene.draw(pygame.display.get_surface())
            event = scene.story_panel.event
            while not scene.story_panel.last_text_page:scene.story_panel.advance()
            scene.story_panel.select(event['choices'][0])
            scene.story_panel.close()
            self.assertIs(scene.cast_panel, panel)
            before = dict(self.game.story.trust)
            scene._talk_character(key)
            self.assertIsNone(scene.story_panel)
            self.assertTrue(scene.dialogue.visible)
            self.assertEqual(before, self.game.story.trust)
            scene.dialogue.hide()
        scene.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_c))
        self.assertIsNone(scene.cast_panel)

    def test_paired_portraits(self):
        import pygame
        from story_ui import StoryPanel
        scene = self.scene
        event = next(e for e in EVENTS if e['id'] == 'fringe')
        self.assertEqual(event['portraits'], ['faas', 'liam'])
        StoryPanel(scene, event).draw(pygame.display.get_surface())

    def test_cancel_cleanup(self):
        scene = self.scene
        self.game.story.seen.update(e['id'] for e in EVENTS)
        scene.spawn_visitor()
        visitor = scene.visitors[0]
        visitor.state = 'gone'
        order = visitor.take_order(scene.dishes[0])
        order.cancel()
        scene.kitchen.add(order)
        scene.player.holding_order = order
        scene.update(10)
        self.assertEqual(scene.day.left, 1)
        self.assertEqual(scene.kitchen.queue, [])
        self.assertIsNone(scene.player.holding_order)
        scene.update(10)
        self.assertEqual(scene.day.left, 1)

    def test_every_event_renders_and_resolves(self):
        import pygame
        from story_ui import StoryPanel
        for event in EVENTS:
            for option in event['choices']:
                self.game.story = StoryState()
                panel = StoryPanel(self.scene, event)
                panel.draw(pygame.display.get_surface())
                while not panel.last_text_page:
                    panel.advance()
                panel.select(option)
                panel.draw(pygame.display.get_surface())
                self.assertIn(event['id'], self.game.story.seen)


class CastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import pygame
        pygame.init()
        pygame.display.set_mode((1280, 720))

    def test_cast_is_not_guest_pool(self):
        from characters import create_characters, GUEST_POOL
        cast = create_characters()
        for legacy, role in [('red_girl', 'bri'), ('blue_girl', 'reyn'), ('hawaii_guy', 'faas')]:
            self.assertIs(cast[legacy], cast[role])
            self.assertNotIn(role, GUEST_POOL)
            self.assertNotIn(legacy, GUEST_POOL)
        self.assertEqual(cast['heroine'].name, 'Делоне Эрвье')
        for key in ['bri', 'reyn', 'faas', 'olli', 'morris', 'liam', 'atsuko', 'konrard', 'phil', 'ruby', 'dori', 'julie', 'polly', 'iva']:
            self.assertIsNotNone(cast[key].full)
            self.assertIsNotNone(cast[key].chibi)
        for key in ['olli', 'morris', 'liam', 'atsuko', 'konrard', 'phil', 'ruby', 'dori', 'julie', 'polly', 'iva']:
            self.assertNotIn(key, GUEST_POOL)
            for image in [cast[key].full, cast[key].chibi]:
                self.assertEqual(image.get_at((0, 0)).a, 0)
                self.assertGreater(image.get_bounding_rect().height, 90 if image.get_size()==(80,104) else 100)

    def test_background_removal_keeps_black_and_enclosed_white(self):
        import pygame
        from characters import Character
        image = pygame.Surface((12, 12), pygame.SRCALPHA)
        image.fill('white')
        pygame.draw.rect(image, 'black', (2, 2, 8, 8))
        pygame.draw.rect(image, 'white', (4, 4, 4, 4))
        clean = Character.__new__(Character)._remove_solid_bg(image)
        self.assertEqual(clean.get_at((0, 0)).a, 0)
        self.assertEqual(clean.get_at((2, 2)).a, 255)
        self.assertEqual(clean.get_at((5, 5)).a, 255)


class ChromaKeyTests(unittest.TestCase):
    def test_chroma_preserves_desaturated_pink(self):
        import pygame
        from tools.prepare_sprites import clean_sprite
        pygame.init()
        pygame.display.set_mode((1, 1))
        image = pygame.Surface((3, 1), pygame.SRCALPHA)
        image.set_at((0, 0), (255, 0, 255, 255))
        image.set_at((1, 0), (233, 144, 202, 255))
        image.set_at((2, 0), (0, 0, 0, 255))
        clean = clean_sprite(image)
        self.assertEqual(clean.get_at((0, 0)).a, 0)
        self.assertEqual(tuple(clean.get_at((1, 0))), (233, 144, 202, 255))
        self.assertEqual(tuple(clean.get_at((2, 0))), (0, 0, 0, 255))


class ViewportTests(unittest.TestCase):
    def test_letterboxing_and_pointer_mapping(self):
        import pygame
        from game import Game
        pygame.init()
        game = Game.__new__(Game)
        for size in [(1024, 768), (1920, 1080), (2560, 1080), (800, 600)]:
            game.window = pygame.Surface(size)
            viewport = game._viewport()
            self.assertTrue(game.window.get_rect().contains(viewport))
            event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=viewport.center)
            mapped = game._map_pointer(event)
            self.assertLessEqual(abs(mapped.pos[0] - 640), 1)
            self.assertLessEqual(abs(mapped.pos[1] - 360), 1)
            if viewport.y:
                outside = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(0, 0))
                self.assertEqual(game._map_pointer(outside).pos, (-1, -1))


if __name__ == '__main__':
    unittest.main()
