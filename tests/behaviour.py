"""Runs the built KpopFandom.ts4script in the game's Python 3.7 against small stand-ins for EA's modules.

Stand-in signatures follow the installed game. This checks the mod's own logic, not the game's UI or animations.
"""
import sys, types, traceback, random
sys.path.insert(0, sys.argv[1])

def module(name, **attrs):
    m = types.ModuleType(name); m.__dict__.update(attrs); sys.modules[name] = m
    if '.' in name:
        parent, _, leaf = name.rpartition('.')
        if parent not in sys.modules: module(parent)
        setattr(sys.modules[parent], leaf, m)
    return m

class Types: OBJECT, SNIPPET, TRAIT, BUFF, INTERACTION = 'object', 'snippet', 'trait', 'buff', 'interaction'
class Key:
    def __init__(self, type, instance, group=0): self.type, self.instance, self.group = type, instance, group
class InstanceManager:
    def __init__(self, TYPE): self.TYPE, self.items = TYPE, {}
    def get(self, i, pack_safe=False): return self.items.get(i)
    def load_data_into_class_instances(self, packs_to_load=None): return 'loaded'
class Zone:
    def on_loading_screen_animation_finished(self): return 'zone'
managers = {t: InstanceManager(t) for t in ('object', 'snippet', 'trait', 'buff', 'interaction')}
class Loc:
    @classmethod
    def get_raw_text(cls, text): assert isinstance(text, str); return text
class TestResult:
    def __init__(self, result, *a): self.result = result
    def __bool__(self): return self.result
TestResult.TRUE = TestResult(True)
class Base:
    def __init__(self, sim=None, target=None): self.sim, self.target = sim, target
    @classmethod
    def _test(cls, target, context, **kwargs): return TestResult.TRUE
    def perform_gen(self, timeline):
        yield 'animating'
        return True
shown, alarms_set, printed = [], [], []
class Dialog:
    def __init__(self, owner, resolver=None, title=None, text=None, picker_type=None):
        self.owner, self.title, self.text, self.rows, self.accepted, self.listener = owner, title(), text(), [], True, None
    def add_row(self, row): self.rows.append(row)
    def add_listener(self, f): self.listener = f
    def show_dialog(self, **kw): shown.append(self)
    def get_result_tags(self): return [self.rows[self.choice].tag]
    class TunableFactory:
        def default(self, *a, **k): return Dialog(*a, **k)
    class UiObjectPickerObjectPickerType: OBJECT = 1
class Row:
    def __init__(self, option_id=None, tag=None, icon=None, name=None, row_description=None): self.tag, self.name = tag, name
household = [None]
def Command(name, command_type=None):
    def deco(f): commands[name] = f; return f
    return deco
commands = {}
module('services', get_instance_manager=managers.__getitem__, active_household=lambda: household[0])
module('sims4.resources', Types=Types, Key=Key)
module('sims4.localization', LocalizationHelperTuning=Loc)
module('sims4.commands', Command=Command, CommandType=types.SimpleNamespace(Live=1), CheatOutput=lambda c: printed.append)
module('sims4.tuning.instance_manager', InstanceManager=InstanceManager)
module('ui.ui_dialog_notification', UiDialogNotification=Dialog)
module('ui.ui_dialog_picker', UiObjectPicker=Dialog, ObjectPickerRow=Row)
module('event_testing.results', TestResult=TestResult)
module('interactions.base.immediate_interaction', ImmediateSuperInteraction=type('ISI', (Base,), {}))
module('interactions.social.social_mixer_interaction', SocialMixerInteraction=type('SMI', (Base,), {}))
module('alarms', add_alarm=lambda *a, **k: alarms_set.append((a, k)) or object(), cancel_alarm=lambda h: None)
module('date_and_time', create_time_span=lambda days=0, hours=0, minutes=0: hours)
module('zone', Zone=Zone)

from kpop_fandom import data, fandom, interactions, log, main, ui
errors = []; log.write = fandom.write = errors.append

class SimInfo:
    is_human, is_toddler_or_younger = True, False
    def __init__(self, name, selectable=True): self.first_name, self.is_selectable, self.traits, self.buffs = name, selectable, set(), []
    def has_trait(self, t): return t in self.traits
    def add_trait(self, t): self.traits.add(t)
    def remove_trait(self, t): self.traits.remove(t)
    def add_buff_from_op(self, buff_type, buff_reason=None, buff_source=None): self.buffs.append((buff_type, buff_reason))
class Sim:
    is_sim = True
    def __init__(self, *a): self.sim_info = SimInfo(*a)
class Household:
    def __init__(self, *s): self.s = s
    def sim_info_gen(self): yield from self.s
def install():
    for g in data.GROUPS: managers['trait'].items[g['trait']] = g['name']
    for i in data.BIAS_TRAITS + [data.STAN_TRAIT]: managers['trait'].items[i] = i
    for k, i in data.BUFFS.items(): managers['buff'].items[i] = k
    for i in data.SELF_INTERACTIONS + data.SOCIAL_INTERACTIONS: managers['interaction'].items[i] = 'aff%d' % i
install()
G = {g['name']: g for g in data.GROUPS}
def names(s): return [b for b, _ in s.buffs]
def run(gen):
    try:
        while True: next(gen)
    except StopIteration as e: return e.value
def ctx(sim): return types.SimpleNamespace(sim=sim)

def test_python_is_the_games(): assert sys.version_info[:3] == (3, 7, 0), sys.version
def test_injection_adds_once_and_keeps_originals():
    sim = types.SimpleNamespace(_super_affordances=('ea',)); mix = types.SimpleNamespace(value=('ea',))
    managers['object'].items[data.SIM_OBJECT] = sim; managers['snippet'].items[data.FRIENDLY_MIXERS] = mix
    for _ in range(2):
        for m in managers.values(): assert m.load_data_into_class_instances(None) == 'loaded'
    assert len(sim._super_affordances) == 7 and sim._super_affordances[0] == 'ea'
    assert len(mix.value) == 4 and mix.value[0] == 'ea'
def test_only_one_favourite_and_bias_resets():
    s = SimInfo('A'); fandom.set_group(s, G['BTS']); fandom.set_bias(s, 6)
    assert fandom.favourite_text(s) == 'BTS, bias: Jung Kook'
    fandom.set_group(s, G['BTS']); assert fandom.bias_of(s) == 'Jung Kook'
    fandom.set_group(s, G['TWICE']); assert fandom.favourite_text(s) == 'TWICE' and len(s.traits) == 1
    fandom.set_group(s, None); assert not s.traits
def test_every_group_and_bias_can_be_chosen():
    for g in data.GROUPS:
        s = SimInfo('A'); fandom.set_group(s, g); assert fandom.group_of(s) is g
        for i, m in enumerate(g['members']): fandom.set_bias(s, i); assert fandom.bias_of(s) == m
def test_picker_flow_and_cancel():
    s = SimInfo('A'); shown.clear(); ui.pick_group(s); d = shown[-1]
    assert len(d.rows) == len(data.GROUPS)
    d.choice = [r.name for r in d.rows].index('BLACKPINK'); d.listener(d)
    assert names(s) == ['new_fan'] and len(shown) == 2
    b = shown[-1]; b.choice = 3; b.listener(b); assert fandom.bias_of(s) == 'Lisa'
    ui.pick_group(s); shown[-1].accepted = False; shown[-1].listener(shown[-1]); assert fandom.bias_of(s) == 'Lisa'
def test_soloist_skips_bias_picker():
    s = SimInfo('A'); shown.clear(); ui.pick_group(s); d = shown[-1]
    d.choice = [r.name for r in d.rows].index('IU'); d.listener(d); assert len(shown) == 1
def test_solo_activities_and_stan():
    s = SimInfo('A'); fandom.do_solo(s, 'streaming'); assert not s.buffs
    fandom.set_group(s, G['BTS'])
    for a in ('streaming', 'fanchant', 'photocards'): fandom.do_solo(s, a)
    assert names(s) == ['streaming', 'fanchant', 'photocards']
    s.add_trait(data.STAN_TRAIT); fandom.do_solo(s, 'streaming'); assert names(s)[-1] == 'stan_pride'
def test_debate_outcomes():
    seen = set()
    for seed in range(60):
        random.seed(seed); a, b = SimInfo('A'), SimInfo('B')
        fandom.set_group(a, G['BTS']); fandom.set_group(b, G['EXO']); fandom.do_debate(a, b)
        assert names(a) == names(b) and len(a.buffs) == 1; seen.update(names(a))
    assert seen == {'fan_war', 'debate'}
    fandom.set_group(b, G['BTS']); fandom.do_debate(a, b); assert names(a)[-1] == 'same_fandom'
def test_npcs_get_a_fandom_but_player_sims_do_not():
    mine = SimInfo('A'); fandom.ensure_npc_fandom(mine); assert not mine.traits
    fans = 0
    for seed in range(200):
        random.seed(seed); n = SimInfo('N', False); fandom.ensure_npc_fandom(n); fans += fandom.group_of(n) is not None
    assert 120 < fans < 180, fans
def test_interactions_end_to_end():
    a, b = Sim('A'), Sim('B'); I = interactions
    assert I.KpopPickGroup._test(a, ctx(a)) and not I.KpopPickGroup._test(b, ctx(a)) and not I.KpopStream._test(a, ctx(a))
    assert not I.KpopGush._test(b, ctx(a)) and I.KpopAsk._test(b, ctx(a)) and not I.KpopAsk._test(b, ctx(None))
    fandom.set_group(a.sim_info, G['BTS']); fandom.set_group(b.sim_info, G['BTS'])
    assert I.KpopStream._test(a, ctx(a)) and I.KpopPickBias._test(a, ctx(a)) and I.KpopGush._test(b, ctx(a))
    assert run(I.KpopStream(a)._run_interaction_gen(None)) is True and names(a.sim_info) == ['streaming']
    assert run(I.KpopGush(a, b).perform_gen(None)) is True and names(b.sim_info) == ['same_fandom']
    shown.clear(); run(I.KpopAsk(a, b).perform_gen(None)); assert 'ARMY' in shown[-1].text
    run(I.KpopLeave(a)._run_interaction_gen(None)); assert fandom.group_of(a.sim_info) is None
    a.sim_info.is_toddler_or_younger = True; assert not I.KpopPickGroup._test(a, ctx(a))
    b.sim_info.is_human = False; assert not I.KpopPickGroup._test(b, ctx(b))
def test_comebacks_and_cheats():
    a, b = SimInfo('A'), SimInfo('B'); household[0] = Household(a, b); printed.clear()
    commands['kpop.comeback'](_connection=1); assert 'Nobody' in printed[-1]
    fandom.set_group(a, G['aespa']); commands['kpop.comeback'](_connection=1); assert names(a) == ['comeback'] and not b.buffs
    commands['kpop.status'](_connection=1); assert 'A: aespa' in printed
    alarms_set.clear(); assert Zone().on_loading_screen_animation_finished() == 'zone'
    args, kw = alarms_set[-1]; assert args[1] == 24 and kw['repeating']
    for seed in range(100): random.seed(seed); args[2](None)
    assert 20 < len(a.buffs) < 55, len(a.buffs)
    household[0] = None; args[2](None)
def test_missing_package_is_logged_once_not_raised():
    saved = {t: dict(managers[t].items) for t in ('trait', 'buff')}
    s = SimInfo('A'); errors.clear()
    try:
        for t in saved: managers[t].items.clear()
        for _ in range(2): fandom.set_group(s, G['BTS']); fandom.give_buff(s, 'gush', 'x')
        assert len(errors) == 2 and not s.traits, errors
    finally:
        for t in saved: managers[t].items.update(saved[t])
        errors.clear()

failed = 0
for n, f in sorted((n, f) for n, f in globals().items() if n.startswith('test_')):
    try:
        f(); assert not errors, errors
        print('PASS', n)
    except Exception:
        failed += 1; errors.clear(); print('FAIL', n); traceback.print_exc(file=sys.stdout)
print('%d failed' % failed)
if failed: raise SystemExit(1)
