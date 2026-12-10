"""Player preferences, independent from story saves."""
import json
from savegame_paths import user_file
GAME_SETTINGS={'patience_enabled':True,'text_speed':40,'auto_delay':2000}

def load_preferences():
    try:
        raw=json.loads(user_file('preferences.json').read_text(encoding='utf-8'))
        if type(raw.get('patience_enabled')) is bool:GAME_SETTINGS['patience_enabled']=raw['patience_enabled']
        if raw.get('text_speed') in (0,20,40,70):GAME_SETTINGS['text_speed']=raw['text_speed']
        if type(raw.get('auto_delay')) is int and 1000<=raw['auto_delay']<=6000:GAME_SETTINGS['auto_delay']=raw['auto_delay']
    except (OSError,ValueError,TypeError,AttributeError):pass

def save_preferences():
    path=user_file('preferences.json');path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.tmp');temp.write_text(json.dumps(GAME_SETTINGS),encoding='utf-8');temp.replace(path)
