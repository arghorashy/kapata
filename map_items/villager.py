# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

from typing import TYPE_CHECKING

from instincts import ClothingInstinct, SocialInstinct
from map_items.creature import Creature
from resource_storage import ResourceType
from utils import CharMap, nonethrows
from world_clock import MINS_IN_YEAR

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from jobs.job import JobBase


CLOTHES_DURABILITY_MINS = MINS_IN_YEAR / 2


class Villager(Creature):
    def __init__(self, state, x, y, **kwargs):
        super().__init__(state, x, y, **kwargs)

        # Initialize instincts
        self.social_instinct = SocialInstinct(self)
        self.clothing_instinct = ClothingInstinct(self)

    def is_idle(self) -> bool:
        return self._state.jobs.is_idle(self)

    def unassign_job(self) -> None:
        self._state.jobs.unassign_job_by_villager(self)

    def get_nullable_job(self) -> JobBase | None:
        jobs = self._state.jobs
        return jobs.get_job_by_villager(self)

    def get_job(self) -> JobBase:
        return nonethrows(self.get_nullable_job())

    def is_socializing(self) -> bool:
        """Check if this villager is currently socializing."""
        return self._state.social_registry.is_villager_socializing(str(self.get_id()))

    def get_shortname(self) -> str:
        return "V{}".format(str(self.get_id()))

    def is_wearing_clothes(self) -> bool:
        """Check if villager is currently wearing clothes"""
        return self.clothing_instinct.is_wearing_clothes()

    def _vibe(self, busy: bool):
        if busy:
            return

        # Make surre instincts are handled first
        self.clothing_instinct.tick()
        if self.clothing_instinct.is_busy():
            self._log_activity(self.clothing_instinct.get_activity())
            return
        self.social_instinct.tick()
        if self.social_instinct.is_busy():
            self._log_activity(self.social_instinct.get_activity())
            return

        # No systems are busy, check for jobs
        job = self.get_nullable_job()
        if job is not None:
            self._log_activity(job.get_job_name().lower())
            job.tick()
        else:
            self._log_activity("idle")
            self._random_walk()

    def render(self) -> CharMap:
        return [["X"]]

    def _on_sleep(self) -> None:
        super()._on_sleep()
        self.unassign_job()

    def _calculate_social_duration(self, other_villager) -> int:
        """Calculate how long a social interaction should last."""
        # Use social utils for sophisticated duration calculation
        import social_utils

        return social_utils.calculate_interaction_duration_for_villagers(
            self, other_villager
        )
