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
    def __init__(self, state: State, job: 'Job', tick: Callable[['Job'], bool]):
        self._job = job
        self._tick = tick
        self._state = state
    
    def __call__(self):
        if not self._tick(self._job):
            return
        self._state.jobs.delete_job(self._job)

class Job:
    def __init__(
            self, 
            state: State,
            type: JobType, 
            target_item: MapItemBase,
            loc: Coords, 
            tick: Callable[['Job'], bool] | JobTick, 
        ):
        self.state = state
        self.type = type
        self.target_item = target_item
        self.loc = loc
        if isinstance(tick, JobTick):
            self.tick = tick
        else:
            self.tick = JobTick(state, self, tick)

    def _repr(self): 
        return "{}~{}".format(self.type, str(self.target_item.get_id()))
    
    def __repr__(self):
        return self._repr()

    def __hash__(self):
        return hash(self._repr())
    
    def __eq__(self, other):
        return hash(self) == hash(other)

    def set_completed(self):
        self.completed = True

class JobWithMetadata(Job):
    def __init__(self, job: Job, villager: Villager | None):
        super().__init__(job.state, job.type, job.target_item, job.loc, job.tick)  
        self.villager: Villager | None = villager
