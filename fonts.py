"""Bundled Cyrillic font, independent of installed system fonts/fontconfig."""
from pathlib import Path
import pygame

ROOT = Path(__file__).resolve().parent


def get_font(name, size, bold=False):
    font = pygame.font.Font(str(ROOT / 'assets/fonts/ui.ttf'), size)
    font.set_bold(bold)
    return font
