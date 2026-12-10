import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import pygame
from transitions import Fade
from dialogue_turns import turns_for
from campaign import CAMPAIGN_EVENTS
from scenes.prologue import Prologue
from scenes.game_scene import GameScene
from story import StoryState
from models import Dish,Visitor,OrderStatus
from animation import walk_frame


class DialogueBarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init();pygame.display.set_mode((1280,720))
        cls.scene=GameScene(SimpleNamespace(story=StoryState()))

    def test_contract_attributes_each_spoken_line(self):
        event=next(e for e in CAMPAIGN_EVENTS if e['id']=='contract')
        turns=turns_for(event)
        self.assertEqual([t.portrait for t in turns if t.text.startswith('—')],['faas','faas','heroine','faas','faas'])
        self.assertTrue(all(t.text.count('\n')==0 for t in turns))
        self.assertEqual([t.portrait for t in turns_for(event,0) if t.text.startswith('—')],['heroine','faas','heroine','faas','faas'])

    def test_all_authored_events_split_at_line_breaks(self):
        for event in CAMPAIGN_EVENTS:
            for index in (None,0,1):
                for turn in turns_for(event,index):self.assertNotIn('\n',turn.text,event['id'])

    def test_phone_plain_name_and_silhouette(self):
        intro=Prologue(SimpleNamespace())
        for page in intro.pages:
            turn=page['turn']
            if turn.remote:
                self.assertEqual(turn.speaker,'Олли')
                self.assertEqual(turn.portrait,'olli')
        event=next(e for e in CAMPAIGN_EVENTS if e['id']=='missing_marta')
        self.assertTrue(all(t.remote for t in turns_for(event) if t.speaker=='Гейб'))
        from novel_ui import draw_portrait
        surface=pygame.Surface((1280,720),pygame.SRCALPHA)
        draw_portrait(surface,self.scene.characters['olli'],remote=True)
        self.assertLessEqual(max(pygame.image.tobytes(surface,'RGB')),17)

    def test_fade_calls_change_only_at_full_black(self):
        fade=Fade();seen=[]
        fade.start(lambda:seen.append(fade.alpha))
        fade.update(219);self.assertEqual(seen,[])
        fade.update(1);self.assertEqual(seen,[255])
        fade.update(220);self.assertFalse(fade.active)

    def test_location_changes_at_black_not_at_click(self):
        scene=self.scene
        scene.location='hall';scene.fade=Fade()
        scene.change_location('corridor')
        self.assertEqual(scene.location,'hall')
        scene.fade.update(220);self.assertEqual(scene.location,'corridor')
        self.assertEqual(scene.fade.alpha,255)
        scene.fade.update(220)

    def test_drink_handoff_pickup_and_delivery(self):
        from bar import Bar
        scene=self.scene;scene.bar=Bar();scene.player.holding_order=None
        visitor=Visitor('Guest',0,'visitor_trade');visitor.state='waiting';visitor.patience=100
        drink=next(d for d in scene.dishes if d.type=='drink')
        order=visitor.take_order([drink]);scene.visitors=[visitor]
        self.assertEqual(order.status,OrderStatus.ACCEPTED)
        self.assertNotIn(order,scene.kitchen.queue)
        scene._talk_character('atsuko')
        self.assertEqual(order.status,OrderStatus.COOKING)
        self.assertIn(order,scene.bar.orders)
        scene.dialogue.hide();scene.bar.update(order.total_cook_time)
        scene._talk_character('atsuko')
        self.assertIs(scene.player.holding_order,order)
        self.assertNotIn(order,scene.bar.orders)
        self.assertGreater(visitor.deliver(),0)
        self.assertEqual(order.status,OrderStatus.COMPLETED)
        scene.player.holding_order=None;scene.dialogue.hide()

    def test_bar_rejects_food_duplicates_and_expired_tickets(self):
        from bar import Bar
        menu=self.scene.dishes;v=Visitor('Guest',0,'visitor_trade');bar=Bar()
        food=v.take_order([next(d for d in menu if d.type!='drink')])
        self.assertFalse(bar.submit(food));v.order=None
        drink=v.take_order([next(d for d in menu if d.type=='drink')])
        self.assertTrue(bar.submit(drink));self.assertFalse(bar.submit(drink))
        drink.cancel();bar.update(0);self.assertEqual(bar.orders,[])

    def test_combo_never_mixes_food_and_drinks(self):
        v=Visitor('Guest',0,'visitor_trade')
        for _ in range(200):
            order=v.choose_order(self.scene.dishes,True)
            self.assertEqual(len({d.type for d in order}),1)

    def test_walk_frames_differ_and_idle_is_unchanged(self):
        source=pygame.Surface((30,82),pygame.SRCALPHA);source.fill((200,150,100))
        self.assertIs(walk_frame(source,0),source)
        self.assertNotEqual(pygame.image.tobytes(walk_frame(source,1),'RGBA'),pygame.image.tobytes(walk_frame(source,3),'RGBA'))


if __name__=='__main__':unittest.main()
