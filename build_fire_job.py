# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from fire import Fire, FireStatus
from job import JobBase
from utils import are_coords_equal, nonethrows

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class BuildFireJob(JobBase):
    def tick(self):
        villager = nonethrows(self._villager)
        fire = nonethrows(self._target_item)
        assert(isinstance(fire, Fire))
        villager.walk_towards(fire.get_loc())
        if not are_coords_equal(villager.get_loc(), fire.get_loc()):
            return
        villager.thirst -= 3
        fire.build()
        if not fire.get_status() == FireStatus.BUILDING:
            BuildFireJob.get_job_ledger_api().remove_job(self)
        