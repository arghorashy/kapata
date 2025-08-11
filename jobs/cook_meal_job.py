# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

from typing import TYPE_CHECKING

from map_items.fire import Fire, FireStatus
from map_items.villager import Villager
from resource_storage import ResourceStorage, ResourceType
from state_selectors.map_item_selectors import get_map_items_by_type
from utils import nonethrows

from .job import JobBase, JobPriority


class CookMealJob(JobBase):
    def __init__(self, **kwargs):
        super().__init__(
            total_duration_mins=15,
            priority=JobPriority.COOKING,
            exclude_target_from_hash=True,
            **kwargs,
        )
        self._progress = 0
        self._food: ResourceStorage = ResourceStorage()

    def update_job_for_assignment(self, villager: Villager):
        fires = list(get_map_items_by_type(self._state, Fire).values())
        fires = list(
            filter(lambda fire: fire.get_status() == FireStatus.BURNING, fires)
        )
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
        assert isinstance(fire, Fire)
        if not fire.is_adjacent_or_closer(villager.get_loc()):
            villager.walk_towards(fire.get_loc())
            return
        if self._food.get_amount(ResourceType.FISH) < 1:
            self._food.take_from(storage, ResourceType.FISH, 1)
        self._progress += self.get_percent_progress_per_tick()
        if self._progress < 100:
            return
        storage.increment_resource(ResourceType.SIMPLE_MEAL, 1)
        self.remove()

    def get_job_name(self) -> str:
        return "Cooking"
