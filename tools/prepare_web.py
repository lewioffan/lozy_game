"""Prepare a minimal pygbag app, excluding saves, venvs and development artifacts.

Run from anywhere: python tools/prepare_web.py
Output is always the disposable repository-local build/browser_app directory.
"""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]


def prepare(root=ROOT):
    root = Path(root).resolve()
    target = root / 'build' / 'browser_app'
    # Fixed generated location only; never remove a caller-provided output path.
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    files = list(root.glob('*.py'))
    files += [p for p in (root / 'scenes').rglob('*.py') if '__pycache__' not in p.parts]
    files += [p for p in (root / 'assets').rglob('*') if p.is_file()
              and 'variants' not in p.relative_to(root / 'assets').parts]
    files += [root / 'data' / 'menu.json']
    for source in files:
        relative = source.relative_to(root)
        destination = target / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    return target, len(files)


if __name__ == '__main__':
    target, count = prepare()
    print(f'Prepared {count} files in {target}')
    print('Preview: python -m pygbag --no_opt build/browser_app')
    print('Export:  python -m pygbag --no_opt --build --archive build/browser_app')
