# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from types import MethodType
from typing import Callable
from map_item_base import MapItemBase
from utils import Coords
from villager import Villager
from world_types import JobType

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State

class JobTick:
    def __init__(self, state: State, job: 'Job', tick: Callable[[], bool]):
        self._job = job
        self._tick = tick
        self._state = state
    
    def __call__(self):
        if not self._tick():
            return
        self._state.jobs.delete_job(self._job)

class Job:
    def __init__(
            self, 
            state: State,
            type: JobType, 
            target_item: MapItemBase,
            tick: Callable[[], bool] | JobTick, 
            villager: Villager | None = None,
        ):
        self.state = state
        self.type = type
        self.target_item = target_item
        if isinstance(tick, JobTick):
            self.tick = tick
        else:
            self.tick = JobTick(state, self, tick)
        self.villager: Villager | None = villager            

    def _repr(self): 
        return "{}~{}".format(self.type, str(self.target_item.get_id()))
    
    def __repr__(self):
        return self._repr()

    def __hash__(self):
        return hash(self._repr())
    
    def __eq__(self, other):
        return hash(self) == hash(other)
