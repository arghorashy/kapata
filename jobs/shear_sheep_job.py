# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from map_items.sheep import Sheep
from .job import JobBase, JobPriority
from utils import nonethrows
from world_clock import MINS_IN_HOUR

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class ShearSheepJob(JobBase):
    def __init__(self, **kwargs):
        super().__init__(
            total_duration_mins=MINS_IN_HOUR,
            priority=JobPriority.ANIMAL_TENDING, 
            **kwargs,
        )

    def tick(self):
        villager = nonethrows(self._villager)
        sheep = nonethrows(self._target_item)
        assert(isinstance(sheep, Sheep))
        if not sheep.is_adjacent_or_closer(villager.get_loc()):
            villager.walk_towards(sheep.get_loc())
            return
        sheep.sheer(self.get_percent_progress_per_tick())
        if sheep.get_wool() == 0:
            self.remove()

    def get_job_name(self) -> str:
        return "Shearing Sheep"
        