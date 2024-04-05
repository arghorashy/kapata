# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from map_items.house import BuildingStatus, House
from utils import nonethrows
from .job import JobBase, JobPriority
from world_clock import MINS_IN_MONTH

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class BuildJob(JobBase):
    def __init__(self, **kwargs): 
        super().__init__(
            total_duration_mins=MINS_IN_MONTH,
            priority=JobPriority.CONSTRUCTING, 
            exclude_target_from_hash=True, 
            **kwargs,
        )

    def tick(self):
        villager = nonethrows(self._villager)
        building = nonethrows(self._target_item)
        assert(isinstance(building, House))
        if not building.is_adjacent_or_closer(villager.get_loc()):
            villager.walk_towards(building.get_loc())
            return
        progress = self.get_percent_progress_per_tick()
        if not building.can_build(progress):
            self.remove()
            return
        building.build(progress)
        if building.get_status() == BuildingStatus.BUILT:
            self.remove()
            
    def get_job_name(self) -> str:
        return "Building"
