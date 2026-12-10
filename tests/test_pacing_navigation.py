import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import unittest
from types import SimpleNamespace
import pygame
from story import StoryState
from campaign import CAMPAIGN_EVENTS,OPTIONAL_EVENTS
from scenes.game_scene import GameScene,CHAIRS
from sprite_style import HEAD_CUT,HEAD_RECT,BODY_RECT,FOOT_LINE,body_parts
from characters import CAST_ASSETS,GUEST_POOL
from objectives import current_objective,direction_point,BEATS
from wayfinding import find_path,clear,visible
from animation import walk_frame


class PacingNavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init();pygame.display.set_mode((1280,720))
        cls.scene=GameScene(SimpleNamespace(story=StoryState()))

    def test_every_cast_member_has_audited_neck_landmark(self):
        self.assertEqual(set(HEAD_CUT),set(CAST_ASSETS)|set(GUEST_POOL))
        for key in HEAD_CUT:
            c=self.scene.characters[key]
            self.assertEqual(c.world_chibi.get_size(),(104,136))
            head,body=body_parts(c.chibi,key)
            self.assertTrue(head.get_bounding_rect().height)
            self.assertTrue(body.get_bounding_rect().height)
        self.assertEqual((HEAD_RECT.h,BODY_RECT.h,FOOT_LINE),(42,56,100))
        self.assertEqual(HEAD_CUT['konrard'],.38)

    def test_student_source_contains_one_figure_not_a_sheet(self):
        image=self.scene.characters['visitor_student'].chibi
        self.assertLess(image.get_width(),image.get_height())
        pieces=pygame.mask.from_surface(image,40).connected_components(100)
        self.assertEqual(len(pieces),1)

    def test_walk_does_not_change_canvas_or_foot_anchor(self):
        image=self.scene.characters['konrard'].world_chibi
        for phase in range(4):self.assertEqual(walk_frame(image,phase).get_size(),image.get_size())

    def test_optional_scenes_never_block_main_story(self):
        state=StoryState()
        for event in CAMPAIGN_EVENTS:
            if not event.get('optional'):state.seen.add(event['id'])
            self.assertFalse(any(key in OPTIONAL_EVENTS for key in event.get('after',[])))
        for day in range(1,11):
            self.assertTrue(state.chapter_complete(day))
            self.assertIsNone(state.due(day,999999,999))
        self.assertEqual(len([e for e in CAMPAIGN_EVENTS if e['day']==1 and not e.get('optional')]),3)

    def test_all_main_objectives_have_authored_context(self):
        for event in CAMPAIGN_EVENTS:
            if not event.get('optional'):self.assertIn(event['id'],BEATS)

    def test_main_goal_points_to_next_door_not_distant_person(self):
        scene=self.scene;scene.game.story=StoryState(seen={'contract'})
        scene.location='hall';scene.day.elapsed=6000;scene.player.holding_order=None
        scene.visitors=[]
        goal=current_objective(scene)
        self.assertIn('Олли',goal.title)
        self.assertEqual(goal.room,'corridor')
        self.assertEqual(direction_point(scene,goal),(97,307))

    def test_click_path_goes_around_table(self):
        obstacles=[pygame.Rect(450,350,150,180)]
        start=(400,440);target=(650,440)
        self.assertFalse(visible(start,target,obstacles))
        path=find_path(start,target,obstacles)
        self.assertTrue(path)
        anchor=start
        for point in path:
            self.assertTrue(visible(anchor,point,obstacles),(anchor,point))
            anchor=point
        self.assertEqual(path[-1],target)

    def test_click_inside_furniture_projects_to_walkable_floor(self):
        obstacles=[pygame.Rect(450,350,150,180)]
        path=find_path((400,440),(520,440),obstacles)
        self.assertTrue(path)
        self.assertTrue(clear(path[-1],obstacles))

    def test_first_shift_never_spawns_a_crowd(self):
        scene=self.scene;scene.visitors=[];scene.day.number=1;scene.day.served=0
        scene.guest_serial=0
        for _ in range(8):scene.spawn_visitor()
        self.assertEqual(len(scene.visitors),1)

    def test_visitors_move_by_elapsed_time_not_frame_count(self):
        from models import Visitor
        a=Visitor('A',0,'visitor_trade');b=Visitor('B',0,'visitor_trade')
        a.update(200,CHAIRS)
        b.update(100,CHAIRS);b.update(100,CHAIRS)
        self.assertAlmostEqual(a.x,b.x);self.assertAlmostEqual(a.y,b.y)

    def test_late_main_beats_use_service_not_invisible_waits(self):
        from campaign import SERVICE_BEATS
        for key,count in SERVICE_BEATS.items():
            event=next(e for e in CAMPAIGN_EVENTS if e['id']==key)
            self.assertEqual(event['at'],0)
            self.assertEqual(event['served'],count)

    def test_scene_renders_quiet_tracker_in_each_room(self):
        scene=self.scene;scene.game.story=StoryState();scene.player.holding_order=None
        for room in ('hall','terrace','corridor','kitchen'):
            scene.location=room
            scene.draw(pygame.display.get_surface())


if __name__=='__main__':unittest.main()
