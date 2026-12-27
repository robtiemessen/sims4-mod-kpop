"""Adds the two interactions to Sims and registers the status cheat."""
import functools

import services
import sims4.commands
from sims4.resources import Types
from sims4.tuning.instance_manager import InstanceManager

from kpop_stars import data
from kpop_stars.log import guarded, write


@guarded
def add_interactions(manager):
    sim = manager.get(data.SIM_OBJECT) if manager.TYPE == Types.OBJECT else None
    if sim is None:
        return
    interactions = services.get_instance_manager(Types.INTERACTION)
    found = [interactions.get(i) for i in data.INTERACTIONS]
    if None in found:
        write('Interactions not found: is KpopStars.package installed next to the script?')
    sim._super_affordances += tuple(a for a in found if a is not None and a not in sim._super_affordances)


_original = InstanceManager.load_data_into_class_instances


@functools.wraps(_original)
def _load(self, *args, **kwargs):
    result = _original(self, *args, **kwargs)
    add_interactions(self)
    return result


InstanceManager.load_data_into_class_instances = _load


@sims4.commands.Command('kpopstars.status', command_type=sims4.commands.CommandType.Live)
def kpopstars_status(_connection=None):
    sims4.commands.CheatOutput(_connection)('K-pop Stars {} is running with {} stars in {} groups.'.format(
        data.VERSION, len(data.STARS), len(data.GROUPS)))
