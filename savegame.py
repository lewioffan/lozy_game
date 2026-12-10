"""Versioned end-of-chapter checkpoints; never serializes pygame objects."""
import json
import os
import sys
from pathlib import Path
from story import StoryState
from runtime import IS_BROWSER, browser_read_save, browser_write_save

def default_save_path():
    # Frozen Windows resources live in _internal, which must remain read-only.
    if getattr(sys, 'frozen', False) and sys.platform == 'win32':
        base = Path(os.environ.get('LOCALAPPDATA') or (Path.home() / 'AppData' / 'Local'))
        return base / 'NefritovyeLozy' / 'savegame.json'
    return Path(__file__).resolve().parent / 'data/savegame.json'


SAVE_PATH = default_save_path()


def write_checkpoint(state, next_day, stats=None, complete=False, path=None):
    use_browser = IS_BROWSER and path is None
    path = Path(path) if path is not None else SAVE_PATH
    data = dict(version=1, next_day=next_day, complete=complete, stats=stats or {},
                story=dict(met=sorted(state.met), skills=state.skills, trust=state.trust, suspicion=state.suspicion,
                           clues=state.clues, seen=sorted(state.seen), history=state.history,
                           flags=sorted(state.flags), completed_days=sorted(state.completed_days),
                           total_earned=state.total_earned))
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if use_browser:
        browser_write_save(text)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(text, encoding='utf-8')
    temp.replace(path)


def read_checkpoint(path=None):
    use_browser = IS_BROWSER and path is None
    path = Path(path) if path is not None else SAVE_PATH
    try:
        text = browser_read_save() if use_browser else path.read_text(encoding='utf-8')
        if not text:
            return None
        data = json.loads(text)
        if data['version'] != 1 or type(data['next_day']) is not int or not 1 <= data['next_day'] <= 10:
            return None
        raw = data['story']
        met = raw.get('met', ['heroine', 'olli'])
        if not isinstance(met, list) or not all(isinstance(k, str) for k in met):
            return None
        skills=raw.get('skills',dict(service=0,empathy=0,resolve=0))
        if not isinstance(skills,dict) or any(k not in ('service','empathy','resolve') or type(v) is not int or not 0<=v<=10 for k,v in skills.items()):return None
        trust = raw['trust']
        if not isinstance(trust, dict) or any(not isinstance(k, str) or type(v) is not int or not -5 <= v <= 10 for k, v in trust.items()):
            return None
        for key in ['clues', 'seen', 'history', 'flags']:
            if not isinstance(raw[key], list) or not all(isinstance(v, str) for v in raw[key]):
                return None
        if type(raw['suspicion']) is not int or not 0 <= raw['suspicion'] <= 10:
            return None
        if not isinstance(raw['completed_days'], list) or any(type(v) is not int or not 1 <= v <= 10 for v in raw['completed_days']):
            return None
        if type(raw['total_earned']) is not int or raw['total_earned'] < 0:
            return None
        if type(data.get('complete', False)) is not bool or not isinstance(data.get('stats', {}), dict):
            return None
        if any(type(v) is not int or v < 0 for v in data.get('stats', {}).values()):
            return None
        state = StoryState(skills=dict(skills),met=set(met), trust=dict(trust), suspicion=raw['suspicion'], clues=raw['clues'],
                           seen=set(raw['seen']), history=raw['history'], flags=set(raw['flags']),
                           completed_days=set(raw['completed_days']), total_earned=raw['total_earned'])
        if 'met' not in raw:
            from campaign import CAMPAIGN_EVENTS
            for event in CAMPAIGN_EVENTS:
                if event['id'] in state.seen:
                    state.met.update(event.get('portraits', [event.get('portrait', '')]))
            for key in ('phil','ruby','dori','julie','polly','iva','olli','morris','liam','atsuko','konrard','bri','reyn','faas'):
                if any(entry.startswith(f'character_{key}_') or entry.startswith(f'{key}_kitchen_') for entry in state.seen):
                    state.met.add(key)
        return state, data
    except (OSError, ValueError, KeyError, TypeError):
        return None
