from fire import Fire, FireStatus
from job import JobBase, JobPriority
from position_selectors import get_closest_water_position
from resource_storage import ResourceType
from utils import are_coords_adjacent, calc_success_by_percentage, nonethrows


class FishingJob(JobBase):
    def __init__(self, **kwargs):
        super().__init__(priority=JobPriority.HI, **kwargs)

    def tick(self):
        storage = self._state.storage
        villager = nonethrows(self._villager)
        villager_loc = villager.get_loc()
        water_pos = get_closest_water_position(self._state, villager_loc)
        if are_coords_adjacent(villager_loc, water_pos):
            if calc_success_by_percentage(0.1):
                storage.increment_resource(ResourceType.FISH, 1)
                FishingJob.get_job_ledger_api().remove_job(self)
        villager.walk_towards(water_pos)


    def get_job_name(self) -> str:
        return "Fishing"
            
        