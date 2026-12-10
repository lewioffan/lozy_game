from pathlib import Path
import os
import sys

def user_file(name):
    if getattr(sys,'frozen',False) and sys.platform=='win32':
        return Path(os.environ.get('LOCALAPPDATA') or Path.home()/'AppData'/'Local')/'NefritovyeLozy'/name
    return Path(__file__).resolve().parent/'data'/name
