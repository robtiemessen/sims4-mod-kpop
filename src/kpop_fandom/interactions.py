"""Interaction classes named by the tuning in KpopFandom.package."""
from event_testing.results import TestResult
from interactions.base.immediate_interaction import ImmediateSuperInteraction
from interactions.social.social_mixer_interaction import SocialMixerInteraction

from kpop_fandom import fandom, ui


def _fan_test(sim, needs_fan, needs_members=False):
    if sim is None:
        return TestResult(False, 'No Sim')
    sim_info = fandom.sim_info_of(sim)
    if not sim_info.is_human:
        return TestResult(False, 'Humans only')
    group = fandom.group_of(sim_info)
    if needs_fan and group is None:
        return TestResult(False, 'Not a K-pop fan')
    if needs_members and not group['members']:
        return TestResult(False, 'No members to choose from')
    return None


class _KpopSelf(ImmediateSuperInteraction):
    NEEDS_FAN = True
    NEEDS_MEMBERS = False

    @classmethod
    def _test(cls, target, context, **kwargs):
        if target is None or target is not context.sim:
            return TestResult(False, 'Only on yourself')
        if fandom.sim_info_of(target).is_toddler_or_younger:
            return TestResult(False, 'Too young')
        failed = _fan_test(target, cls.NEEDS_FAN, cls.NEEDS_MEMBERS)
        if failed is not None:
            return failed
        return super()._test(target, context, **kwargs)

    def _run_interaction_gen(self, timeline):
        self.act(self.sim.sim_info)
        return True
        yield

    def act(self, sim_info):
        raise NotImplementedError


class KpopPickGroup(_KpopSelf):
    NEEDS_FAN = False

    def act(self, sim_info):
        ui.pick_group(sim_info)


class KpopPickBias(_KpopSelf):
    NEEDS_MEMBERS = True

    def act(self, sim_info):
        ui.pick_bias(sim_info)


class KpopLeave(_KpopSelf):
    def act(self, sim_info):
        fandom.set_group(sim_info, None)


class KpopStream(_KpopSelf):
    def act(self, sim_info):
        fandom.do_solo(sim_info, 'streaming')


class KpopFanChant(_KpopSelf):
    def act(self, sim_info):
        fandom.do_solo(sim_info, 'fanchant')


class KpopPhotocards(_KpopSelf):
    def act(self, sim_info):
        fandom.do_solo(sim_info, 'photocards')


class _KpopSocial(SocialMixerInteraction):
    NEEDS_FAN = True

    @classmethod
    def _test(cls, target, context, **kwargs):
        failed = _fan_test(context.sim, cls.NEEDS_FAN)
        if failed is not None:
            return failed
        return super()._test(target, context, **kwargs)

    def perform_gen(self, timeline):
        result = yield from super().perform_gen(timeline)
        target = self.target
        if result and target is not None and getattr(target, 'is_sim', False):
            self.after(self.sim.sim_info, target.sim_info)
        return result

    def after(self, actor, target):
        raise NotImplementedError


class KpopGush(_KpopSocial):
    def after(self, actor, target):
        fandom.do_gush(actor, target)


class KpopDebate(_KpopSocial):
    def after(self, actor, target):
        fandom.do_debate(actor, target)


class KpopAsk(_KpopSocial):
    NEEDS_FAN = False

    def after(self, actor, target):
        fandom.do_ask(actor, target)
