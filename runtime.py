"""Small browser boundary; game logic remains independent of the JS bridge."""
import sys

IS_BROWSER = sys.platform == 'emscripten'
SAVE_KEY = 'nefritovye-lozy.checkpoint.v1'


def browser_read_save():
    try:
        from platform import window
        value = window.localStorage.getItem(SAVE_KEY)
        return str(value) if value is not None else None
    except Exception as error:
        raise OSError('Browser storage is unavailable') from error


def browser_write_save(text):
    try:
        from platform import window
        window.localStorage.setItem(SAVE_KEY, text)
    except Exception as error:
        raise OSError('Browser storage is unavailable') from error
