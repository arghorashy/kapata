from typing import TYPE_CHECKING

from jobs.cook_meal_job import CookMealJob
from jobs.fishing_job import FishingJob
from map_items.villager import Villager
from resource_storage import ResourceType
from state_selectors.map_item_selectors import get_map_items_by_type

if TYPE_CHECKING:
    from world_state import State

from .manager_base import ManagerBase


class FoodManager(ManagerBase):
    def __init__(self, state: "State"):
        self._state = state

    def manage(self) -> None:
        """Plan and create food-related jobs (fishing and cooking)"""
        self._plan_fishing_jobs()
        self._plan_cooking_jobs()

    def _plan_fishing_jobs(self) -> None:
        """Create fishing jobs if we need more fish"""
        villagers = get_map_items_by_type(self._state, Villager)
        fish_needed = 2 * len(villagers)  # 2 fish per villager
        current_fish = self._state.storage.get_amount(ResourceType.FISH)

        if current_fish < fish_needed:
            self._add_fishing_jobs()

    def _plan_cooking_jobs(self) -> None:
        """Create cooking jobs if we have fish and need meals"""
        fish = self._state.storage.get_amount(ResourceType.FISH)
        meals = self._state.storage.get_amount(ResourceType.SIMPLE_MEAL)

        # Cook if we have fish and need meals
        if fish > 0 and meals < 5:
            self._add_cooking_jobs()

    def _add_fishing_jobs(self) -> None:
        """Add fishing jobs to the job system"""
        # Add up to 2 fishing jobs
        current_fishing_jobs = self._count_fishing_jobs()
        jobs_to_add = max(0, 2 - current_fishing_jobs)

        for _ in range(jobs_to_add):
            self._state.jobs.add_job(FishingJob(state=self._state))

    def _add_cooking_jobs(self) -> None:
        """Add cooking jobs to the job system"""
        # Add up to 2 cooking jobs
        current_cooking_jobs = self._count_cooking_jobs()
        jobs_to_add = max(0, 2 - current_cooking_jobs)

        for _ in range(jobs_to_add):
            self._state.jobs.add_job(CookMealJob(state=self._state))

    def _count_fishing_jobs(self) -> int:
        """Count existing fishing jobs"""
        jobs = self._state.jobs.get_jobs()
        return len([job for job in jobs if isinstance(job, FishingJob)])

    def _count_cooking_jobs(self) -> int:
        """Count existing cooking jobs"""
        jobs = self._state.jobs.get_jobs()
        return len([job for job in jobs if isinstance(job, CookMealJob)])
