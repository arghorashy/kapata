# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

from typing import TYPE_CHECKING

from map_items.creature import Creature
from personality import Personality, SocialOpinion
from resource_storage import ResourceType
from utils import nonethrows
from world_clock import MINS_IN_YEAR

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from jobs.job import JobBase


CLOTHES_DURABILITY_MINS = MINS_IN_YEAR / 2


class Villager(Creature):
    def __init__(self, state, x, y, **kwargs):
        super().__init__(state, x, y, **kwargs)

        # Clothing state
        self._wearing_clothes = False
        self._clothes_wear_timer = 0  # Tracks how long clothes have been worn

        # Social state
        self.personality = Personality()  # Random personality
        self.social_opinions = {}  # Dict of villager_id -> SocialOpinion
        self.last_social_time = 0  # When they last socialized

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
        """Check if this villager is participating in a social interaction."""
        # Check if this villager is referenced in any active social job
        all_jobs = self._state.jobs.get_jobs()
        for job in all_jobs:
            if hasattr(job, "villager1_ref"):
                if job.villager1_ref == self and job._villager == self:
                    return True
                if hasattr(job, "villager2_ref"):
                    if job._villager is not None and job.villager2_ref == self:
                        return True
        return False

    def get_shortname(self) -> str:
        return "V{}".format(str(self.get_id()))

    def _vibe(self, busy: bool):
        if busy:
            return

        # Manage clothing needs
        self._manage_clothing()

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

    def _manage_clothing(self) -> None:
        """Handle clothing needs - put on clothes if needed, wear out old clothes"""
        # Check if we need to put on clothes
        if not self._wearing_clothes:
            self._try_put_on_clothes()
            return

        self._clothes_wear_timer += 1

        if self._clothes_wear_timer >= CLOTHES_DURABILITY_MINS:
            # Clothes are worn out
            self._wearing_clothes = False
            self._clothes_wear_timer = 0

    def _try_put_on_clothes(self) -> None:
        """Try to put on clothes from storage"""
        storage = self._state.storage
        clothes_available = storage.get_amount(ResourceType.CLOTHES)

        if clothes_available > 0:
            # Take one set of clothes from storage
            storage.increment_resource(ResourceType.CLOTHES, -1)
            self._wearing_clothes = True
            self._clothes_wear_timer = 0

    def is_wearing_clothes(self) -> bool:
        """Check if villager is currently wearing clothes"""
        return self._wearing_clothes

    def get_clothing_status(self) -> dict:
        """Get clothing status for debugging"""
        return {
            "wearing_clothes": self._wearing_clothes,
            "clothes_wear_timer": self._clothes_wear_timer,
            "clothes_durability_mins": CLOTHES_DURABILITY_MINS,
            "clothes_remaining_mins": (
                max(0, CLOTHES_DURABILITY_MINS - self._clothes_wear_timer)
                if self._wearing_clothes
                else 0
            ),
        }
