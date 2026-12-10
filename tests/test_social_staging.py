import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
import pygame
from story import StoryState,character_conversation
from social_choices import with_consequences
from savegame import write_checkpoint,read_checkpoint
from scenes.game_scene import GameScene
from story_ui import StoryPanel
from campaign import CAMPAIGN_EVENTS
from locations import staff
from characters import create_characters
from ui import DialogueBox
from fonts import get_font


class SocialStagingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init();pygame.display.set_mode((1280,720))
        cls.scene=GameScene(SimpleNamespace(story=StoryState()))

    def test_uniform_world_grid_leaves_portraits_and_sources_intact(self):
        for key,c in self.scene.characters.items():
            if key in ('red_girl','blue_girl','hawaii_guy','mother'):continue
            self.assertEqual(c.world_chibi.get_size(),(104,136),key)
            self.assertGreater(c.chibi.get_height(),100)
            self.assertEqual(c.world_chibi.get_at((0,0)).a,0)
            self.assertIsNot(c.full,c.world_chibi)

    def test_staff_are_grounded_or_behind_workstation(self):
        for room in ('hall','terrace','corridor','kitchen'):
            for key,x,y in staff(room,['phil','dori']):
                if key in ('atsuko','morris'):continue
                self.assertGreaterEqual(y+41,350,(room,key))

    def test_two_social_responses_have_distinct_persistent_effects(self):
        a,b=StoryState(),StoryState()
        ea=with_consequences(character_conversation('olli',1),a)
        eb=with_consequences(character_conversation('olli',1),b)
        a.apply(ea['id'],ea['choices'][0]);b.apply(eb['id'],eb['choices'][1])
        self.assertEqual(a.skills['service'],1);self.assertEqual(b.skills['resolve'],1)
        self.assertNotEqual(a.trust,b.trust)
        self.assertNotEqual(a.flags,b.flags)
        before=dict(a.skills)
        self.assertFalse(a.apply(ea['id'],ea['choices'][0]));self.assertEqual(a.skills,before)

    def test_boundaries_change_later_bouquet_scene(self):
        state=StoryState(flags={'social_olli_boundaries'})
        original=next(e for e in CAMPAIGN_EVENTS if e['id']=='bouquet')
        event=with_consequences(original,state)
        self.assertIn('Дверца моего шкафчика закрыта',event['text'])
        self.assertNotEqual(original['text'],event['text'])
        self.assertNotEqual(original['choices'][1]['reply'],event['choices'][1]['reply'])

    def test_cooperation_changes_liam_scene(self):
        original=next(e for e in CAMPAIGN_EVENTS if e['id']=='own_records')
        modified=with_consequences(original,StoryState(flags={'social_liam_cooperate'}))
        self.assertIn('как ты учил',modified['text'])
        self.assertNotEqual(original['text'],modified['text'])

    def test_new_statistics_checkpoint_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'save.json'
            state=StoryState(skills=dict(service=4,empathy=2,resolve=3),flags={'social_olli_boundaries'})
            write_checkpoint(state,2,path=path)
            restored,_=read_checkpoint(path)
            self.assertEqual(restored.skills,state.skills)
            self.assertEqual(restored.flags,state.flags)

    def test_novel_response_feedback_and_no_repeated_rewards(self):
        scene=self.scene;scene.game.story=StoryState()
        panel=StoryPanel(scene,character_conversation('polly',1))
        while not panel.last_text_page:panel.advance()
        panel.select(panel.event['choices'][0])
        self.assertIn('Сервис +1',panel.effect_label)
        before=dict(scene.game.story.skills)
        panel.select(panel.event['choices'][1]);self.assertEqual(scene.game.story.skills,before)
        panel.draw(pygame.display.get_surface())

    def test_regular_novel_box_reads_all_pages_before_closing(self):
        box=DialogueBox(get_font('ui',20),get_font('ui',20))
        box.show('Олли','Тихий разговор. '*200,character=self.scene.characters['olli'])
        box.advance();self.assertTrue(box.visible);self.assertEqual(box.page,1)
        for _ in range(100):
            if not box.visible:break
            box.draw(pygame.display.get_surface());box.advance()
        self.assertFalse(box.visible)


if __name__=='__main__':unittest.main()
