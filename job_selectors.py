# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from job import JobType
from map_item_selectors import get_map_items_by_type

from villager import Villager 

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State

def get_how_many_jobs_by_type(state: State, type: JobType) -> int:
    villagers = list(get_map_items_by_type(state, Villager).values())
    num = 0
    for villager in villagers:
        job = villager.get_nullable_job()   
        if job is not None and job['type'] == type:
            num += 1
    return num


