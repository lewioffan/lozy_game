import inspect
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import pygame
from fonts import get_dialogue_font
from reading import READER
from novel_ui import draw_novel,draw_portrait,TEXT_Y,TEXT_STEP,MAX_LINES
from characters import create_characters
from scenes.prologue import Prologue
from scenes.main_menu import MainMenu
from scenes.game_scene import GameScene,CHAIRS
from story import StoryState
from reader_controls import ReaderControls
from toolbar_layout import TOP_RECTS
from chapter_one import OPENING,FIRST_CHAPTER
from world_cast import draw_world_cast

class RecordingFont:
 def __init__(self,record):self.font=get_dialogue_font('heroine');self.record=record
 def size(self,text):return self.font.size(text)
 def render(self,text,*args):self.record.append(text);return self.font.render(text,*args)

class ReadabilityRevisionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):pygame.init();pygame.display.set_mode((1280,720))
 def tearDown(self):READER.reset()
 def test_thought_has_no_name_or_portrait_but_spoken_line_does(self):
  drawn=[];font=RecordingFont(drawn);surface=pygame.Surface((1280,720))
  with patch('novel_ui.get_dialogue_font',return_value=font),patch('novel_ui.draw_portrait') as portrait:
   draw_novel(surface,{},'heroine','Делоне','Прислушиваюсь к утру.',thought=True)
   portrait.assert_not_called();self.assertNotIn('Делоне',drawn)
   self.assertEqual(READER.history[-1][0],'')
   draw_novel(surface,{},'heroine','Делоне','Я уже встала.')
   self.assertIn('Делоне',drawn);portrait.assert_called_once()
 def test_unwanted_title_copy_removed(self):
  source=inspect.getsource(MainMenu.draw)
  self.assertNotIn('ДОБРО ПОЖАЛОВАТЬ',source)
  self.assertNotIn('Истории за закрытыми дверями',source)
 def test_all_top_buttons_fit_without_overlap(self):
  rects=[pygame.Rect(r) for r in TOP_RECTS.values()]
  for i,r in enumerate(rects):
   self.assertLessEqual(r.bottom,60);self.assertLess(r.right,885)
   self.assertTrue(all(not r.colliderect(other) for other in rects[i+1:]))
  game=SimpleNamespace(story=StoryState());scene=GameScene(game);game.current_scene=scene
  controls=ReaderControls(game)
  for button in controls.buttons():self.assertLessEqual(button.rect.bottom,60)
  self.assertEqual(scene.hud.btn_menu.rect,pygame.Rect(TOP_RECTS['menu']))
  self.assertEqual(scene.cast_button.rect,pygame.Rect(TOP_RECTS['cast']))
 def test_objective_card_renders_only_current_title(self):
  from presentation import draw_focus
  record=[];font=RecordingFont(record)
  goal=SimpleNamespace(title='Текущая цель',reason='Лишнее пояснение')
  with patch('presentation.current_objective',return_value=goal),patch('presentation.direction_point',return_value=()),patch('presentation.get_font',return_value=font):
   draw_focus(pygame.Surface((1280,720)),SimpleNamespace())
  self.assertEqual(record,['Текущая цель'])
 def test_portrait_is_larger_and_higher(self):
  target=SimpleNamespace(blit=lambda image,rect:record.append((image,rect)))
  record=[]
  with patch('pygame.time.get_ticks',return_value=0):draw_portrait(target,create_characters()['heroine'])
  sprite,rect=record[0]
  self.assertGreater(sprite.get_height(),440)
  self.assertGreaterEqual(rect.top,60);self.assertLessEqual(rect.bottom,564)
  self.assertLess(TEXT_Y+(MAX_LINES-1)*TEXT_STEP+get_dialogue_font('heroine').get_height(),666)
 def test_home_costume_is_selected_only_at_home_and_binding_stays_heroine(self):
  intro=Prologue(SimpleNamespace());surface=pygame.Surface((1280,720))
  for location,expected in (('home','heroine_home'),('entrance','heroine')):
   intro.page=next(i for i,p in enumerate(intro.pages) if p['location']==location and p['turn'].portrait=='heroine' and not p['turn'].thought)
   with patch('scenes.prologue.draw_novel') as draw:
    intro.draw(surface)
    self.assertIs(draw.call_args.args[1]['heroine'],intro.characters[expected])
    self.assertEqual(draw.call_args.args[2],'heroine')
  intro.text_page=999
  self.assertTrue(intro.last_text_page) # old pagination saves cannot get stuck
 def test_authored_thoughts_are_sustained_and_internal_dashes_restrained(self):
  turns=[p['turn'] for p in OPENING]
  for p in OPENING:
   for _,branch in p['choices']:turns.extend(branch)
  for branches in FIRST_CHAPTER.values():
   for branch in branches:turns.extend(branch)
  thoughts=[t['text'] for t in turns if t['thought']]
  self.assertGreater(sum(map(len,thoughts))/len(thoughts),350)
  self.assertLess(sum(t.count('—') for t in thoughts),5)
  self.assertTrue(all(t['portrait']=='heroine' for t in turns if t['speaker']=='Делоне'))
 def test_atsuko_and_mother_lips_have_shaded_volume(self):
  names=['mother_full','atsuko_full','atsuko_amused','atsuko_concerned','atsuko_focused']
  for name in names:
   image=pygame.image.load('assets/images/'+name+'.png')
   colors={tuple(image.get_at((x,y))) for y in range(122,141) for x in range(173,207)}
   self.assertGreater(len(colors),20,name)
 def test_morris_draws_in_front_of_back_counter(self):
  game=SimpleNamespace(story=StoryState());scene=GameScene(game);scene.location='kitchen';order=[]
  def actor(surface,character,*args,**kwargs):order.append(character.key)
  def obj(surface,room,object):order.append(object.key)
  with patch('work_models.draw_work_model',side_effect=actor),patch('world_cast.draw_object',side_effect=obj):
   draw_world_cast(pygame.Surface((1280,720)),scene,CHAIRS)
  self.assertGreater(order.index('morris'),order.index('back_counter'))
