# PyInstaller: Windows one-folder distribution; run from the repository root.
from pathlib import Path

root = Path(SPECPATH)
datas = [(str(root / 'assets' / 'fonts'), 'assets/fonts'),
         (str(root / 'data' / 'menu.json'), 'data'),
         (str(root / 'data' / 'visual_states.json'), 'data')]
datas += [(str(p), 'assets/images') for p in (root / 'assets' / 'images').glob('*.png')]
a = Analysis([str(root / 'main.py')], pathex=[str(root)], binaries=[], datas=datas,
             hiddenimports=[], hookspath=[], hooksconfig={}, runtime_hooks=[],
             excludes=['tkinter'], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='NefritovyeLozy',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='NefritovyeLozy')
