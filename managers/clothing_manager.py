from typing import TYPE_CHECKING

from jobs.tailoring_job import TailoringJob
from map_items.villager import Villager
from resource_storage import ResourceType
from state_selectors.map_item_selectors import get_map_items_by_type

if TYPE_CHECKING:
    from world_state import State

from .manager_base import ManagerBase


class ClothingManager(ManagerBase):
    def __init__(self, state: "State"):
        self._state = state

    def manage(self) -> None:
        """Plan and create clothing production jobs"""
        self._maybe_make_clothes()

    def _maybe_make_clothes(self) -> None:
        """Create clothes-making jobs if we need more clothes"""
        villagers = get_map_items_by_type(self._state, Villager)
        current_clothes = self._state.storage.get_amount(ResourceType.CLOTHES)
        wool = self._state.storage.get_amount(ResourceType.WOOL)

        # Count villagers not wearing clothes
        villagers_without_clothes = sum(
            1 for v in villagers.values() if not v.is_wearing_clothes()
        )

        # Calculate total clothes needed:
        # - Each villager needs 1 set to wear
        # - Plus 2 spare sets per villager
        # - Minus current clothes in storage
        # - Minus clothes currently being worn
        clothes_being_worn = len(villagers) - villagers_without_clothes
        total_clothes_needed = len(villagers) + (
            2 * len(villagers)
        )  # 3 sets per villager
        clothes_needed = total_clothes_needed - current_clothes - clothes_being_worn

        # Only make clothes if we need them and have enough wool
        if clothes_needed > 0 and wool >= 3:
            self._add_tailoring_jobs(clothes_needed)

    def _add_tailoring_jobs(self, clothes_needed: int) -> None:
        """Add tailoring jobs to the job system"""
        # Add up to 2 tailoring jobs
        current_jobs = self._count_clothes_jobs()
        max_jobs = min(2, clothes_needed)  # Don't create more jobs than needed
        jobs_to_add = max(0, max_jobs - current_jobs)

        for _ in range(jobs_to_add):
            self._state.jobs.add_job(TailoringJob(state=self._state))

    def _count_clothes_jobs(self) -> int:
        """Count existing tailoring jobs"""
        jobs = self._state.jobs.get_jobs()
        return len([job for job in jobs if isinstance(job, TailoringJob)])

    def get_clothing_status(self) -> dict:
        """Get current clothing status for debugging"""
        villagers = get_map_items_by_type(self._state, Villager)
        current_clothes = self._state.storage.get_amount(ResourceType.CLOTHES)
        wool = self._state.storage.get_amount(ResourceType.WOOL)

        # Count villagers not wearing clothes
        villagers_without_clothes = sum(
            1 for v in villagers.values() if not v.is_wearing_clothes()
        )
        clothes_being_worn = len(villagers) - villagers_without_clothes

        return {
            "villagers": len(villagers),
            "current_clothes": current_clothes,
            "wool": wool,
            "clothes_being_worn": clothes_being_worn,
            "villagers_without_clothes": villagers_without_clothes,
            "total_clothes_needed": len(villagers)
            + (2 * len(villagers)),  # 3 sets per villager
            "clothes_needed": max(
                0,
                (len(villagers) + 2 * len(villagers))
                - current_clothes
                - clothes_being_worn,
            ),
        }
