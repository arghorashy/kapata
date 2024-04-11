# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from map_items.creature import Creature
from utils import CharMap, nonethrows

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from jobs.job import JobBase


class Villager(Creature):
    def __init__(self, state, x, y, **kwargs):
        super().__init__(state, x, y, **kwargs)


    def is_idle(self) -> bool:
        return self._state.jobs.is_idle(self)

    def unassign_job(self) -> None:
        self._state.jobs.unassign_job_by_villager(self)

    def get_nullable_job(self) -> JobBase | None:
        jobs = self._state.jobs
        return jobs.get_job_by_villager(self)

    def get_job(self) -> JobBase:
        return nonethrows(self.get_nullable_job())

    def get_shortname(self) -> str:
        return "V{}".format(str(self.get_id()))

    def _vibe(self, busy: bool):
        if busy:
            return

        job = self.get_nullable_job()
        if job is not None:
            self._log_activity(job.get_job_name().lower())
            job.tick()
        else:
            self._log_activity('idle')
            self._random_walk()

    def render(self) -> CharMap:
        return [
            ['X']
        ]

    def _on_sleep(self) -> None:
        super()._on_sleep()
        self.unassign_job()
