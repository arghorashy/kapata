from house import House
from job import JobBase
from resource_storage import ResourceNames, ResourceType
from utils import are_coords_adjacent, nonethrows


# This is called HaulOnceJob, because the job will complete once a single haul
# is completed, even if max_qty is not reached. It will be up to the job's
# creator to recreate this job if more hauling is required.
class HaulOnceJob(JobBase):
    def __init__(self, resource: ResourceType, max_qty: int, **kwargs):
        self._resource = resource
        self._max_qty = max_qty
        super().__init__(**kwargs)
        
    def tick(self):
        storage = self._state.storage
        villager = nonethrows(self._villager)
        b = nonethrows(self._target_item)
        assert(isinstance(b, House))
        villager.walk_towards(b.get_loc())
        if not are_coords_adjacent(villager.get_loc(), b.get_loc()):
            return

        if storage.get_amount(self._resource) >= 10:
            storage.increment_resource(self._resource, -10)
            b.drop_off_matls(self._resource, 10)
        HaulOnceJob.get_job_ledger_api().remove_job(self)
        
    def get_job_name(self) -> str:
        return "Hauling " + ResourceNames[self._resource].capitalize()