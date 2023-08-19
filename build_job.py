# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from house import BuildingStatus, House
from utils import are_coords_equal, nonethrows
from job import JobBase

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class BuildJob(JobBase):

    def tick(self):
        villager = nonethrows(self._villager)
        building = nonethrows(self._target_item)
        assert(isinstance(building, House))
        villager.walk_towards(building.get_loc())
        if not are_coords_equal(villager.get_loc(), building.get_loc()):
            return
        if not building.can_build(0.5):
            BuildJob.get_job_ledger_api().remove_job(self)
        building.build(0.5)
        if building.get_status() == BuildingStatus.BUILT:
            BuildJob.get_job_ledger_api().remove_job(self)
            

    def get_job_name(self) -> str:
        return "Building"
