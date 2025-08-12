"""
Social manager for coordinating social activities across the village.
"""

import random
from typing import TYPE_CHECKING, Dict

from jobs.socialize_job import SocializeJob
from personality import Personality, SocialOpinion
from utils import manhattan_distance

if TYPE_CHECKING:
    from world_state import State
    from map_items.villager import Villager

from .manager_base import ManagerBase


class SocialManager(ManagerBase):

    # Base interaction time in minutes
    INTERACTION_DURATION_BASE = 5

    def __init__(self, state: "State"):
        super().__init__(state)
        self._debugger = None  # Will be set by debugger if available

    def manage(self) -> None:
        """Manage social activities in the village."""
        self._create_social_jobs()

    def _create_social_jobs(self) -> None:
        """Create social jobs for villagers who want to socialize."""
        current_time = self._state.clock.get_time()
        from map_items.villager import Villager
        from state_selectors.map_item_selectors import get_map_items_by_type

        all_villagers = get_map_items_by_type(self._state, Villager)

        # Find villagers who want to socialize
        for villager_id, villager in all_villagers.items():

            # Check if this villager wants to socialize
            current_willingness = villager.personality.get_willingness_to_socialize(
                current_time - villager.last_social_time
            )

            if self.should_socialize(
                current_willingness, current_time, villager.last_social_time
            ):
                # Try to find a social partner
                partner_id = self.find_social_partner(
                    villager_id, all_villagers, current_time
                )

                if partner_id is not None:
                    # Check if this pair is already socializing
                    existing_jobs = self._state.jobs.get_jobs()
                    for job in existing_jobs:
                        if (
                            hasattr(job, "villager1_id")
                            and hasattr(job, "villager2_id")
                            and (
                                (
                                    job.villager1_id == villager_id
                                    and job.villager2_id == partner_id
                                )
                                or (
                                    job.villager1_id == partner_id
                                    and job.villager2_id == villager_id
                                )
                            )
                        ):
                            break  # Already socializing
                    else:
                        # Create new socialization job
                        partner = all_villagers.get(partner_id)
                        socialize_job = self.create_socialize_job(
                            villager1_id=villager_id,
                            villager2_id=partner_id,
                            villager1_ref=villager,
                            villager2_ref=partner,
                        )
                        self._state.jobs.add_job(socialize_job)

                        # Initialize opinions if they don't exist
                        if not hasattr(villager, "social_opinions"):
                            villager.social_opinions = {}
                        if partner_id not in villager.social_opinions:
                            villager.social_opinions[partner_id] = SocialOpinion(
                                partner_id
                            )

                        if not hasattr(partner, "social_opinions"):
                            partner.social_opinions = {}
                        if villager_id not in partner.social_opinions:
                            partner.social_opinions[villager_id] = SocialOpinion(
                                villager_id
                            )

    def calculate_interaction_duration(
        self,
        compatibility: float,
        villager1_opinion: float = 0.0,
        villager2_opinion: float = 0.0,
    ) -> int:
        """Calculate interaction duration based on compatibility and opinions."""
        # Base duration
        base_duration = self.INTERACTION_DURATION_BASE

        # Compatibility bonus (personality-based)
        compatibility_bonus = int(base_duration * compatibility)

        # Opinion bonus (relationship-based)
        # Convert opinion scores (-100 to 100) to multipliers (0.5 to 1.5)
        opinion1_multiplier = 1.0 + (villager1_opinion / 200.0)  # 0.5 to 1.5
        opinion2_multiplier = 1.0 + (villager2_opinion / 200.0)  # 0.5 to 1.5
        average_opinion_multiplier = (opinion1_multiplier + opinion2_multiplier) / 2.0

        opinion_bonus = int(base_duration * (average_opinion_multiplier - 1.0))

        # Random factor (normally distributed with large standard deviation)
        # Standard deviation of 0.3 means ~68% of changes will be within ±30% of base
        # and ~95% within ±60% of base, with some extreme outliers
        random_factor = random.gauss(0, base_duration)
        random_bonus = int(base_duration * random_factor)

        # Calculate total duration
        total_duration = (
            base_duration + compatibility_bonus + opinion_bonus + random_bonus
        )

        # Ensure minimum duration of 1 minute
        return max(1, total_duration)

    def calculate_interaction_duration_for_villagers(
        self, villager1: "Villager", villager2: "Villager"
    ) -> int:
        """Calculate interaction duration for two specific villagers."""
        compatibility = villager1.personality.get_compatibility_with(
            villager2.personality
        )

        # Get opinion scores (default to 0 if no opinion exists)
        villager1_opinion = 0.0
        villager2_opinion = 0.0

        if (
            hasattr(villager1, "social_opinions")
            and villager2.get_id() in villager1.social_opinions
        ):
            villager1_opinion = villager1.social_opinions[villager2.get_id()].score

        if (
            hasattr(villager2, "social_opinions")
            and villager1.get_id() in villager2.social_opinions
        ):
            villager2_opinion = villager2.social_opinions[villager1.get_id()].score

        return self.calculate_interaction_duration(
            compatibility, villager1_opinion, villager2_opinion
        )

    def calculate_opinion_change(
        self, compatibility: float, interaction_duration: int
    ) -> int:
        """Calculate how much opinions should change based on compatibility and duration."""
        # Base change per 5 minutes
        base_change_per_5min = 2

        # Compatibility affects whether change is positive or negative
        if compatibility > 0.5:
            # Compatible personalities - positive change
            change = base_change_per_5min
        else:
            # Incompatible personalities - negative change
            change = -base_change_per_5min

        # Duration affects magnitude
        duration_multiplier = interaction_duration / self.INTERACTION_DURATION_BASE
        base_change = change * duration_multiplier

        # Add normally distributed random factor with large standard deviation
        # Standard deviation of 3 means ~68% of changes will be within ±3 of the base
        # and ~95% within ±6 of the base
        random_factor = random.gauss(0, 3)
        final_change = int(base_change + random_factor)

        return final_change

    def should_socialize(
        self, villager_openness: float, current_time: int, last_social_time: int
    ) -> bool:
        """Determine if a villager wants to socialize."""
        # Calculate current willingness considering time since last socialization
        time_since_last = current_time - last_social_time

        # Base probability based on willingness (which includes time factor)
        base_probability = villager_openness * 0.1  # 10% max chance per tick

        # Random chance
        random_chance = random.random()

        return random_chance < base_probability

    def find_social_partner(
        self,
        villager_id: int,
        all_villagers: Dict,
        current_time: int,
        max_distance: int = 10,
    ) -> int:
        """Find a suitable social partner for a villager using weighted probabilities."""
        villager = all_villagers.get(villager_id)
        if not villager:
            return None

        # Calculate how desperate this villager is to socialize
        time_since_last = current_time - villager.last_social_time
        current_willingness = villager.personality.get_willingness_to_socialize(
            time_since_last
        )

        potential_partners = []

        for other_id, other_villager in all_villagers.items():
            if other_id == villager_id:
                continue

            # Check if the other villager is already socializing
            if self._is_villager_socializing(other_id):
                continue  # Skip villagers who are already socializing

            # Calculate distance factor (closer = higher chance, but not required)
            distance = manhattan_distance(villager.get_loc(), other_villager.get_loc())

            # Distance factor: 1.0 at distance 0, decreases with distance
            distance_factor = max(0.1, 1.0 - (distance / max_distance))

            # Other villager's willingness to socialize
            other_willingness = 1.0
            if hasattr(other_villager, "personality") and hasattr(
                other_villager, "last_social_time"
            ):
                other_time_since = current_time - other_villager.last_social_time
                other_willingness = (
                    other_villager.personality.get_willingness_to_socialize(
                        other_time_since
                    )
                )

            # Compatibility factor
            compatibility = villager.personality.get_compatibility_with(
                other_villager.personality
            )

            # Opinion factor (how much they like/dislike the other villager)
            opinion_factor = 1.0
            if (
                hasattr(villager, "social_opinions")
                and other_id in villager.social_opinions
            ):
                opinion = villager.social_opinions[other_id]
                # Convert -100 to 100 range to 0.5 to 1.5 range
                opinion_factor = 1.0 + (opinion.score / 200.0)

            # Calculate final probability for this partner
            # Current willingness already includes time-based growth
            final_probability = (
                current_willingness
                * distance_factor  # Villager's current willingness (includes time factor)
                * other_willingness
                * compatibility
                * opinion_factor
            )

            potential_partners.append((other_id, final_probability))

        if not potential_partners:
            return None

        # Use weighted random selection based on probabilities
        total_probability = sum(prob for _, prob in potential_partners)

        if total_probability <= 0:
            return None

        # Pick a partner based on weighted probabilities
        random_value = random.uniform(0, total_probability)
        current_sum = 0

        for partner_id, probability in potential_partners:
            current_sum += probability
            if random_value <= current_sum:
                return partner_id

        # Fallback to random selection if something goes wrong
        return random.choice(list(potential_partners))[0]

    def _is_villager_socializing(self, villager_id: int) -> bool:
        """Check if a villager is already assigned to a social job."""
        existing_jobs = self._state.jobs.get_jobs()
        for job in existing_jobs:
            if (
                hasattr(job, "villager1_id")
                and hasattr(job, "villager2_id")
                and (job.villager1_id == villager_id or job.villager2_id == villager_id)
            ):
                return True
        return False

    def create_socialize_job(
        self,
        villager1_id: int,
        villager2_id: int,
        villager1_ref: "Villager",
        villager2_ref: "Villager",
    ) -> SocializeJob:
        """Create a socialization job for two villagers."""
        return SocializeJob(
            state=self._state,
            villager1_id=villager1_id,
            villager2_id=villager2_id,
            villager1_ref=villager1_ref,
            villager2_ref=villager2_ref,
            social_manager=self,
        )

    def record_interaction(
        self,
        villager1_id: str,
        villager2_id: str,
        compatibility: float,
        start_time: int,
        duration: int,
        opinion_change: int,
    ):
        """Record a social interaction for debugging purposes."""
        if self._debugger:
            self._debugger.record_interaction(
                villager1_id=villager1_id,
                villager2_id=villager2_id,
                compatibility=compatibility,
                start_time=start_time,
                duration=duration,
                opinion_change=opinion_change,
            )

    def set_debugger(self, debugger):
        """Set the debugger reference for interaction recording."""
        self._debugger = debugger
