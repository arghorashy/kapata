from typing import TYPE_CHECKING

from jobs.build_fire_job import BuildFireJob
from jobs.feed_fire_job import FeedFireJob
from map_items.fire import Fire, FireStatus
from resource_storage import ResourceType
from state_selectors.map_item_selectors import get_map_items_by_type

if TYPE_CHECKING:
    from world_state import State

from .manager_base import ManagerBase


class FireManager(ManagerBase):
    def __init__(self, state: "State"):
        self._state = state

    def manage(self) -> None:
        """Plan and manage all fire-related activities"""
        self._maybe_add_fire()
        self._maybe_build_fire()
        self._maybe_feed_fire()

    def _maybe_add_fire(self) -> None:
        """Create a new fire if we have wood and no fires"""
        wood = self._state.storage.get_amount(ResourceType.WOOD)
        fires = get_map_items_by_type(self._state, Fire)

        if wood > 5 and len(fires) == 0:
            Fire(self._state, 15, 15)

    def _maybe_build_fire(self) -> None:
        """Create build jobs for fires that are being built"""
        fires = get_map_items_by_type(self._state, Fire).values()

        for fire in fires:
            if fire.get_status() == FireStatus.BUILDING:
                self._state.jobs.add_job(
                    BuildFireJob(state=self._state, target_item=fire)
                )

    def _maybe_feed_fire(self) -> None:
        """Create feed jobs for fires that need wood"""
        fires = get_map_items_by_type(self._state, Fire).values()

        for fire in fires:
            if fire.can_be_fed_wood():
                self._state.jobs.add_job(
                    FeedFireJob(state=self._state, target_item=fire)
                )

    def get_burning_fires(self) -> list[Fire]:
        """Get all fires that are currently burning"""
        fires = get_map_items_by_type(self._state, Fire).values()
        return [fire for fire in fires if fire.get_status() == FireStatus.BURNING]

    def get_fire_count(self) -> int:
        """Get the total number of fires"""
        fires = get_map_items_by_type(self._state, Fire)
        return len(fires)
