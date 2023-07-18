# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations 
from typing import TYPE_CHECKING
from job import Job, JobWithMetadata
from map_item_base import MapItemBase
from map_item_selectors import get_map_items_by_type
from utils import nonethrows
from villager import Villager

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State

class JobLedger:
    def __init__(self, state: State):
        self._state = state
        # We only store Job objects here so we don't need to update the 
        # villager field in JobWithMetadata for every assignment op.
        # We return JobWithMetadata to downstream callers for convenience.
        self._unassigned_jobs: set[Job] = set()
        self._assigned_jobs: dict[int, Job | None] = dict() # job by villager id

    def create_job(self, job: Job):
        if job not in self._unassigned_jobs and job not in self._assigned_jobs:
            self._unassigned_jobs.add(job)

    def assign_job(self, villager: Villager, job: Job | None):
        id = villager.get_id()
        current_job = self.get_job_by_villager(villager)
        if (job == current_job):
            return
        # Make sure the villager we are assigning to doesn't have a job
        # Make sure the job we are assigning isn't assigned to anyone
        self._unassign_job_by_villager(villager)
        self._unassign_job(job)
        # Move job from unassigned to assigned
        if job in self._unassigned_jobs:
            self._unassigned_jobs.remove(job)
        self._assigned_jobs[id] = job

    def delete_job(self, job: Job):
        if job in self._unassigned_jobs:
            self._unassigned_jobs.remove(job)
        self._remove_job_from_assigned_tasks(job)

    def is_idle(self, villager: Villager) -> bool:
        return villager.get_id() in self._assigned_jobs 

    def get_job_by_villager(self, villager: Villager) -> JobWithMetadata | None:
        id = villager.get_id()
        jobs = self._assigned_jobs
        if id in jobs and jobs[id] is not None:
            return JobWithMetadata(nonethrows(jobs[id]), villager)
        return None
    
    def get_jobs(self) -> list[JobWithMetadata]:
        output = []
        villagers = get_map_items_by_type(self._state, Villager)
        for _job in self._unassigned_jobs:
            output.append(JobWithMetadata(_job, None))
        for id, _job in self._assigned_jobs.items():
            if _job is None:
                continue
            output.append(JobWithMetadata(_job, villagers[id]))
        return output

    def _unassign_job(self, job):
        if job in self._assigned_jobs.values():
            self._unassigned_jobs.add(job)
            self._remove_job_from_assigned_tasks(job)
    
    def _unassign_job_by_villager(self, villager):
        id = villager.get_id()
        if id in self._assigned_jobs and self._assigned_jobs[id] is not None:
            self._unassigned_jobs.add(nonethrows(self._assigned_jobs[id]))
            del self._assigned_jobs[id]

    def _remove_job_from_assigned_tasks(self, job: Job):
        if job in self._assigned_jobs.values():
            self._assigned_jobs = {
                key:val for key, 
                val in self._assigned_jobs.items() if val != job
            }
