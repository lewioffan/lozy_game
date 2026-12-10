import unittest
from types import SimpleNamespace
import pygame
from fonts import get_font
from ui import Button
from scenes.main_menu import MainMenu
from scenes.prologue import Prologue
from reader_controls import ReaderControls
from characters import create_characters
from story import StoryState
from scenes.game_scene import GameScene

class PresentationRevisionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  pygame.init();pygame.display.set_mode((1280,720))
 def test_bundled_title_and_ui_are_distinct_and_cyrillic(self):
  ui=get_font('ui',30);title=get_font('title',30)
  for font in (ui,title):self.assertTrue(all(m is not None for m in font.metrics('Нефритовые лозы ЖЩЁ')))
  self.assertNotEqual(pygame.image.tobytes(ui.render('Лозы',True,'white'),'RGBA'),pygame.image.tobytes(title.render('Лозы',True,'white'),'RGBA'))
 def test_menu_has_one_integrated_control_group(self):
  game=SimpleNamespace(story=StoryState(),running=True)
  game.current_scene=MainMenu(game);game.controls=ReaderControls(game)
  self.assertEqual(len(game.current_scene.buttons),5)
  self.assertIn('Загрузить',[b.text for b in game.current_scene.buttons])
  self.assertEqual(game.controls.buttons(),[])
 def test_button_default_hover_and_pressed_are_distinct(self):
  button=Button(0,0,100,40,'',get_font('ui',18),lambda:None)
  surface=pygame.Surface((100,40));button.draw(surface);normal=surface.get_at((20,20))
  button.handle_event(pygame.event.Event(pygame.MOUSEMOTION,pos=(20,20)));button.draw(surface);hover=surface.get_at((20,20))
  button.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,pos=(20,20),button=1));button.draw(surface)
  self.assertEqual(len({tuple(normal),tuple(hover),tuple(surface.get_at((20,20)))}),3)
 def test_home_opens_slowly_and_mother_has_portrait(self):
  intro=Prologue(SimpleNamespace());self.assertEqual(intro.pages[0]['location'],'home')
  self.assertNotIn('лечени',intro.pages[0]['turn'].text)
  mother=[p['turn'] for p in intro.pages if p['turn'].speaker=='Мама']
  self.assertGreaterEqual(len(mother),10)
  self.assertTrue(all(t.portrait=='mother' for t in mother))
  self.assertIsNotNone(intro.characters['mother'].full)
  self.assertTrue(any('сорок семь' in p['turn'].text for p in intro.pages))
 def test_ordinary_transition_is_one_second_and_has_no_quote(self):
  scene=GameScene(SimpleNamespace(story=StoryState()))
  scene.change_location('corridor')
  self.assertEqual(scene.fade.duration*2+scene.fade.hold,1000)
  self.assertEqual(scene.fade.thought,'')
