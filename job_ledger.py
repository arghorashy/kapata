# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations 
from typing import TYPE_CHECKING
from job import Job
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
        job_not_unassigned = job not in self._unassigned_jobs
        job_not_assigned = job not in self._assigned_jobs.values()
        if job_not_unassigned and job_not_assigned:
            self._unassigned_jobs.add(job)

    def assign_job(self, villager: Villager, job: Job | None):
        current_job = self.get_job_by_villager(villager)
        if (job == current_job):
            return
        # Make sure the villager we are assigning to doesn't have a job
        self._unassign_job_by_villager(villager)
        if job is not None:
            # Make sure the job we are assigning isn't assigned to anyone
            self._unassign_job(job)
            # Move job from unassigned to assigned
            if job in self._unassigned_jobs:
                self._unassigned_jobs.remove(job)
            self._assign_job(villager, job)

    def delete_job(self, job: Job):
        if job in self._unassigned_jobs:
            self._unassigned_jobs.remove(job)
        self._remove_job_from_assigned_tasks(job)

    def is_idle(self, villager: Villager) -> bool:
        return villager.get_id() in self._assigned_jobs 

    def get_job_by_villager(self, villager: Villager) -> Job | None:
        id = villager.get_id()
        jobs = self._assigned_jobs
        if id in jobs and jobs[id] is not None:
            return nonethrows(jobs[id])
        return None
    
    def get_jobs(self) -> list[Job]:
        output = []
        villagers = get_map_items_by_type(self._state, Villager)
        for job in self._unassigned_jobs:
            output.append(job)
        for id, job in self._assigned_jobs.items():
            if job is None:
                continue
            output.append(job)
        return output

    def _unassign_job_by_villager(self, villager):
        id = villager.get_id()
        if id in self._assigned_jobs and self._assigned_jobs[id] is not None:
            job = self._assigned_jobs[id]
            self._unassign_job(nonethrows(job))

    def _assign_job(self, villager: Villager, job: Job):
        id = villager.get_id()
        self._assigned_jobs[id] = job
        job.villager = villager

    def _unassign_job(self, job: Job):
        if job in self._assigned_jobs.values():
            self._unassigned_jobs.add(job)
            self._remove_job_from_assigned_tasks(job)
            job.villager = None

    def _remove_job_from_assigned_tasks(self, job: Job):
        if job in self._assigned_jobs.values():
            self._assigned_jobs = {
                key:val for key, 
                val in self._assigned_jobs.items() if val != job
            }
