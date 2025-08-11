# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

from typing import TYPE_CHECKING

from map_items.tree import Tree, TreeStatus
from state_selectors.map_item_selectors import get_map_items_by_type

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


def get_trees_with_cut_jobs(state: State) -> set[Tree]:
    jobs = state.jobs.get_jobs()
    trees_with_cut_job = set()
    for job in jobs:
        if job.__class__.__name__ == "CutTreeJob" and job.get_target_item() is not None:
            trees_with_cut_job.add(job.get_target_item())
    return trees_with_cut_job


def get_trees_without_cut_jobs(
    state: State, maturity: TreeStatus | None = None
) -> set[Tree]:
    trees = set(get_map_items_by_type(state, Tree).values())
    if maturity is not None:
        trees = set(filter(lambda tree: tree._status == maturity, trees))
    trees_with_cut_jobs = get_trees_with_cut_jobs(state)
    return trees.difference(trees_with_cut_jobs)
