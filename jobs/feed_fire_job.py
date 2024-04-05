# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from map_items.fire import Fire
from .job import JobBase, JobPriority
from utils import are_coords_equal, nonethrows

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class FeedFireJob(JobBase):
    def __init__(self, **kwargs):
        super().__init__(priority=JobPriority.FIRE_TENDING, **kwargs)

    def tick(self):
        villager = nonethrows(self._villager)
        fire = nonethrows(self._target_item)
        assert(isinstance(fire, Fire))
        if not fire.is_adjacent_or_closer(villager.get_loc()):
            villager.walk_towards(fire.get_loc())
            return
        fire.feed_fire()
        self.remove()

    def get_job_name(self) -> str:
        return "Feeding Fire"
        