import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from scenes.main_menu import MainMenu
from scenes.game_scene import GameScene
from scenes.end_day import EndDayScene


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        pygame.display.set_caption('Нефритовые Лозы — Ресторан')
        self.clock = pygame.time.Clock()
        self.running = True
        self.fullscreen = True

        self.scenes = {}
        self.current_scene = None

        self.scenes['menu'] = MainMenu(self)
        self.scenes['game'] = GameScene(self, day_number=1)
        self.change_scene('menu')

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

    def change_scene(self, name, day_number=None):
        if name == 'menu':
            self.current_scene = self.scenes['menu']
        elif name == 'game':
            # Создаём новую игровую сцену с нужным номером дня
            num = day_number if day_number is not None else 1
            self.scenes['game'] = GameScene(self, day_number=num)
            self.current_scene = self.scenes['game']
        elif name == 'end_day':
            # Переход к экрану завершения дня
            self.current_scene = self.scenes.get('end_day')

    def start_next_day(self, next_day_number):
        """Запуск следующего дня."""
        self.scenes['game'] = GameScene(self, day_number=next_day_number)
        self.current_scene = self.scenes['game']

    def end_day(self, stats, day_number):
        """Показать экран завершения дня."""
        self.scenes['end_day'] = EndDayScene(self, stats, day_number)
        self.current_scene = self.scenes['end_day']

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.toggle_fullscreen()
                self.current_scene.handle_event(event)

            self.current_scene.update(dt)
            self.screen.fill((0, 0, 0))
            self.current_scene.draw(self.screen)
            pygame.display.flip()

        pygame.quit()