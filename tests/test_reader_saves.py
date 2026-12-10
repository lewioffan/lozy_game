import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace
import pygame
from reading import Reader,READER
from story import StoryState,character_conversation
from scenes.game_scene import GameScene
from scenes.prologue import Prologue
from story_ui import StoryPanel
from manual_saves import snapshot,restore,write_slot,read_slot
from reader_controls import ReaderControls
from models import OrderStatus
from novel_ui import draw_novel,DIALOGUE_RECT
from dialogue_turns import turns_for
from campaign import CAMPAIGN_EVENTS
from fonts import get_dialogue_font


class ReaderSaveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init();pygame.display.set_mode((1280,720))
        cls.scene=GameScene(SimpleNamespace(story=StoryState()))

    def tearDown(self):READER.reset()

    def game(self,scene=None):
        game=SimpleNamespace(story=StoryState(),scenes={},toggle_fullscreen=lambda:None)
        game.current_scene=scene or GameScene(game)
        game.current_scene.game=game
        return game

    def test_typewriter_speed_reveal_and_instant(self):
        reader=Reader();reader.enabled=True;reader.show('A',['abcdefghij'],'a')
        self.assertEqual(reader.shown_lines(),[''])
        reader.update(100,20);self.assertEqual(reader.shown_lines(),['ab'])
        reader.reveal();self.assertTrue(reader.complete)
        reader.show('B',['hello'],'b');reader.update(1,0);self.assertEqual(reader.shown_lines(),['hello'])

    def test_narration_has_no_heroine_portrait_but_speech_does(self):
        event=next(e for e in CAMPAIGN_EVENTS if e['id']=='contract')
        turns=turns_for(event)
        self.assertTrue(all(t.thought for t in turns if not t.text.startswith('—')))
        self.assertTrue(all(not t.thought for t in turns if t.text.startswith('—')))
        with patch('novel_ui.draw_portrait') as portrait:
            draw_novel(pygame.display.get_surface(),{},'heroine','Делоне','Думаю.',thought=True)
            portrait.assert_not_called()

    def test_rounded_fill_has_transparent_corners_and_no_location_label(self):
        surface=pygame.Surface((1280,720));surface.fill((100,100,100))
        draw_novel(surface,{},'','A','B',location='НЕ РИСОВАТЬ',thought=True)
        corner=surface.get_at(DIALOGUE_RECT.topleft)
        outside=surface.get_at((DIALOGUE_RECT.x-1,DIALOGUE_RECT.y))
        self.assertEqual(corner,outside)
        self.assertEqual(surface.get_at((50,35)),surface.get_at((10,35)))

    def test_all_speaker_fonts_match_delone(self):
        expected=pygame.image.tobytes(get_dialogue_font('heroine').render('Проверка',True,'white'),'RGBA')
        for key in ('olli','morris','reyn','faas','atsuko'):
            self.assertEqual(pygame.image.tobytes(get_dialogue_font(key).render('Проверка',True,'white'),'RGBA'),expected)

    def test_prologue_before_home_and_thoughts_hidden(self):
        intro=Prologue(SimpleNamespace())
        self.assertEqual(intro.pages[0]['location'],'home')
        self.assertTrue(intro.pages[0]['turn'].thought)
        self.assertGreaterEqual(sum(p['location']=='home' for p in intro.pages),25)
        first_mother=next(i for i,p in enumerate(intro.pages) if p['turn'].portrait=='mother')
        diagnosis=next(i for i,p in enumerate(intro.pages) if 'сорок семь' in p['turn'].text)
        self.assertLess(first_mother,diagnosis)

    def test_prologue_slot_restores_response_position(self):
        game=self.game();intro=Prologue(game);game.current_scene=intro
        intro.page=next(i for i,p in enumerate(intro.pages) if p['choices'])
        intro.select(intro.pages[intro.page]['choices'][0][1]);intro.response_index=2
        data=json.loads(json.dumps(snapshot(game)))
        restored=restore(game,data)
        self.assertEqual(restored.page,intro.page)
        self.assertEqual(restored.current_turn,intro.current_turn)

    def test_in_shift_slot_restores_tray_orders_and_stats(self):
        game=self.game();scene=game.current_scene;visitor=scene.visitors[0]
        order=visitor.take_order([scene.dishes[0]]);order.status=OrderStatus.READY
        scene.player.holding_order=order;scene.location='kitchen';scene.day.tips=53
        game.story.skills['empathy']=4
        data=json.loads(json.dumps(snapshot(game)));restored=restore(game,data)
        self.assertEqual(restored.location,'kitchen');self.assertEqual(restored.day.tips,53)
        self.assertIs(restored.player.holding_order,restored.visitors[0].order)
        self.assertIs(restored.player.holding_order.visitor,restored.visitors[0])
        self.assertEqual(game.story.skills['empathy'],4)

    def test_reply_slot_never_reapplies_effects(self):
        game=self.game();scene=game.current_scene
        panel=StoryPanel(scene,character_conversation('olli',1));scene.story_panel=panel
        while not panel.last_text_page:panel.advance()
        panel.select(panel.event['choices'][0]);skills=dict(game.story.skills);trust=dict(game.story.trust)
        data=json.loads(json.dumps(snapshot(game)));restored=restore(game,data)
        self.assertEqual(restored.story_panel.reply_index,0)
        self.assertEqual(game.story.skills,skills);self.assertEqual(game.story.trust,trust)
        self.assertEqual(restored.story_panel.current_text,panel.current_text)

    def test_bar_preparation_and_priority_limit_survive_load(self):
        game=self.game();scene=game.current_scene;visitor=scene.visitors[0]
        drink=next(d for d in scene.dishes if d.type=='drink')
        order=visitor.take_order([drink]);scene.bar.submit(order);scene.bar.update(1200)
        scene.kitchen.priority_used=True
        restored=restore(game,json.loads(json.dumps(snapshot(game))))
        self.assertEqual(restored.bar.orders[0].cook_progress,1200)
        self.assertIs(restored.bar.orders[0],restored.visitors[0].order)
        self.assertTrue(restored.kitchen.priority_used)

    def test_text_layout_reserves_space_for_controls(self):
        from novel_ui import text_pages
        pages=text_pages('Много слов. '*300,get_dialogue_font('heroine'))
        self.assertTrue(all(len(page)<=5 for page in pages))
        self.assertLess(504+4*27+get_dialogue_font('heroine').get_height(),653)

    def test_typing_offset_restored_on_first_render(self):
        game=self.game();game.current_scene=Prologue(game)
        READER.enabled=True;game.current_scene.draw(pygame.display.get_surface());READER.visible=9
        restored=restore(game,json.loads(json.dumps(snapshot(game))))
        restored.draw(pygame.display.get_surface());self.assertEqual(READER.visible,9)

    def test_old_layout_save_moves_guests_and_unstucks_player(self):
        from scenes.game_scene import CHAIRS
        from locations import tables
        from room_art import furniture
        from wayfinding import clear
        game=self.game();data=json.loads(json.dumps(snapshot(game)))
        data.pop('layout');data['location']='kitchen'
        data['player']['x']=240;data['player']['y']=590
        data['visitors'][0]['state']='sitting';data['visitors'][0]['x']=420
        restored=restore(game,data)
        obstacles=[r for _,r in tables('kitchen',CHAIRS)]+furniture('kitchen')
        self.assertTrue(clear((restored.player.x,restored.player.y),obstacles))
        v=restored.visitors[0]
        self.assertEqual((v.x,v.y),CHAIRS[v.chair_index])

    def test_slots_are_atomic_json_and_corruption_does_not_replace_game(self):
        game=self.game();old=game.current_scene
        with tempfile.TemporaryDirectory() as tmp,patch('manual_saves.slot_path',side_effect=lambda n:Path(tmp)/f'{n}.json'):
            write_slot(game,1);self.assertEqual(read_slot(1)['kind'],'game')
            self.assertFalse(list(Path(tmp).glob('*.tmp')))
        with self.assertRaises(ValueError):restore(game,{'version':99})
        self.assertIs(game.current_scene,old)

    def test_typing_click_reveals_without_advancing(self):
        game=self.game();game.current_scene=Prologue(game);controls=ReaderControls(game)
        game.current_scene.draw(pygame.display.get_surface());old=game.current_scene.page
        self.assertTrue(controls.handle_event(pygame.event.Event(pygame.KEYDOWN,key=pygame.K_RETURN)))
        self.assertTrue(READER.complete);self.assertEqual(game.current_scene.page,old)

    def test_auto_never_selects_choices_and_settings_pause_reading(self):
        game=self.game();intro=Prologue(game);game.current_scene=intro;controls=ReaderControls(game)
        intro.page=next(i for i,p in enumerate(intro.pages) if p['choices']);intro._buttons()
        intro.draw(pygame.display.get_surface());READER.reveal();READER.idle=20000;controls.auto=True
        controls.update(100);self.assertFalse(intro.responses)
        controls.open('settings');before=READER.visible;controls.update(9000);self.assertEqual(READER.visible,before)

    def test_history_only_opens_read_only_view(self):
        game=self.game();game.current_scene=Prologue(game);controls=ReaderControls(game)
        before=game.current_scene.page;READER.history=[('A','one'),('B','two')]
        controls.open('history');self.assertEqual(controls.history_index,0)
        controls.draw(pygame.display.get_surface());self.assertEqual(game.current_scene.page,before)


if __name__=='__main__':unittest.main()
