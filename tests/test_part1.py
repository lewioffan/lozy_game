import unittest
from chapter_one import OPENING, FIRST_CHAPTER
from dialogue_turns import turns_for
from campaign import CAMPAIGN_EVENTS as EVENTS

class PartOneTests(unittest.TestCase):
    def test_explicit_manuscript_is_used(self):
        for event in EVENTS:
            if event['id'] not in FIRST_CHAPTER: continue
            for slot, authored in enumerate(FIRST_CHAPTER[event['id']]):
                actual=turns_for(event,None if slot==0 else slot-1)
                self.assertEqual([vars(t) for t in actual],authored)

    def test_delone_binding_and_thoughts(self):
        turns=[]
        for page in OPENING:
            turns.append(page['turn'])
            for _,branch in page['choices']: turns.extend(branch)
        for branches in FIRST_CHAPTER.values():
            for branch in branches: turns.extend(branch)
        for turn in turns:
            if turn['speaker']=='Делоне':
                self.assertEqual(turn['portrait'],'heroine')
            if turn['thought']:
                self.assertEqual(turn['speaker'],'Делоне')
                self.assertFalse(turn['text'].startswith('—'))

    def test_state_pair_keeps_lower_body(self):
        import pygame
        from pathlib import Path
        for key in ('atsuko',):  # heroine/Ollie now use intact authored turns, not pasted torsos
            images=[pygame.image.load(str(Path('assets/images')/f'{key}_{pose}.png')) for pose in ('back','turn')]
            self.assertTrue(all(im.get_size()==(104,136) for im in images))
            self.assertEqual(pygame.image.tobytes(images[0].subsurface((0,64,104,72)),'RGBA'),pygame.image.tobytes(images[1].subsurface((0,64,104,72)),'RGBA'))
