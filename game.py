import asyncio
import pygame
from transitions import Fade
from runtime import IS_BROWSER
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from story import StoryState
from savegame import write_checkpoint, read_checkpoint
from scenes.main_menu import MainMenu
from scenes.game_scene import GameScene
from scenes.end_day import EndDayScene


class Game:
    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT),
                                              0 if IS_BROWSER else pygame.FULLSCREEN)
        self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)).convert()
        pygame.display.set_caption('Нефритовые Лозы — Ресторан')
        self.clock = pygame.time.Clock()
        self.running = True
        self.fade = Fade(duration=650,hold=1800)
        self.fullscreen = not IS_BROWSER

        self.story = StoryState()
        self.save_notice = ''
        self.scenes = {}
        self.current_scene = None

        self.scenes['menu'] = MainMenu(self)
        self.scenes['game'] = GameScene(self, day_number=1)
        self.change_scene('menu')
        from reader_controls import ReaderControls
        self.controls=ReaderControls(self)

    def toggle_fullscreen(self):
        if IS_BROWSER:
            # Browser fullscreen needs a user gesture handled by the HTML player.
            return
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

    def _viewport(self):
        """Keep the logical 1280×720 UI visible at any fullscreen resolution."""
        width, height = self.window.get_size()
        scale = min(width / SCREEN_WIDTH, height / SCREEN_HEIGHT)
        size = (max(1, int(SCREEN_WIDTH * scale)), max(1, int(SCREEN_HEIGHT * scale)))
        return pygame.Rect((width - size[0]) // 2, (height - size[1]) // 2, *size)

    def _map_pointer(self, event):
        if not hasattr(event, 'pos'):
            return event
        viewport = self._viewport()
        data = event.dict.copy()
        if viewport.collidepoint(event.pos):
            data['pos'] = (int((event.pos[0] - viewport.x) * SCREEN_WIDTH / viewport.w),
                           int((event.pos[1] - viewport.y) * SCREEN_HEIGHT / viewport.h))
        else:
            data['pos'] = (-1, -1)
        return pygame.event.Event(event.type, data)

    def _present(self):
        viewport = self._viewport()
        self.window.fill((0, 0, 0))
        self.window.blit(pygame.transform.scale(self.screen, viewport.size), viewport)
        pygame.display.flip()

    def change_scene(self, name, day_number=None):
        if name == 'menu':
            self.current_scene = self.scenes['menu']
        elif name == 'game':
            # Создаём новую игровую сцену с нужным номером дня
            if day_number is None:
                self.story = StoryState()
                self._checkpoint(1)
            num = day_number if day_number is not None else 1
            self.scenes['game'] = GameScene(self, day_number=num)
            self.current_scene = self.scenes['game']
        elif name == 'end_day':
            # Переход к экрану завершения дня
            self.current_scene = self.scenes.get('end_day')

    def _checkpoint(self, next_day, stats=None, complete=False):
        try:
            write_checkpoint(self.story, next_day, stats, complete)
            self.save_notice = ''
        except OSError:
            self.save_notice = 'Не удалось записать автосохранение.'

    def continue_game(self):
        saved = read_checkpoint()
        if saved is None:
            return False
        self.story, data = saved
        if data.get('complete'):
            self.scenes['end_day'] = EndDayScene(self, data.get('stats', {}), 10)
            self.current_scene = self.scenes['end_day']
        else:
            self.start_next_day(data['next_day'])
        return True

    def start_next_day(self, next_day_number):
        """Запуск следующего дня."""
        self.scenes['game'] = GameScene(self, day_number=next_day_number)
        self.current_scene = self.scenes['game']

    def end_day(self, stats, day_number):
        """Показать экран завершения дня."""
        self._checkpoint(min(day_number + 1, 10), stats, complete=day_number >= 10)
        self.scenes['end_day'] = EndDayScene(self, stats, day_number)
        self.current_scene = self.scenes['end_day']

    def transition_to(self, callback):
        return self.fade.start(callback,'Новый день сам ничего не исправит. Но я всё равно попробую.')

    def run(self):
        """Desktop-compatible entry point."""
        asyncio.run(self.run_async())

    async def run_async(self):
        while self.running:
            # Web scheduling is driven by the browser. Do not sleep-block its thread.
            dt = min(100, self.clock.tick(0 if IS_BROWSER else FPS))
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                mapped=self._map_pointer(event)
                if not self.fade.active and not self.controls.handle_event(mapped):self.current_scene.handle_event(mapped)

            if self.fade.active:self.fade.update(dt)
            elif not self.controls.modal:
                self.controls.update(dt)
                self.current_scene.update(dt)

            self.screen.fill((0, 0, 0))
            self.current_scene.draw(self.screen)
            self.controls.draw(self.screen)
            self.fade.draw(self.screen)
            self._present()
            await asyncio.sleep(0)

        pygame.quit()