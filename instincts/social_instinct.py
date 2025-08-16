import random
from typing import TYPE_CHECKING, Optional

from instincts.instinct_base import InstinctBase
from personality import Personality, SocialOpinion
from utils import clamp

if TYPE_CHECKING:
    from map_items.villager import Villager


class SocialInstinct(InstinctBase):
    """Manages a villager's social needs, personality, and interactions."""

    def __init__(self, villager):
        super().__init__(villager)

        # Personality and social opinions
        self.personality = Personality()  # Random personality
        self.social_opinions = {}  # Dict of il -> SocialOpinion

        # Social need attributes
        self.reset_social_need()
        # For full openness, chance to socialize (per hour) increases by 2.5% per hour.
        # We have to divide by 3600 because this rate is added 60 times an hour
        # and the social_need os checked 60 times an hour.
        self.social_need_rate = self.personality.get_base_openness() * (0.025 / 3600)
        self.last_social_time = 0

    def tick(self) -> None:
        """Update social needs and handle socialization."""
        # Increase social need over time
        self.social_need += self.social_need_rate

        # Cap social need at 1.0
        if self.social_need > 1.0:
            self.social_need = 1.0

        already_socializing = self.state.social_registry.is_villager_busy_with_social(
            str(self.villager.get_id())
        )
        if already_socializing:
            self._handle_socialization()
        elif random.uniform(0, 1) < self.social_need:
            self._handle_socialization()

        # Check if we need to end a social interaction
        self._check_social_interaction_end()

    def is_busy(self) -> bool:
        """Return True if currently socializing or walking to socialize."""
        registry = self.state.social_registry
        villager_id = str(self.villager.get_id())

        # Use the method that distinguishes between initiators and targets
        return registry.is_villager_busy_with_social(villager_id)

    def get_activity(self) -> str:
        """Return current social activity."""
        registry = self.state.social_registry
        villager_id = str(self.villager.get_id())

        interaction = registry.get_villager_interaction(villager_id)
        if not interaction:
            return ""

        if interaction.started:
            return "socializing"
        else:
            # Only the initiator should show "walking to socialize"
            # The target should show no activity until interaction starts
            if interaction.villager1_id == villager_id:
                return "walking to socialize"
            else:
                return ""

    def _handle_socialization(self) -> None:
        """Handle the socialization process - register, walk, or follow."""
        registry = self.state.social_registry
        villager_id = str(self.villager.get_id())

        # Check if we already have a registered interaction
        interaction = registry.get_villager_interaction(villager_id)

        if interaction is None:
            # No interaction registered - try to find a partner and register one
            self._register_new_interaction()
        elif not interaction.started:
            # We have a non-started interaction
            if interaction.villager1_id == villager_id:
                # We're the initiator - walk to the target
                self._walk_to_target()
            else:
                # We're the target - do nothing until interaction starts
                # This prevents targets from taking premature social actions
                pass
        else:
            # Villager is socializing. Let's stop doing checks until the interaction ends
            # for efficiency.
            self.villager.defer_vibe_until(
                interaction.start_time + interaction.duration
            )

    def _register_new_interaction(self) -> None:
        """Find a partner and register a new social interaction."""
        import social_utils

        best_partner = social_utils.find_best_social_partner(self.state, self.villager)
        if best_partner:
            # Calculate interaction duration
            duration = social_utils.calculate_interaction_duration_for_villagers(
                self.villager, best_partner
            )

            # Register the interaction (not started yet)
            self.state.social_registry.register_interaction(
                self.villager, best_partner, duration
            )

    def _walk_to_target(self) -> None:
        """Walk towards the target villager for our registered interaction."""
        registry = self.state.social_registry
        villager_id = str(self.villager.get_id())
        target_id = registry.get_target_villager_id(villager_id)

        if not target_id:
            return

        # Find the target villager
        target_villager = self._find_villager_by_id(target_id)
        if not target_villager:
            return

        target_loc = target_villager.get_loc()
        current_loc = self.villager.get_loc()

        # Check if we've arrived at the target
        if current_loc == target_loc:
            # We've arrived! Check if we can start the interaction
            self._try_start_interaction(target_villager)
            return

        # Walk towards the target
        self.villager.walk_towards(target_loc)

    def _try_start_interaction(self, target_villager) -> None:
        """Try to start the social interaction with the target villager."""
        registry = self.state.social_registry
        target_id = str(target_villager.get_id())

        # Check if target is already in a started interaction
        if registry.is_villager_socializing(target_id):
            # Target is busy - remove our interaction and try again
            interaction_id = registry.get_interaction_id_for_villager(
                str(self.villager.get_id())
            )
            if interaction_id:
                registry.end_interaction(interaction_id)
            return

        # Start our interaction
        interaction_id = registry.get_interaction_id_for_villager(
            str(self.villager.get_id())
        )
        if interaction_id:
            registry.start_interaction(interaction_id)

            # Schedule the end of the interaction
            interaction = registry.get_villager_interaction(str(self.villager.get_id()))
            if interaction:
                self.villager._interaction_end_time = (
                    interaction.start_time + interaction.duration
                )

    def _check_social_interaction_end(self) -> None:
        """Check if a social interaction should end based on timing."""
        if not hasattr(self.villager, "_interaction_end_time"):
            return

        current_time = self.state.clock.get_time()
        if current_time >= self.villager._interaction_end_time:
            # Time to end the interaction
            # Get the other villager from the registry
            interaction = self.state.social_registry.get_villager_interaction(
                str(self.villager.get_id())
            )
            if interaction:
                # Find the other villager
                other_id = (
                    interaction.villager2_id
                    if interaction.villager1_id == str(self.villager.get_id())
                    else interaction.villager1_id
                )
                other_villager = self._find_villager_by_id(other_id)

                if other_villager:
                    self._end_socializing(other_villager)

            # Clear interaction tracking
            if hasattr(self.villager, "_interaction_end_time"):
                delattr(self.villager, "_interaction_end_time")

    def reset_social_need(self) -> None:
        """Reset the social need for this villager."""
        self.social_need = 0

    def _end_socializing(self, other_villager) -> None:
        """End a social interaction and update both villagers."""
        # Get interaction details BEFORE ending it
        interaction = self.state.social_registry.get_villager_interaction(
            str(self.villager.get_id())
        )
        duration = interaction.duration if interaction else 10
        current_time = self.state.clock.get_time()

        # End the interaction in the registry
        interaction_id = self.state.social_registry.get_interaction_id_for_villager(
            str(self.villager.get_id())
        )
        if interaction_id:
            self.state.social_registry.end_interaction(interaction_id)

        # Reset social need for both villagers
        self.reset_social_need()
        other_villager.social_instinct.reset_social_need()

        # Update last social time
        self.last_social_time = current_time
        other_villager.social_instinct.last_social_time = current_time

        # Update social opinions
        self._update_social_opinions(other_villager, duration)
        other_villager.social_instinct._update_social_opinions(self.villager, duration)

        # Record the interaction for debugging
        if self.state.social_debugger:
            import social_utils

            # Calculate compatibility for recording
            compatibility = self.personality.get_compatibility_with(
                other_villager.social_instinct.personality
            )
            # Calculate opinion change for recording
            opinion_change = self._calculate_opinion_change(other_villager, duration)

            social_utils.record_interaction(
                self.state.social_debugger,
                villager1_id=str(self.villager.get_id()),
                villager2_id=str(other_villager.get_id()),
                compatibility=compatibility,
                start_time=current_time,
                duration=duration,
                opinion_change=opinion_change,
            )

    def _update_social_opinions(self, other_villager, duration: int) -> None:
        """Update social opinions after an interaction."""
        # Initialize opinion if it doesn't exist
        other_id = other_villager.get_id()
        if other_id not in self.social_opinions:
            self.social_opinions[other_id] = SocialOpinion(other_id)

        # Calculate opinion change using social utils
        opinion_change = self._calculate_opinion_change(other_villager, duration)

        # Apply opinion change
        self.social_opinions[other_id].score = clamp(
            self.social_opinions[other_id].score + opinion_change, -100, 100
        )

    def _calculate_opinion_change(self, other_villager, duration: int) -> int:
        """Calculate opinion change for this villager based on interaction with another."""
        import social_utils

        return social_utils.calculate_opinion_change_for_villagers(
            self.villager, other_villager, duration
        )

    def _find_villager_by_id(self, villager_id: str):
        """Find a villager by ID in the map items."""
        for item in self.state.map_items.values():
            if hasattr(item, "get_id") and str(item.get_id()) == villager_id:
                return item
        return None
