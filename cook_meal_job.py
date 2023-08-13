# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from fire import Fire, FireStatus
from job import JobBase, JobPriority
from map_item_selectors import get_map_items_by_type
from resource_storage import ResourceStorage, ResourceType
from utils import are_coords_equal, nonethrows
from villager import Villager

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class CookMealJob(JobBase):
    def __init__(self, **kwargs): 
        super().__init__(
            priority=JobPriority.HI, 
            exclude_target_from_hash=True, 
            **kwargs,
        )
        self._complete = 0
        self._food: ResourceStorage = ResourceStorage()

    def update_job_for_assignment(self, villager: Villager):
        fires = list(get_map_items_by_type(self._state, Fire).values())
        fires = list(filter(lambda fire: fire.get_status() == FireStatus.BURNING, fires))
        if len(fires) < 1:
            CookMealJob.get_job_ledger_api().unassign_job_by_villager(villager)
            return
        self._target_item = fires[0]
        super().update_job_for_assignment(villager)

    def tick(self):
        villager = nonethrows(self._villager)
        storage = self._state.storage
        if storage.get_amount(ResourceType.FISH) < 1:
            CookMealJob.get_job_ledger_api().unassign_job_by_villager(villager)
            return
        fire = nonethrows(self._target_item)
        assert(isinstance(fire, Fire))
        villager.walk_towards(fire.get_loc())
        if not are_coords_equal(villager.get_loc(), fire.get_loc()):
            return
        if self._food.get_amount(ResourceType.FISH) < 1:
            self._food.take_from(storage, ResourceType.FISH, 1)
        self._complete += 10
        if self._complete < 100:
            return
        storage.increment_resource(ResourceType.SIMPLE_MEAL, 1)
        CookMealJob.get_job_ledger_api().remove_job(self)

    def get_job_name(self) -> str:
        return "Cooking"
        