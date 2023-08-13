# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from sheep import Sheep
from job import JobBase, JobPriority
from utils import are_coords_adjacent, nonethrows

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class ShearSheepJob(JobBase):
    def __init__(self, **kwargs):
        super().__init__(priority=JobPriority.LO, **kwargs)

    def tick(self):
        villager = nonethrows(self._villager)
        sheep = nonethrows(self._target_item)
        assert(isinstance(sheep, Sheep))
        if not are_coords_adjacent(villager.get_loc(), sheep.get_loc()):
            villager.walk_towards(sheep.get_loc())
            return
        sheep.sheer()
        if sheep.get_wool() == 0:
            ShearSheepJob.get_job_ledger_api().remove_job(self)

    def get_job_name(self) -> str:
        return "Shearing Sheep"
        