"""Runs the built KpopStars.ts4script in the game's Python 3.7 with stand-ins for EA's modules (signatures as installed)."""
import sys, types, traceback
sys.path.insert(0, sys.argv[1])
def module(name, **attrs):
    m = types.ModuleType(name); m.__dict__.update(attrs); sys.modules[name] = m
    if '.' in name:
        parent, _, leaf = name.rpartition('.')
        if parent not in sys.modules: module(parent)
        setattr(sys.modules[parent], leaf, m)
NS = types.SimpleNamespace
class Types: OBJECT, INTERACTION, SNIPPET = 'object', 'interaction', 'snippet'
class Key:
    def __init__(self, type, instance, group=0): self.type, self.instance = type, instance
class InstanceManager:
    def __init__(self, TYPE): self.TYPE, self.items = TYPE, {}
    def get(self, i): return self.items.get(i)
    def load_data_into_class_instances(self, packs_to_load=None): return 'loaded'
managers = {t: InstanceManager(t) for t in ('object', 'interaction', 'snippet')}
class BodyType: HAT, HAIR, FACIAL_HAIR = 1, 2, 28
def outfit(shifts=True):
    n = 4
    return NS(parts=NS(ids=[10, 11, 12, 13]), body_types_list=NS(body_types=[1, 2, 28, 6]), part_shifts=NS(color_shift=[100, 101, 102, 103] if shifts else []),
              object_ids=NS(object_id=[0] * n), layer_ids=NS(layer_id=[]))
world, homes, shown, printed, commands = {}, [], [], [], {}
class SimInfo:
    def __init__(self, c): self.c, self.skin_tone, self.message, self.sent = c, None, NS(outfits=[outfit(), outfit(False)]), 0
    def save_outfits(self): return self.message
    def load_outfits(self, m): self.message = m
    def resend_outfits(self): self.sent += 1
class SimCreator:
    def __init__(self, gender=None, age=None, species=None, first_name='', last_name=''): self.__dict__.update(locals())
class SimSpawner:
    @classmethod
    def create_sim_infos(cls, sim_creators, household=None, creation_source='unknown'):
        assert 1 <= len(sim_creators) <= 8 and any(c.age == 'YA' for c in sim_creators)
        infos = [SimInfo(c) for c in sim_creators]
        for i in infos: world[i.c.first_name, i.c.last_name] = i
        home = NS(name='', played=False, infos=infos); home.set_played_household = lambda v: setattr(home, 'played', v)
        homes.append(home); return infos, home
class TestResult:
    TRUE = True
    def __init__(self, r, *a): self.r = r
    def __bool__(self): return self.r
class Base:
    def __init__(self, sim): self.sim = sim
    @classmethod
    def _test(cls, target, context, **kw): return True
class Dialog:
    def __init__(self, owner, title=None, text=None, picker_type=None): self.title, self.text, self.rows, self.accepted = title(), text(), [], True
    def add_row(self, r): self.rows.append(r)
    def add_listener(self, f): self.listener = f
    def show_dialog(self): shown.append(self)
    def get_result_tags(self): return [self.choice]
    def choose(self, name): self.choice = [r.name for r in self.rows].index(name); self.listener(self)
    class TunableFactory:
        def default(self, *a, **k): return Dialog(*a, **k)
    class UiObjectPickerObjectPickerType: OBJECT = 1
def Command(name, command_type=None): return lambda f: commands.setdefault(name, f)
module('services', get_instance_manager=managers.__getitem__, sim_info_manager=lambda: NS(get_sim_info_by_name=lambda a, b: world.get((a, b))))
module('protocolbuffers', Outfits_pb2=NS())
module('sims.outfits.outfit_enums', BodyType=BodyType)
module('sims.sim_info_types', Age=NS(TEEN='TEEN', YOUNGADULT='YA'), Gender=NS(MALE='M', FEMALE='F'), Species=NS(HUMAN='H'))
module('sims.sim_spawner', SimCreator=SimCreator, SimSpawner=SimSpawner)
module('sims4.resources', Types=Types, Key=Key); module('sims4.localization', LocalizationHelperTuning=NS(get_raw_text=str))
module('sims4.commands', Command=Command, CommandType=NS(Live=1), CheatOutput=lambda c: printed.append)
module('sims4.tuning.instance_manager', InstanceManager=InstanceManager)
module('ui.ui_dialog_notification', UiDialogNotification=Dialog)
module('ui.ui_dialog_picker', UiObjectPicker=Dialog, ObjectPickerRow=lambda **k: NS(**k))
module('event_testing.results', TestResult=TestResult)
module('interactions.base.immediate_interaction', ImmediateSuperInteraction=Base)
from kpop_stars import creation, data, interactions, log, main, ui
def explode(message): raise AssertionError(message)
log.write = main.write = explode
S = {(s['name'], s['last']): s for s in data.STARS}; G = {g['name']: g for g in data.GROUPS}
me = NS(sim_info='me')
def reset(): world.clear(); homes.clear(); shown.clear()

def test_injection():
    sim = NS(_super_affordances=('ea',)); managers['object'].items[data.SIM_OBJECT] = sim
    for i in data.INTERACTIONS: managers['interaction'].items[i] = i
    for _ in range(2):
        for m in managers.values(): assert m.load_data_into_class_instances(None) == 'loaded'
    assert sim._super_affordances == ('ea',) + tuple(data.INTERACTIONS)
def test_every_group_can_be_created_once():
    reset()
    for g in data.GROUPS: creation.create(g['name'], ui._members(g))
    assert len(world) == len(data.STARS) and all(h.played and h.name for h in homes)
    for (first, last), info in world.items():
        s = S[first, last]; assert info.skin_tone == s['skin'] and info.sent == 1
        assert info.c.gender == ('F' if s['female'] else 'M') and info.c.age == ('TEEN' if s['teen'] else 'YA')
        a, b = info.message.outfits
        assert a.parts.ids == [s['hair'], 13] and a.body_types_list.body_types == [2, 6]
        assert a.part_shifts.color_shift == [101, 103] and len(a.object_ids.object_id) == 2 and b.parts.ids == [s['hair'], 13]
    count = len(homes)
    for g in data.GROUPS: assert creation.create(g['name'], ui._members(g)) == ([], 0)
    assert len(homes) == count
def test_add_group_through_menus():
    reset(); assert interactions.KpopStarsAddGroup._test(me, NS(sim=me)) and not interactions.KpopStarsAddGroup._test(NS(), NS(sim=me))
    try: next(interactions.KpopStarsAddGroup(me)._run_interaction_gen(None))
    except StopIteration as e: assert e.value is True
    assert len(shown[0].rows) == len(data.GROUPS); shown[0].choose('SEVENTEEN')
    assert [h.name for h in homes] == ['SEVENTEEN 1', 'SEVENTEEN 2'] and '2 new households' in shown[-1].text
    ui.add_group('me'); shown[-1].choose('SEVENTEEN'); assert len(homes) == 2 and 'nobody new' in shown[-1].text
def test_add_one_star_and_teens():
    reset(); ui.add_star('me'); shown[-1].choose('BLACKPINK'); assert shown[-1].rows[3].icon.instance == S['Lisa', 'BLACKPINK']['portrait']
    shown[-1].choose('Lisa'); assert list(world) == [('Lisa', 'BLACKPINK')] and homes[0].name == 'Lisa'
    ui.add_group('me'); shown[-1].choose('BLACKPINK'); assert len(world) == 4 and len(homes) == 2
    ui.add_star('me'); shown[-1].choose('CORTIS'); shown[-1].choose('Keonho'); assert len(world) == 4 and 'teen' in shown[-1].text
def test_shared_member_is_one_sim():
    reset(); ui.add_group('me'); shown[-1].choose('NCT 127'); ui.add_group('me'); shown[-1].choose('NCT DREAM')
    assert len(world) == 12 and sum(k[0] == 'Haechan' for k in world) == 1
def test_cancel_and_cheat():
    reset(); ui.add_group('me'); shown[-1].accepted = False; shown[-1].choose('BTS'); assert not world
    commands['kpopstars.status'](_connection=1); assert '470 stars in 76 groups' in printed[-1]
failed = 0
for n, f in sorted((n, f) for n, f in globals().items() if n.startswith('test_')):
    try: f(); print('PASS', n)
    except Exception: failed += 1; print('FAIL', n); traceback.print_exc(file=sys.stdout)
print('%d failed' % failed)
if failed: raise SystemExit(1)
