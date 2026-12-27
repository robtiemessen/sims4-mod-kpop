"""Fandom rules. A Sim's favourite group and bias are hidden traits, so the game saves them itself."""
import random

import services
import sims4.resources
from sims4.localization import LocalizationHelperTuning
from sims4.resources import Types

from kpop_fandom import data
from kpop_fandom.log import guarded, write

FAN_WAR_CHANCE = 0.35
STAN_FAN_WAR_CHANCE = 0.6
NPC_FAN_CHANCE = 0.75


def tuning(resource_type, instance_id):
    return services.get_instance_manager(resource_type).get(instance_id)


_warned = set()


def missing(kind):
    """Log a missing part of the package once per game session."""
    if kind not in _warned:
        _warned.add(kind)
        write('K-pop {} not found: is KpopFandom.package installed next to the script?'.format(kind))


def raw(text):
    return LocalizationHelperTuning.get_raw_text(text)


def sim_info_of(sim):
    return getattr(sim, 'sim_info', None) or sim


def _has_trait(sim_info, trait_id):
    trait = tuning(Types.TRAIT, trait_id)
    return trait is not None and sim_info.has_trait(trait)


def _set_trait(sim_info, trait_id, wanted):
    trait = tuning(Types.TRAIT, trait_id)
    if trait is None:
        missing('traits')
        return
    if wanted and not sim_info.has_trait(trait):
        sim_info.add_trait(trait)
    elif not wanted and sim_info.has_trait(trait):
        sim_info.remove_trait(trait)


def is_stan(sim_info):
    return _has_trait(sim_info, data.STAN_TRAIT)


def group_of(sim_info):
    for group in data.GROUPS:
        if _has_trait(sim_info, group['trait']):
            return group
    return None


def bias_of(sim_info, group=None):
    group = group or group_of(sim_info)
    if group is None:
        return None
    for index, member in enumerate(group['members']):
        if _has_trait(sim_info, data.BIAS_TRAITS[index]):
            return member
    return None


def set_bias(sim_info, index):
    for i, trait_id in enumerate(data.BIAS_TRAITS):
        _set_trait(sim_info, trait_id, i == index)


def set_group(sim_info, group):
    """Pass None to leave the fandom."""
    current = group_of(sim_info)
    if current is not None and group is not None and current['trait'] == group['trait']:
        return
    for other in data.GROUPS:
        if group is None or other['trait'] != group['trait']:
            _set_trait(sim_info, other['trait'], False)
    set_bias(sim_info, None)
    if group is not None:
        _set_trait(sim_info, group['trait'], True)


def fan_label(group):
    if group['fandom']:
        return '{} ({} fan)'.format(group['fandom'], group['name'])
    return '{} fan'.format(group['name'])


def favourite_text(sim_info):
    group = group_of(sim_info)
    if group is None:
        return 'no favourite group yet'
    bias = bias_of(sim_info, group)
    return '{}, bias: {}'.format(group['name'], bias) if bias else group['name']


def give_buff(sim_info, buff_name, reason):
    buff = tuning(Types.BUFF, data.BUFFS[buff_name])
    if buff is None:
        missing('moodlets')
        return
    sim_info.add_buff_from_op(buff, buff_reason=raw('({})'.format(reason)))


def ensure_npc_fandom(sim_info):
    """Give a Sim the player does not control a random favourite the first time it matters."""
    if group_of(sim_info) is not None or sim_info.is_selectable:
        return
    if is_stan(sim_info) or random.random() < NPC_FAN_CHANCE:
        group = random.choice(data.GROUPS)
        set_group(sim_info, group)
        if group['members']:
            set_bias(sim_info, random.randrange(len(group['members'])))


@guarded
def do_solo(sim_info, activity):
    group = group_of(sim_info)
    if group is None:
        return
    bias = bias_of(sim_info, group) or group['name']
    reason = {
        'streaming': 'From streaming {} on repeat'.format(group['name']),
        'fanchant': 'From nailing the {} fan chant'.format(group['name']),
        'photocards': 'From admiring {} photocards'.format(bias),
    }[activity]
    give_buff(sim_info, activity, reason)
    if is_stan(sim_info):
        give_buff(sim_info, 'stan_pride', 'From being a true {}'.format(fan_label(group)))


@guarded
def do_gush(actor, target):
    group = group_of(actor)
    if group is None:
        return
    give_buff(actor, 'gush', 'From gushing about {}'.format(bias_of(actor, group) or group['name']))
    ensure_npc_fandom(target)
    other = group_of(target)
    if other is not None and other['trait'] == group['trait']:
        for sim_info in (actor, target):
            give_buff(sim_info, 'same_fandom', 'From meeting a fellow {}'.format(fan_label(group)))


@guarded
def do_debate(actor, target):
    ensure_npc_fandom(target)
    mine, theirs = group_of(actor), group_of(target)
    if mine is None or theirs is None:
        return
    if mine['trait'] == theirs['trait']:
        for sim_info in (actor, target):
            give_buff(sim_info, 'same_fandom', 'From agreeing that {} is the best'.format(mine['name']))
        return
    stans = is_stan(actor) or is_stan(target)
    war = random.random() < (STAN_FAN_WAR_CHANCE if stans else FAN_WAR_CHANCE)
    buff = 'fan_war' if war else 'debate'
    reason = 'From {} vs. {}'.format(mine['name'], theirs['name'])
    for sim_info in (actor, target):
        give_buff(sim_info, buff, reason)


@guarded
def do_ask(actor, target):
    from kpop_fandom.ui import notify
    ensure_npc_fandom(target)
    group = group_of(target)
    if group is None:
        text = '{} does not follow any K-pop group. Yet.'.format(target.first_name)
    else:
        text = '{} is a {}. Favourite: {}.'.format(
            target.first_name, fan_label(group), favourite_text(target))
    notify(target, 'K-pop Fandom', text)
    mine = group_of(actor)
    if group is not None and mine is not None and mine['trait'] == group['trait']:
        for sim_info in (actor, target):
            give_buff(sim_info, 'same_fandom', 'From meeting a fellow {}'.format(fan_label(group)))


@guarded
def comeback(household, forced=False):
    """Announce a comeback for one group that somebody in the household follows."""
    from kpop_fandom.ui import notify
    if household is None:
        return False
    fans = [(s, group_of(s)) for s in household.sim_info_gen()]
    fans = [(s, g) for s, g in fans if g is not None]
    if not fans or (not forced and random.random() >= data.COMEBACK_CHANCE):
        return False
    group = random.choice(fans)[1]
    excited = [s for s, g in fans if g['trait'] == group['trait']]
    for sim_info in excited:
        give_buff(sim_info, 'comeback', 'From the {} comeback'.format(group['name']))
    notify(excited[0], 'Comeback Alert!', '{} just announced a comeback! {} cannot keep calm.'.format(
        group['name'], ' and '.join(s.first_name for s in excited)))
    return True
