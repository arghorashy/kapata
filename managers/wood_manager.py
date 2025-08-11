from typing import TYPE_CHECKING

from jobs.cut_tree_job import CutTreeJob
from map_items.tree import Tree, TreeStatus
from resource_storage import ResourceType
from state_selectors.tree_selectors import get_trees_without_cut_jobs

if TYPE_CHECKING:
    from world_state import State

from .manager_base import ManagerBase


class WoodManager(ManagerBase):
    def __init__(self, state: "State"):
        self._state = state

    def manage(self) -> None:
        """Plan and create wood-cutting jobs based on current needs"""
        wood = self._state.storage.get_amount(ResourceType.WOOD)

        # Don't create more jobs if we have plenty of wood
        if wood > 50:
            return

        # Count existing cut tree jobs
        current_jobs = self._count_cut_tree_jobs()
        jobs_needed = max(0, 2 - current_jobs)

        # Create new jobs if needed
        for _ in range(jobs_needed):
            self._state.jobs.add_job(CutTreeJob(state=self._state))

    def _count_cut_tree_jobs(self) -> int:
        """Count how many cut tree jobs currently exist"""
        jobs = self._state.jobs.get_jobs()
        return len([job for job in jobs if isinstance(job, CutTreeJob)])

    def get_available_trees(self, maturity: TreeStatus | None = None) -> set[Tree]:
        """Get trees that are available for cutting (no existing jobs)"""
        return get_trees_without_cut_jobs(self._state, maturity)
