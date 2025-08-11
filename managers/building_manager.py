from typing import TYPE_CHECKING

from job_mgmt.get_building_jobs import get_building_jobs
from map_items.house import House
from state_selectors.map_item_selectors import get_map_items_by_type

if TYPE_CHECKING:
    from world_state import State

from .manager_base import ManagerBase


class BuildingManager(ManagerBase):
    def __init__(self, state: "State"):
        self._state = state

    def manage(self) -> None:
        """Plan and create building-related jobs"""
        # Get all houses that need building
        houses = get_map_items_by_type(self._state, House)

        # Get building jobs for each house
        for house in houses.values():
            building_jobs = get_building_jobs(self._state, house)

            # Add any building jobs that are needed
            for job in building_jobs:
                self._state.jobs.add_job(job)

    def get_building_job_count(self) -> int:
        """Get the current number of building jobs"""
        jobs = self._state.jobs.get_jobs()
        # This would need to be updated based on what building job types exist
        # For now, return 0 as a placeholder
        return 0
