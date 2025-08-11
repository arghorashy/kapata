# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

from typing import TYPE_CHECKING

from map_items.tree import Tree, TreeStatus
from map_items.villager import Villager
from state_selectors.tree_selectors import get_trees_without_cut_jobs
from utils import get_closest_map_item, nonethrows
from world_clock import MINS_IN_HOUR

from .job import JobBase, JobPriority

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class CutTreeJob(JobBase):
    def __init__(self, **kwargs):
        super().__init__(
            total_duration_mins=MINS_IN_HOUR * 4,
            priority=JobPriority.WOOD_CHOPPING,
            not_disposable=True,
            **kwargs,
        )

    def update_job_for_assignment(self, villager: Villager):
        super().update_job_for_assignment(villager)
        if self._target_item != None:
            return
        trees = get_trees_without_cut_jobs(self._state, TreeStatus.MATURE)
        if len(trees) > 0:
            closest_tree = get_closest_map_item(villager.get_loc(), list(trees))
            self._target_item = closest_tree
        else:
            self.remove()

    def tick(self):
        villager = nonethrows(self._villager)
        tree = nonethrows(self._target_item)
        assert isinstance(tree, Tree)
        if not tree.is_adjacent_or_closer(villager.get_loc()):
            villager.walk_towards(tree.get_loc())
            return
        done = tree.cut(self.get_percent_progress_per_tick())
        if done:
            self.remove()

    def get_job_name(self) -> str:
        return "Cutting Tree"
