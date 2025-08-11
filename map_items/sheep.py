# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

from custom_logging import debug_log
from invocation_skipper import InvocationSkipper
from map_items.creature import Creature
from resource_storage import ResourceType
from utils import CharMap, calc_success_by_percentage


class Sheep(Creature):
    def __init__(self, state, x, y, **kwargs):
        super().__init__(state, x, y, **kwargs)

        self._wool = 100
        self._sheering_progress = 0

        # Sheep should move slowly
        self._random_walk = InvocationSkipper(super()._random_walk, 5)

    def get_shortname(self) -> str:
        return "S{}".format(str(self.get_id()))

    def _vibe(self, _busy: bool):
        jobs = self._state.jobs.get_jobs_by_target(self)
        for job in jobs:
            villager = job.get_assignee()
            if villager is None:
                continue
            if self.is_adjacent_or_closer(villager.get_loc()):
                self._log_activity("being shorn")
                return
        self._random_walk()
        if self._wool < 99:
            self._wool += 0.5
            self._log_activity("idle (growing)")
        else:
            self._log_activity("idle")

    def sheer(self, progress: float):
        if self._sheering_progress < 100:
            self._sheering_progress += progress
        else:
            storage = self._state.storage
            storage.increment_resource(ResourceType.WOOL, 10)
            self._sheering_progress = 0
            self._wool = 0

    def get_wool(self) -> int:
        return self._wool

    def get_info(self):
        info = super().get_info()
        details = []
        details.extend(
            [
                ("wool", str(round(self._wool, 1))),
                ("shearing progress", str(round(self._sheering_progress, 1))),
            ]
        )
        info.set_details(details)
        return info

    def render(self) -> CharMap:
        return [["S"]]
