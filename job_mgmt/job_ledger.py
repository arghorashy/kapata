# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING, Tuple
from typing import TypeAlias
from map_items.map_item_base import MapItemBase
from utils import nonethrows

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from map_items.villager import Villager
    from jobs.job import JobBase

class _JobLedger:
    def __init__(self):
        self.unassigned_jobs: set[JobBase] = set()
        self.assigned_jobs: dict[int, JobBase | None] = dict() # job by villager id

# This API is only for reading and for adding new jobs.
class _JobLedgerRestrictedAPI:
    def __init__(self, job_ledger: _JobLedger, api: _JobLedgerAPI):
        self._job_ledger = job_ledger
        self._api = api

    def delete_unassigned_jobs(self, *, only_disposable: bool = False):
        jobs = list(self.get_unassigned_jobs())
        if only_disposable:
            jobs = list(filter(lambda job: not job._not_disposable, jobs))
        for job in jobs:
            self._api.remove_job(job)

    def add_job(self, job: JobBase):
        if not self.has_job(job):
            self._job_ledger.unassigned_jobs.add(job)
    
    def get_jobs(self) -> list[JobBase]:
        output = []
        for job in self._job_ledger.unassigned_jobs:
            output.append(job)
        for id, job in self._job_ledger.assigned_jobs.items():
            if job is None:
                continue
            output.append(job)
        return output
    
    def has_job(self, job: JobBase) -> bool:
        job_unassigned = job in self._job_ledger.unassigned_jobs
        job_assigned = job in self._job_ledger.assigned_jobs.values()
        return job_unassigned or job_assigned
    
    def is_job_target(self, target: MapItemBase) -> bool:
        jobs = self.get_jobs_by_target(target)
        return len(jobs) > 0

    def get_jobs_by_target(self, target: MapItemBase) -> list[JobBase]:
        jobs = []
        for job in self._job_ledger.unassigned_jobs:
            if job.get_target_item() == target:
                jobs.append(job)
        for job in self._job_ledger.assigned_jobs.values():
            if job is not None and job.get_target_item() == target:
                jobs.append(job)
        return jobs

    def get_job_by_villager(self, villager: Villager) -> JobBase | None:
        id = villager.get_id()
        jobs = self._job_ledger.assigned_jobs
        if id in jobs and jobs[id] is not None:
            return nonethrows(jobs[id])
        return None
    
    def is_idle(self, villager: Villager) -> bool:
        return villager.get_id() in self._job_ledger.assigned_jobs 
    
    def get_unassigned_jobs(self) -> set[JobBase]:
        return self._job_ledger.unassigned_jobs
    
    def get_assigned_jobs(self) -> dict[int, JobBase | None]:
        return self._job_ledger.assigned_jobs

    def unassign_job_by_villager(self, villager):
        id = villager.get_id()
        assigned_jobs = self._job_ledger.assigned_jobs
        if id in assigned_jobs and assigned_jobs is not None:
            job = assigned_jobs[id]
            if job is not None:
                job.unassign()

# This is a more general API that knows how to handle assignment
# Only Job objects should have access to this API
class _JobLedgerAPI(_JobLedgerRestrictedAPI):
    def __init__(self, job_ledger: _JobLedger):
        super().__init__(job_ledger, self)

    def assign_job(self, villager: Villager, job: JobBase | None):
        current_job = self.get_job_by_villager(villager)
        if (job == current_job):
            return
        # Make sure the villager we are assigning to doesn't have a job
        self.unassign_job_by_villager(villager)
        if job is not None:
            # Make sure the job we are assigning isn't assigned to anyone
            self.unassign_job(job)
            # Move job from unassigned to assigned
            if job in self._job_ledger.unassigned_jobs:
                self._job_ledger.unassigned_jobs.remove(job)
            self._assign_job(villager, job)

    def remove_job(self, job: JobBase):
        if job in self._job_ledger.unassigned_jobs:
            self._job_ledger.unassigned_jobs.remove(job)
        self._remove_job_from_assigned_tasks(job)

    def unassign_job(self, job: JobBase):
        if job in self._job_ledger.assigned_jobs.values():
            self._job_ledger.unassigned_jobs.add(job)
            self._remove_job_from_assigned_tasks(job)
            job.update_job_for_unassignment()

    def _assign_job(self, villager: Villager, job: JobBase):
        id = villager.get_id()
        self._job_ledger.assigned_jobs[id] = job

    def _remove_job_from_assigned_tasks(self, job: JobBase):
        if job in self._job_ledger.assigned_jobs.values():
            self._job_ledger.assigned_jobs = {
                key:val for key,
                val in self._job_ledger.assigned_jobs.items() if val != job
            }

                         
JobLedgerRestrictedAPI: TypeAlias = _JobLedgerRestrictedAPI
JobLedgerAPI: TypeAlias = _JobLedgerAPI

def build_job_ledger_apis() -> Tuple[_JobLedgerRestrictedAPI, _JobLedgerAPI]:
    job_ledger = _JobLedger()
    api = _JobLedgerAPI(job_ledger)
    return (_JobLedgerRestrictedAPI(job_ledger, api), api)



