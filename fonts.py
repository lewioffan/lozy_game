"""Bundled Cyrillic font, independent of installed system fonts/fontconfig."""
from pathlib import Path
import pygame

ROOT = Path(__file__).resolve().parent


def get_font(name, size, bold=False):
    font = pygame.font.Font(str(ROOT / 'assets/fonts/ui.ttf'), size)
    font.set_bold(bold)
    return font


# Distinct Cyrillic-safe voices; no dependence on fonts installed on the PC.
DIALOGUE_STYLES = {
    'heroine': ('dialogue-serif.ttf', False, False),
    'olli': ('ui.ttf', False, False),
    'morris': ('dialogue-mono.ttf', False, False),
    'atsuko': ('ui.ttf', True, False),
    'liam': ('dialogue-serif.ttf', False, True),
    'konrard': ('dialogue-mono.ttf', True, False),
    'bri': ('dialogue-serif.ttf', True, False),
    'reyn': ('ui.ttf', True, False),
    'faas': ('dialogue-mono.ttf', False, True),
    'phil': ('dialogue-serif.ttf', True, True),
    'ruby': ('ui.ttf', False, True),
    'dori': ('ui.ttf', True, False),
    'julie': ('dialogue-serif.ttf', False, True),
    'polly': ('dialogue-serif.ttf', False, False),
    'iva': ('dialogue-mono.ttf', False, False),
}


def get_dialogue_font(key, size=21):
    file, bold, italic = DIALOGUE_STYLES.get(key, ('ui.ttf', False, False))
    font = pygame.font.Font(str(ROOT / 'assets/fonts' / file), size)
    font.set_bold(bold)
    font.set_italic(italic)
    return font
