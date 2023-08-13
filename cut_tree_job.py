# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from tree import Tree, TreeStatus
from tree_selectors import get_trees_without_cut_jobs
from utils import are_coords_equal, get_closest_map_item, nonethrows
from villager import Villager
from job import JobBase, JobPriority

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class CutTreeJob(JobBase):
    def __init__(self, **kwargs):
        super().__init__(priority=JobPriority.MID, **kwargs)

    def update_job_for_assignment(self, villager: Villager):
        super().update_job_for_assignment(villager)
        if self._target_item != None:
            return
        trees = get_trees_without_cut_jobs(self._state)
        if len(trees) > 0:
            closest_tree = get_closest_map_item(villager.get_loc(), list(trees))
            self._target_item = closest_tree
        else:
            CutTreeJob.get_job_ledger_api().remove_job(self)

    def tick(self):
        villager = nonethrows(self._villager)
        tree = nonethrows(self._target_item)
        assert(isinstance(tree, Tree))
        villager.walk_towards(tree.get_loc())
        if not are_coords_equal(villager.get_loc(), tree.get_loc()):
            return
        tree.cut()
        if tree.get_status() == TreeStatus.NON_EXISTENT:
            CutTreeJob.get_job_ledger_api().remove_job(self)

    def get_job_name(self) -> str:
        return "Cutting Tree"
