from fire import Fire, FireStatus
from job import JobBase, JobPriority
from utils import are_coords_equal, nonethrows


class BuildFireJob(JobBase):
    def __init__(self, **kwargs):
        super().__init__(priority=JobPriority.HI, **kwargs)
        
    def tick(self):
        villager = nonethrows(self._villager)
        fire = nonethrows(self._target_item)
        assert(isinstance(fire, Fire))
        villager.walk_towards(fire.get_loc())
        if not are_coords_equal(villager.get_loc(), fire.get_loc()):
            return
        fire.build()
        if not fire.get_status() == FireStatus.BUILDING:
            BuildFireJob.get_job_ledger_api().remove_job(self)
        
    def get_job_name(self) -> str:
        return "Building Fire"