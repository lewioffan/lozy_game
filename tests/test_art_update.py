import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import unittest
from pathlib import Path
from collections import deque
import pygame
from characters import create_characters, GUEST_POOL
from expressions import PORTRAITS, expression_for
from story import GUEST_TALKS, StoryState
from campaign import CAMPAIGN_EVENTS
from story_ui import StoryPanel
from scenes.game_scene import GameScene, CHAIRS
from locations import DOORS, tables
from room_art import room_background, furniture
from models import Visitor
from types import SimpleNamespace


class ArtUpdateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1280,720))
        cls.characters=create_characters()

    def test_five_guests_have_portraits_chibis_and_conversations(self):
        self.assertEqual(len(GUEST_POOL),5)
        self.assertEqual(set(GUEST_POOL),set(GUEST_TALKS))
        for key in GUEST_POOL:
            char=self.characters[key]
            self.assertIsNotNone(char.full)
            self.assertIsNotNone(char.chibi)
            self.assertIsNot(char.full,char.chibi)
            for image in [char.full,char.chibi]:
                w,h=image.get_size()
                for point in [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]:
                    self.assertEqual(image.get_at(point).a,0,(key,point))

    def test_all_emotion_files_load_without_replacing_neutral(self):
        for key,variants in PORTRAITS.items():
            char=self.characters[key]
            self.assertIs(char.portrait_for('neutral'),char.full)
            self.assertIs(char.portrait_for('missing'),char.full)
            for mood in variants:
                self.assertIn(mood,char.expressions)
                image=char.portrait_for(mood)
                self.assertIsNot(image,char.full)
                self.assertEqual(image.get_at((0,0)).a,0,(key,mood))
                # A background accidentally left opaque must not define its bounds.
                self.assertLess(image.get_bounding_rect(min_alpha=10).width,image.get_width())

    def test_reply_changes_olli_expression(self):
        event=next(e for e in CAMPAIGN_EVENTS if e['id']=='bouquet')
        self.assertEqual(expression_for(event),'warm')
        self.assertEqual(expression_for(event,0),'warm')
        self.assertEqual(expression_for(event,1),'serious')
        scene=GameScene(SimpleNamespace(story=StoryState()))
        panel=StoryPanel(scene,event)
        while not panel.last_text_page:panel.advance()
        panel.select(event['choices'][1])
        self.assertEqual(panel.reply_index,1)
        self.assertEqual(expression_for(event,panel.reply_index),'serious')
        panel.draw(pygame.display.get_surface())

    def test_left_right_sprites_are_mirrored_and_cached(self):
        char=self.characters['visitor_artist']
        self.assertEqual(char.native_facing,'left')
        surface=pygame.Surface((300,200))
        char.draw_chibi_centered(surface,150,100,.1,facing='left')
        char.draw_chibi_centered(surface,150,100,.1,facing='right')
        left,right=char._world_frames['left'],char._world_frames['right']
        self.assertEqual(pygame.image.tobytes(pygame.transform.flip(left,True,False),'RGBA'),
                         pygame.image.tobytes(right,'RGBA'))
        char.draw_chibi_centered(surface,150,100,.1,facing='right')
        self.assertIs(char._world_frames['right'],right)

    def test_guest_turns_toward_center_and_exit(self):
        v=Visitor('Guest',0,'visitor_artist')
        v.state='sitting';v.x=420;v.update(0,CHAIRS)
        self.assertEqual(v.facing,'right')
        v.x=780;v.update(0,CHAIRS)
        self.assertEqual(v.facing,'left')
        v.state='leaving';v.update(0,CHAIRS)
        self.assertEqual(v.facing,'right')

    def test_backgrounds_cached_distinct_and_furniture_clear_of_doors(self):
        for room,doors in DOORS.items():
            image=room_background(room)
            self.assertEqual(image.get_size(),(1280,720))
            self.assertIs(image,room_background(room))
            for _,bounds in doors:
                self.assertFalse(any(pygame.Rect(bounds).colliderect(rect) for rect in furniture(room)))
        self.assertNotEqual(pygame.image.tobytes(room_background('hall'),'RGB'),
                            pygame.image.tobytes(room_background('kitchen'),'RGB'))

    def test_decor_keeps_doors_service_and_tables_reachable(self):
        # Grid approximates the same foot rectangle used by move_player.
        for room,doors in DOORS.items():
            obstacles=[rect for _,rect in tables(room,CHAIRS)]+furniture(room)
            def clear(point):
                x,y=point
                return 30<=x<=1250 and 280<=y<=630 and not any(
                    pygame.Rect(x-12,y+12,24,16).colliderect(rect) for rect in obstacles)
            start=(760,600) if room=='kitchen' else (240,625) if room=='street' else (240,590)
            self.assertTrue(clear(start),room)
            queue=deque([start]);visited={start}
            while queue:
                x,y=queue.popleft()
                for point in [(x+10,y),(x-10,y),(x,y+10),(x,y-10)]:
                    if point not in visited and clear(point):
                        visited.add(point);queue.append(point)
            targets=[pygame.Rect(bounds).center for _,bounds in doors]
            targets += [CHAIRS[i] for i,_ in tables(room,CHAIRS)]
            if room=='kitchen':targets.append((740,470))
            for target in targets:
                self.assertTrue(any(pygame.Vector2(point).distance_to(target)<100 for point in visited),(room,target))
