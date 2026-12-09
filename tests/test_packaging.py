import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import savegame


class PackagingTests(unittest.TestCase):
    def test_frozen_windows_save_outside_bundle(self):
        with patch.object(sys, 'frozen', True, create=True), \
             patch.object(sys, 'platform', 'win32'), \
             patch.dict(os.environ, {'LOCALAPPDATA': str(Path.home() / 'test-local')}):
            self.assertEqual(savegame.default_save_path(),
                             Path.home() / 'test-local/NefritovyeLozy/savegame.json')

    def test_source_save_unchanged(self):
        with patch.object(sys, 'frozen', False, create=True):
            self.assertEqual(savegame.default_save_path(),
                             Path(savegame.__file__).resolve().parent / 'data/savegame.json')
