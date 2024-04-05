from map_items.fire import Fire, FireStatus
from .job import JobBase, JobPriority
from utils import nonethrows


class BuildFireJob(JobBase):
    def __init__(self, **kwargs):
        super().__init__(
            total_duration_mins=15,
            priority=JobPriority.FIRE_TENDING, 
            **kwargs,
        )
        
    def tick(self):
        villager = nonethrows(self._villager)
        fire = nonethrows(self._target_item)
        assert(isinstance(fire, Fire))
        if not fire.is_adjacent_or_closer(villager.get_loc()):
            villager.walk_towards(fire.get_loc())
            return
        fire.build(self.get_percent_progress_per_tick())
        if not fire.get_status() == FireStatus.BUILDING:
            self.remove()
        
    def get_job_name(self) -> str:
        return "Building Fire"