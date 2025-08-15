"""
Social registry for tracking ongoing social interactions between villagers.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Dict, List, Optional, Tuple

if TYPE_CHECKING:
    from map_items.villager import Villager


@dataclass
class SocialInteraction:
    """
    Represents a social interaction between two villagers.

    A non-started interaction is one where the initiator has not yet walked to the
    target to start the interaction. In other words the second villager does not
    know about the interaction yet.
    """

    started: bool
    villager1_id: str
    villager2_id: str
    start_time: int
    duration: int


class SocialRegistry:
    """Registry for tracking social interactions."""

    def __init__(self, state=None):
        self._interactions: Dict[str, SocialInteraction] = (
            {}
        )  # interaction_id -> interaction
        self._villager_interactions: Dict[str, List[str]] = (
            {}
        )  # villager_id -> [interaction_id, ...]
        self._interaction_counter = 0
        self._state = state

    def register_interaction(
        self, villager1: "Villager", villager2: "Villager", duration: int
    ) -> str:
        """Register a new social interaction (not yet started)."""
        interaction_id = self._get_next_interaction_id()

        # Create interaction record (not started yet)
        interaction = SocialInteraction(
            started=False,
            villager1_id=str(villager1.get_id()),
            villager2_id=str(villager2.get_id()),
            start_time=self._state.clock.get_time(),
            duration=duration,
        )

        # Store the interaction
        self._interactions[interaction_id] = interaction

        # Mark both villagers as being in this interaction
        villager1_id = str(villager1.get_id())
        villager2_id = str(villager2.get_id())

        # Initialize lists if they don't exist
        if villager1_id not in self._villager_interactions:
            self._villager_interactions[villager1_id] = []
        if villager2_id not in self._villager_interactions:
            self._villager_interactions[villager2_id] = []

        # Add this interaction to both villagers' lists
        self._villager_interactions[villager1_id].append(interaction_id)
        self._villager_interactions[villager2_id].append(interaction_id)

        return interaction_id

    def start_interaction(self, interaction_id: str) -> None:
        """Mark an interaction as started."""
        if interaction_id in self._interactions:
            self._interactions[interaction_id].started = True
            self._interactions[interaction_id].start_time = self._state.clock.get_time()

    def end_interaction(self, interaction_id: str) -> None:
        """End a social interaction and remove it from the registry."""
        if interaction_id not in self._interactions:
            return

        interaction = self._interactions[interaction_id]

        # Remove villagers from the interaction tracking
        if interaction.villager1_id in self._villager_interactions:
            self._villager_interactions[interaction.villager1_id].remove(interaction_id)

        if interaction.villager2_id in self._villager_interactions:
            self._villager_interactions[interaction.villager2_id].remove(interaction_id)

            # Remove the interaction
        del self._interactions[interaction_id]

    def is_villager_socializing(self, villager_id: str) -> bool:
        """Check if a villager is currently in a social interaction."""
        interaction = self.get_villager_interaction(villager_id)
        return interaction is not None and interaction.started

    def is_villager_busy_with_social(self, villager_id: str) -> bool:
        """
        Check if a villager should be considered busy due to social interaction.

        This method distinguishes between initiators and targets:
        - Initiators (first villager) are always busy once registered (they need to walk to target)
        - Targets (second villager) are only busy after the interaction has started
        - This prevents targets from stopping their work or taking social actions prematurely

        Args:
            villager_id: The ID of the villager to check

        Returns:
            True if the villager should be considered busy with social interaction
        """
        interaction = self.get_villager_interaction(villager_id)
        if not interaction:
            return False

        # If interaction is started, both villagers are busy
        if interaction.started:
            return True

        # If interaction is not started, only the initiator (villager1) is busy
        # The target (villager2) can continue their normal activities until interaction starts
        return interaction.villager1_id == str(villager_id)

    def get_villager_interaction(self, villager_id: str) -> Optional[SocialInteraction]:
        """
        Get the most relevant social interaction for a villager, if any.

        Priority order:
        1. Started interactions (active socializing)
        2. Non-started interactions where villager is the initiator (walking to socialize)
        3. Non-started interactions where villager is the target (waiting for someone)

        This ensures we return the most important interaction for determining villager behavior.
        """
        interactions = self.get_villager_interactions(villager_id)
        if not interactions:
            return None

        # Find the most relevant interaction
        started_interactions = []
        initiator_interactions = []
        target_interactions = []

        for interaction in interactions:

            if interaction.started:
                started_interactions.append(interaction)
            elif interaction.villager1_id == villager_id:
                initiator_interactions.append(interaction)
            else:
                target_interactions.append(interaction)

        # Return highest priority interaction
        if started_interactions:
            return started_interactions[0]  # Return first started interaction
        elif initiator_interactions:
            return initiator_interactions[0]  # Return first initiator interaction
        elif target_interactions:
            return target_interactions[0]  # Return first target interaction

        return None

    def get_target_villager_id(self, villager_id: str) -> Optional[str]:
        """Get the ID of the villager this villager is trying to socialize with."""
        interaction = self.get_villager_interaction(villager_id)
        if interaction:
            if interaction.villager1_id == str(villager_id):
                return interaction.villager2_id
            else:
                return interaction.villager1_id
        return None

    def get_interaction_id_for_villager(self, villager_id: str) -> Optional[str]:
        """
        Get the most relevant interaction ID for a villager.

        Returns the ID of the most relevant interaction (same priority as get_villager_interaction).
        """
        interaction = self.get_villager_interaction(villager_id)
        if not interaction:
            return None

        # Find the interaction ID by matching the interaction object
        villager_id_str = str(villager_id)
        if villager_id_str not in self._villager_interactions:
            return None

        for interaction_id in self._villager_interactions[villager_id_str]:
            if self._interactions.get(interaction_id) == interaction:
                return interaction_id

        return None

    def get_all_interactions(self) -> Dict[str, SocialInteraction]:
        """Get all ongoing social interactions."""
        return self._interactions.copy()

    def get_villager_interactions(self, villager_id: str) -> List[SocialInteraction]:
        """
        Get all interactions for a specific villager.

        This is useful for debugging or when you need to see all interactions
        a villager is involved in, not just the most relevant one.

        Args:
            villager_id: The ID of the villager

        Returns:
            List of all interactions the villager is part of
        """
        villager_id_str = str(villager_id)
        if villager_id_str not in self._villager_interactions:
            return []

        interactions = []
        for interaction_id in self._villager_interactions[villager_id_str]:
            interaction = self._interactions.get(interaction_id)
            if interaction:
                interactions.append(interaction)

        return interactions

    def get_interaction_count(self) -> int:
        """Get the total number of ongoing interactions."""
        return len(self._interactions)

    def _get_next_interaction_id(self) -> str:
        id = f"social_{self._interaction_counter}"
        self._interaction_counter += 1
        return id
