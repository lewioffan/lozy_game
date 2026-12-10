import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
import pygame
from story import StoryState, EVENTS
from campaign import CHAPTERS
from roster import WAITERS
from savegame import write_checkpoint, read_checkpoint


class CampaignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1280, 720))

    def test_chronology_and_service_gates(self):
        state = StoryState()
        self.assertEqual(state.due(1, 999999)['id'], 'contract')
        for event_id in ['contract', 'first_shift', 'bar_intro']:
            event = state.due(1, 999999)
            self.assertEqual(event['id'], event_id)
            state.apply(event['id'], event['choices'][0])
        self.assertIsNone(state.due(1, 999999, served=0))
        self.assertIsNone(state.due(1,999999,served=1))
        self.assertTrue(state.chapter_complete(1))

    def test_all_ten_chapters_both_choice_paths(self):
        from scenes.game_scene import GameScene
        for branch in (0, 1):
            state = StoryState()
            ended = []
            game = SimpleNamespace(story=state, end_day=lambda stats, day: ended.append(day))
            for day, chapter in CHAPTERS.items():
                scene = GameScene(game, day)
                scene.day.elapsed = scene.day.duration
                scene.day.served = chapter['target']
                for _ in range(60):
                    upcoming = state.due(day, scene.day.elapsed, scene.day.served)
                    if upcoming and upcoming.get('room'):
                        scene.location = upcoming['room']
                        actor=next(((x,y) for k,x,y in scene.local_staff() if k==upcoming.get('portrait')),None)
                        if actor:scene.player.x,scene.player.y=actor
                    scene.update(3000)
                    if scene.story_panel:
                        scene.draw(pygame.display.get_surface())
                        panel = scene.story_panel
                        event = panel.event
                        self.assertTrue(all(key in state.seen for key in event.get('after', [])))
                        while not panel.last_text_page:
                            panel.advance()
                        panel.select(event['choices'][branch])
                        panel.draw(pygame.display.get_surface())
                        panel.close()
                    if scene.ended:
                        break
                self.assertTrue(scene.ended, f'day {day}, branch {branch} stuck')
                self.assertTrue(state.chapter_complete(day))
                self.assertIn(day, state.completed_days)
                self.assertEqual(ended.count(day), 1)
            self.assertIn('marta_missing', state.flags)
            self.assertIn('search_network', state.flags)
            self.assertEqual(len(ended), 10)
            self.assertEqual(len(state.seen),len([e for e in EVENTS if not e.get('optional')]))

    def test_first_shift_with_real_orders_and_finish_button(self):
        from scenes.game_scene import GameScene
        from models import OrderStatus
        ended = []
        game = SimpleNamespace(story=StoryState(), end_day=lambda stats, day: ended.append(day))
        scene = GameScene(game)
        for _ in range(300):
            if scene.story_panel:
                panel = scene.story_panel
                while not panel.last_text_page:
                    panel.advance()
                panel.select(panel.event['choices'][0])
                panel.close()
            elif scene.dialogue.visible:
                scene.dialogue.hide()
            else:
                if scene.player.holding_order:
                    scene.pending_action = 'visitor'
                    scene.pending_visitor = scene.player.holding_order.visitor
                    scene._execute_pending_action()
                else:
                    for visitor in scene.visitors:
                        if visitor.order and visitor.order.status==OrderStatus.ACCEPTED and all(d.type=='drink' for d in visitor.order.dishes):scene.bar.submit(visitor.order)
                    ready = scene.kitchen.take_ready() or scene.bar.pickup()
                    if ready:
                        self.assertEqual(ready.status, OrderStatus.READY)
                        scene.player.holding_order = ready
                    else:
                        visitor = next((v for v in scene.visitors if v.state == 'sitting'), None)
                        if visitor:
                            scene.pending_action, scene.pending_visitor = 'visitor', visitor
                            scene._execute_pending_action()
                if scene.ready_to_finish:
                    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1,
                                               pos=scene.finish_button.rect.center)
                    scene.handle_event(event)
                    break
            upcoming = game.story.due(1, scene.day.elapsed, scene.day.served)
            if upcoming and upcoming.get('room') and scene.player.holding_order is None:
                scene.location = upcoming['room']
                actor=next(((x,y) for k,x,y in scene.local_staff() if k==upcoming.get('portrait')),None)
                if actor:scene.player.x,scene.player.y=actor
            scene.update(1000)
        self.assertEqual(ended, [1])
        self.assertGreaterEqual(scene.day.served, 2)
        self.assertGreater(scene.day.earned, 0)
        self.assertTrue(game.story.chapter_complete(1))

    def test_no_waiters_in_guest_pool(self):
        from characters import GUEST_POOL
        self.assertEqual(len(WAITERS), 7)
        self.assertIn('olli', WAITERS)
        self.assertFalse(set(WAITERS) & set(GUEST_POOL))

    def test_every_gallery_page_and_waiter_conversation(self):
        from scenes.game_scene import GameScene
        from cast_ui import GALLERY_CAST
        from story import character_conversation
        game = SimpleNamespace(story=StoryState())
        scene = GameScene(game)
        game.story.met.update(GALLERY_CAST)
        scene._open_cast()
        panel = scene.cast_panel
        seen = []
        for page in range(panel.pages):
            panel.page = page
            panel._build_buttons()
            seen.extend(panel.visible_keys)
            panel.draw(pygame.display.get_surface())
            self.assertTrue(all(button.rect.bottom <= 720 for button in panel.buttons))
        self.assertEqual(seen, list(GALLERY_CAST))
        for key in GALLERY_CAST:
            event = character_conversation(key, 1)
            self.assertEqual(event['portrait'], key)
            game.story.apply(event['id'], event['choices'][0])
        self.assertTrue(all(game.story.trust.get(scene.characters[key].name, 0) for key in WAITERS))

    def test_help_requires_trust_and_can_only_be_used_once(self):
        from scenes.game_scene import GameScene
        from models import OrderStatus
        game = SimpleNamespace(story=StoryState())
        scene = GameScene(game)
        scene.local_staff=lambda:[('phil',300,400),('polly',300,400)]
        scene.player.x,scene.player.y=300,450
        self.assertIn('Сначала', scene._request_help('phil'))
        game.story.trust['Фил'] = 1
        self.assertIn('не потрачена', scene._request_help('phil'))
        self.assertFalse(scene.help_used)
        scene.spawn_visitor()
        visitor = scene.visitors[0]
        order = visitor.take_order(scene.dishes[0])
        order.status = OrderStatus.COOKING
        scene.kitchen.add(order)
        scene._request_help('phil')
        self.assertEqual(order.cook_progress, 4000)
        self.assertTrue(scene.help_used)
        scene._request_help('phil')
        self.assertEqual(order.cook_progress, 4000)
        scene.help_used = False
        game.story.trust['Полли'] = 1
        visitor.state = 'waiting'
        visitor.patience = 40
        scene._request_help('polly')
        self.assertEqual(visitor.patience, 65)

    def test_emergency_does_not_end_until_reply_is_read(self):
        from scenes.game_scene import GameScene
        from story_ui import StoryPanel
        ended = []
        game = SimpleNamespace(story=StoryState(), end_day=lambda stats, day: ended.append(day))
        scene = GameScene(game, 6)
        event = next(e for e in EVENTS if e['id'] == 'missing_marta')
        panel = StoryPanel(scene, event)
        scene.story_panel = panel
        while not panel.last_text_page:
            panel.advance()
        panel.select(event['choices'][0])
        scene.update(300000)
        self.assertFalse(scene.force_end)
        self.assertEqual(ended, [])
        panel.close()
        self.assertTrue(scene.force_end)
        scene.update(0)
        scene.update(0)
        self.assertEqual(ended, [6])

    def test_chapter_text_fits_modal(self):
        from story_ui import wrap
        from fonts import get_font
        font = get_font('ui', 20)
        for event in EVENTS:
            from dialogue_turns import turns_for
            for turn in turns_for(event):
                self.assertLessEqual(len(wrap(turn.text, font, 850)), 9, event['id'])
            for option in event['choices']:
                for turn in turns_for(event,event['choices'].index(option)):
                    self.assertLessEqual(len(wrap(turn.text, font, 850)), 10, event['id'])
                self.assertLessEqual(font.size(option['text'])[0], 820, event['id'])


class SaveTests(unittest.TestCase):
    def test_checkpoint_round_trip_and_corruption(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'checkpoint.json'
            self.assertIsNone(read_checkpoint(path))
            state = StoryState()
            for event in EVENTS[:5]:
                state.apply(event['id'], event['choices'][0])
            state.record_shift(1, 90)
            state.record_shift(1, 90)
            self.assertEqual(state.total_earned, 90)
            write_checkpoint(state, 2, {'served': 2}, path=path)
            restored, data = read_checkpoint(path)
            self.assertEqual(restored, state)
            self.assertEqual(data['next_day'], 2)
            self.assertFalse(path.with_suffix('.tmp').exists())
            path.write_text('{bad json')
            self.assertIsNone(read_checkpoint(path))
            path.write_text('[]')
            self.assertIsNone(read_checkpoint(path))


if __name__ == '__main__':
    unittest.main()
