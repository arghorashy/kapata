# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from map_items.creature import Creature
from resource_storage import ResourceType
from utils import CharMap


class Sheep(Creature):
    def __init__(self, state, x, y, **kwargs):
        super().__init__(state, x, y, **kwargs)

        self._wool = 100
        self._sheering_progress = 0

    def get_shortname(self) -> str:
        return "S{}".format(str(self.get_id()))

    def _vibe(self, _busy: bool):
        jobs = self._state.jobs
        if jobs.is_job_target(self):
            self._log_activity('waiting')
            # being targeted by job, so stop growing and stop moving
            return
        if self._wool < 99:
            self._wool += 0.5
        self._log_activity('idle')
        self._random_walk()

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

    def render(self) -> CharMap:
        return [
            ['S']
        ]
