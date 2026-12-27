"""Hooks the mod into the game: adds the interactions, schedules comebacks, registers cheats."""
import functools

import alarms
import services
import sims4.commands
from date_and_time import create_time_span
from sims4.resources import Types
from sims4.tuning.instance_manager import InstanceManager
from zone import Zone

from kpop_fandom import data, fandom
from kpop_fandom.log import guarded


def after(owner, name):
    """Run the decorated function after owner.name, without changing the original's result."""
    def decorator(func):
        original = getattr(owner, name)
        safe = guarded(func)

        @functools.wraps(original)
        def wrapper(self, *args, **kwargs):
            result = original(self, *args, **kwargs)
            safe(self)
            return result
        setattr(owner, name, wrapper)
        return func
    return decorator


def _extended(current, instance_ids):
    found = [fandom.tuning(Types.INTERACTION, i) for i in instance_ids]
    if None in found:
        fandom.missing('interactions')
    return tuple(current) + tuple(a for a in found if a is not None and a not in current)


@after(InstanceManager, 'load_data_into_class_instances')
def add_interactions(manager):
    if manager.TYPE == Types.OBJECT:
        sim = manager.get(data.SIM_OBJECT)
        if sim is not None:
            sim._super_affordances = _extended(sim._super_affordances, data.SELF_INTERACTIONS)
    elif manager.TYPE == Types.SNIPPET:
        mixers = manager.get(data.FRIENDLY_MIXERS)
        if mixers is not None:
            mixers.value = _extended(mixers.value, data.SOCIAL_INTERACTIONS)


class _Comebacks:
    handle = None


_comebacks = _Comebacks()


@after(Zone, 'on_loading_screen_animation_finished')
def schedule_comebacks(_zone):
    if _comebacks.handle is not None:
        try:
            alarms.cancel_alarm(_comebacks.handle)
        except Exception:
            pass  # the old zone's clock is already gone
    _comebacks.handle = alarms.add_alarm(
        _comebacks, create_time_span(hours=data.COMEBACK_HOURS),
        lambda _: fandom.comeback(services.active_household()), repeating=True)


@sims4.commands.Command('kpop.status', command_type=sims4.commands.CommandType.Live)
def kpop_status(_connection=None):
    output = sims4.commands.CheatOutput(_connection)
    household = services.active_household()
    output('K-pop Fandom {} is running with {} artists.'.format(data.VERSION, len(data.GROUPS)))
    for sim_info in (household.sim_info_gen() if household is not None else ()):
        output('{}: {}'.format(sim_info.first_name, fandom.favourite_text(sim_info)))


@sims4.commands.Command('kpop.comeback', command_type=sims4.commands.CommandType.Live)
def kpop_comeback(_connection=None):
    if not fandom.comeback(services.active_household(), forced=True):
        sims4.commands.CheatOutput(_connection)('Nobody in this household has a favourite group yet.')
