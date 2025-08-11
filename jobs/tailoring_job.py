from typing import TYPE_CHECKING

from jobs.job import JobBase, JobPriority
from resource_storage import ResourceType
from utils import nonethrows
from world_clock import MINS_IN_HOUR

if TYPE_CHECKING:
    from world_state import State


class TailoringJob(JobBase):
    def __init__(self, **kwargs):
        super().__init__(
            total_duration_mins=MINS_IN_HOUR * 12,
            priority=JobPriority.TAILORING,  # Dedicated tailoring priority
            **kwargs,
        )
        self._progress = 0.0  # Track progress from 0.0 to 1.0

    def tick(self):
        villager = nonethrows(self._villager)
        storage = self._state.storage

        # Check if we have enough wool
        wool = storage.get_amount(ResourceType.WOOL)
        if wool < 3:  # Need 3 wool to make 1 set of clothes
            self.remove()
            return

        # Make progress on the job
        progress_per_tick = (
            self.get_percent_progress_per_tick() / 100.0
        )  # Convert percentage to decimal
        self._progress += progress_per_tick

        # Only complete when we've reached 100%
        if self._progress >= 1.0:
            # Consume wool and create clothes
            storage.increment_resource(ResourceType.WOOL, -3)
            storage.increment_resource(ResourceType.CLOTHES, 1)

            # Job is complete
            self.remove()

    def get_job_name(self) -> str:
        return "Tailoring"
