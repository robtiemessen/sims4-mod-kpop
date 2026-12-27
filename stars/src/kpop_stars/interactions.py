"""Interaction classes named by the tuning in KpopStars.package."""
from event_testing.results import TestResult
from interactions.base.immediate_interaction import ImmediateSuperInteraction

from kpop_stars import ui


class _OnSelf(ImmediateSuperInteraction):
    @classmethod
    def _test(cls, target, context, **kwargs):
        if target is None or target is not context.sim:
            return TestResult(False, 'Only on yourself')
        return super()._test(target, context, **kwargs)

    def _run_interaction_gen(self, timeline):
        self.act(self.sim.sim_info)
        return True
        yield


class KpopStarsAddGroup(_OnSelf):
    def act(self, sim_info):
        ui.add_group(sim_info)


class KpopStarsAddStar(_OnSelf):
    def act(self, sim_info):
        ui.add_star(sim_info)
