# /// script
# dependencies = ["pygame-ce"]
# ///
"""Desktop and pygbag entry point. Run from Python, not by opening as HTML."""
import asyncio
import os
import sys
from pathlib import Path
from game import Game


async def main():
    os.chdir(Path(__file__).resolve().parent)
    game = Game()
    if '--smoke-test' in sys.argv:
        # CI launches the actual frozen exe, loads assets and renders core screens.
        import pygame
        game.current_scene.draw(game.screen)
        game.start_next_day(2)
        game.current_scene.draw(game.screen)
        from scenes.game_scene import KitchenPanel
        scene = game.current_scene
        KitchenPanel(scene.font, scene.font_small, scene.kitchen,
                     scene.characters['morris'], lambda: None).draw(game.screen)
        pygame.quit()
        return
    await game.run_async()


if __name__ == '__main__':
    asyncio.run(main())
