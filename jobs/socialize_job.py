"""
Socialization job for villagers to interact with each other.
"""

from typing import TYPE_CHECKING

from jobs.job import JobBase, JobPriority

if TYPE_CHECKING:
    from managers.social_manager import SocialManager
    from map_items.villager import Villager
    from world_state import State

""" 
One issue with this is that if a villager is assigned to a social job, no other
social jobs can be assigned involviing that villager, even if another one is
more urgent. Not the biggest deal, but it's something to keep in mind.
"""


class SocializeJob(JobBase):
    """Job for villagers to socialize with each other."""

    def __init__(
        self,
        state: "State",
        villager1_id: int,
        villager2_id: int,
        villager1_ref: "Villager",
        villager2_ref: "Villager",
        social_manager: "SocialManager",
        **kwargs,
    ):
        super().__init__(
            state=state,
            total_duration_mins=5,  # Base duration, will be adjusted
            # default low priority, can be increased if desperate
            priority=JobPriority.BUSY_WORK,
            not_disposable=True,
            **kwargs,
        )
        self.villager1_id = villager1_id
        self.villager2_id = villager2_id
        self.villager1_ref = villager1_ref
        self.villager2_ref = villager2_ref
        self.social_manager = social_manager
        self._progress = 0.0

        # Calculate actual interaction duration based on compatibility
        self._calculate_interaction_duration()

    def get_dynamic_priority(self) -> JobPriority:
        """Get current priority considering desperation level."""
        # Use the villager references we already have
        if not (self.villager1_ref and self.villager2_ref):
            return self._priority  # Fallback to base priority

        # Calculate willingness for both villagers
        current_time = self._state.clock.get_time()
        willingness1 = self.villager1_ref.personality.get_willingness_to_socialize(
            current_time - self.villager1_ref.last_social_time
        )
        willingness2 = self.villager2_ref.personality.get_willingness_to_socialize(
            current_time - self.villager2_ref.last_social_time
        )

        # Use the more desperate villager's willingness
        max_willingness = max(willingness1, willingness2)

        # If very desperate (high willingness), temporarily boost priority
        if max_willingness > 2.0:  # Very high willingness (desperate)
            return JobPriority.FIRE_TENDING  # Override even urgent tasks
        elif max_willingness > 1:  # High willingness (needy)
            return JobPriority.COOKING  # Override normal tasks

        return self._priority  # Normal priority when not desperate

    def _calculate_interaction_duration(self):
        """Calculate how long this interaction should last."""
        if self.villager1_ref and self.villager2_ref:
            # Let the social manager handle all the social calculations
            self._total_duration_mins = (
                self.social_manager.calculate_interaction_duration_for_villagers(
                    self.villager1_ref, self.villager2_ref
                )
            )

    def update_job_for_assignment(self, villager: "Villager"):
        """Called when a villager is assigned to this job."""
        super().update_job_for_assignment(villager)

        # Villager1 (who wanted to socialize) should be marked as heading to socialize
        if self.villager1_ref:
            self.villager1_ref._log_activity("heading to socialize")

        # Villager2 should only be marked as heading to socialize if they're not busy with another job
        if self.villager2_ref:
            villager2_job = self._state.jobs.get_job_by_villager(self.villager2_ref)
            if villager2_job is None:
                self.villager2_ref._log_activity("heading to socialize")

    def tick(self):
        """Progress the socialization."""
        # Only proceed if we have a villager assigned to this job
        if not self._villager:
            return

        # Check if both villagers are still available
        if not (self.villager1_ref and self.villager2_ref):
            self.remove()  # Remove job if villagers are not available
            return

        # Check if villagers are close enough to socialize (adjacent or closer)
        villager1_loc = self.villager1_ref.get_loc()
        villager2_loc = self.villager2_ref.get_loc()

        # If villagers are not close enough, the assigned villager should walk towards the other
        if not self._are_villagers_close_enough(villager1_loc, villager2_loc):
            # Only the assigned villager should walk
            if self._villager == self.villager1_ref:
                self.villager1_ref.walk_towards(villager2_loc)
            elif self._villager == self.villager2_ref:
                self.villager2_ref.walk_towards(villager1_loc)
            return

        # Villagers are close enough, proceed with socialization
        # Update activity to show they're actually socializing
        self.villager1_ref._log_activity("socializing")

        # Update villager2's activity (handles both busy and free cases)
        self.update_villager2_activity()

        # Make progress on the job
        progress_per_tick = self.get_percent_progress_per_tick() / 100.0
        self._progress += progress_per_tick

        # Only complete when we've reached 100%
        if self._progress >= 1.0:
            self._complete_socialization()
            self.remove()

    def _are_villagers_close_enough(self, loc1, loc2) -> bool:
        """Check if two villagers are close enough to socialize (adjacent or closer)."""
        from utils import manhattan_distance

        distance = manhattan_distance(loc1, loc2)
        return distance <= 1  # Adjacent or same location

    def update_villager2_activity(self):
        """Update Villager B's activity when their primary job status changes."""
        if not self.villager2_ref:
            return

        # Check if villager2 has any job assigned
        current_job = self._state.jobs.get_job_by_villager(self.villager2_ref)
        if current_job and hasattr(current_job, "get_job_name"):
            # Villager2 is busy with another job, append socializing
            current_activity = current_job.get_job_name().lower()
            # Get current activity from the activities system
            existing_activity = (
                self._state.activities.get_activity(self.villager2_ref) or ""
            )
            # Only append socializing if it's not already there
            if "socializing" not in existing_activity:
                self.villager2_ref._log_activity(f"{current_activity} + socializing")
        else:
            # Villager2 has no job assigned, so they're just socializing
            # Get current activity from the activities system
            existing_activity = (
                self._state.activities.get_activity(self.villager2_ref) or ""
            )
            # Only set socializing if it's not already set
            if existing_activity != "socializing":
                self.villager2_ref._log_activity("socializing")

    def _complete_socialization(self):
        """Handle the completion of a socialization interaction."""
        if not (self.villager1_ref and self.villager2_ref):
            return

        # Calculate compatibility
        compatibility = self.villager1_ref.personality.get_compatibility_with(
            self.villager2_ref.personality
        )

        # Calculate opinion changes
        opinion_change = self.social_manager.calculate_opinion_change(
            compatibility, self._total_duration_mins
        )

        # Update opinions
        if (
            hasattr(self.villager1_ref, "social_opinions")
            and self.villager2_id in self.villager1_ref.social_opinions
        ):
            self.villager1_ref.social_opinions[self.villager2_id].adjust_opinion(
                opinion_change
            )

        if (
            hasattr(self.villager2_ref, "social_opinions")
            and self.villager1_id in self.villager2_ref.social_opinions
        ):
            self.villager2_ref.social_opinions[self.villager1_id].adjust_opinion(
                opinion_change
            )

        # Update last social time for both villagers
        current_time = self._state.clock.get_time()
        if hasattr(self.villager1_ref, "last_social_time"):
            self.villager1_ref.last_social_time = current_time
        if hasattr(self.villager2_ref, "last_social_time"):
            self.villager2_ref.last_social_time = current_time

        # Record interaction for debugging
        start_time = current_time - self._total_duration_mins
        self.social_manager.record_interaction(
            villager1_id=self.villager1_id,
            villager2_id=self.villager2_id,
            compatibility=compatibility,
            start_time=start_time,
            duration=self._total_duration_mins,
            opinion_change=opinion_change,
        )

        # Note: We don't log past events with _log_activity
        # The villagers will show their next activity (like "idle") on the next tick

    def get_job_name(self) -> str:
        return "Socializing"

    def __repr__(self):
        return [
            self.__class__.__name__,
            str(self.villager2_ref),
            str(self.villager1_ref),
        ]

    def __hash__(self):
        repr = self.__repr__()
        if self._exclude_target_from_hash:
            return hash(repr[0])
        else:
            return hash("{}~{}~{}".format(repr[0], repr[1], repr[2]))
