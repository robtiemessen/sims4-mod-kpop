"""Errors are written to KpopFandom_log.txt next to the mod, and never reach the game."""
import functools
import os
import traceback


def _log_path():
    # __file__ looks like .../Mods/KpopFandom/KpopFandom.ts4script/kpop_fandom/log.pyc
    path = os.path.abspath(__file__)
    while path and not path.lower().endswith('.ts4script'):
        parent = os.path.dirname(path)
        if parent == path:
            return None
        path = parent
    return os.path.join(os.path.dirname(path), 'KpopFandom_log.txt')


def write(message):
    try:
        path = _log_path()
        if path:
            with open(path, 'a', encoding='utf-8') as f:
                f.write(message.rstrip() + '\n')
    except Exception:
        pass


def guarded(func):
    """Run func; on an unexpected error, log it and return None."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception:
            write(traceback.format_exc())
            return None
    return wrapper
