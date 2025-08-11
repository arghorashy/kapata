from typing import TYPE_CHECKING

from jobs.shear_sheep_job import ShearSheepJob
from map_items.sheep import Sheep
from resource_storage import ResourceType
from state_selectors.map_item_selectors import get_map_items_by_type

if TYPE_CHECKING:
    from world_state import State

from .manager_base import ManagerBase


class SheepManager(ManagerBase):
    def __init__(self, state: "State"):
        self._state = state

    def manage(self) -> None:
        """Plan and create sheep-related jobs (like shearing)"""
        self._maybe_shear_sheep()

    def _maybe_shear_sheep(self) -> None:
        """Create shearing jobs if we have sheep and need wool"""
        sheep = get_map_items_by_type(self._state, Sheep)
        wool = self._state.storage.get_amount(ResourceType.WOOL)

        # Shear sheep if we have them and need wool
        if len(sheep) > 0 and wool < 10:
            self._add_shearing_jobs(sheep)

    def _add_shearing_jobs(self, sheep: dict[int, Sheep]) -> None:
        """Add shearing jobs to the job system"""
        # Find sheep that are ready to be sheared (wool > 90)
        for sheep_id, sheep_obj in sheep.items():
            if sheep_obj.get_wool() > 90:
                self._state.jobs.add_job(
                    ShearSheepJob(state=self._state, target_item=sheep_obj)
                )

    def _count_shearing_jobs(self) -> int:
        """Count existing shearing jobs"""
        jobs = self._state.jobs.get_jobs()
        return len([job for job in jobs if isinstance(job, ShearSheepJob)])

    def get_sheep_count(self) -> int:
        """Get the total number of sheep"""
        sheep = get_map_items_by_type(self._state, Sheep)
        return len(sheep)
