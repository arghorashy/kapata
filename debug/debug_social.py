from datetime import datetime
import os
from typing import Dict

from custom_logging import debug_log
from map_items.villager import Villager
from state_selectors.map_item_selectors import get_map_items_by_type
from world_state import State


class SocialDebugger:
    """Debug utility for monitoring social dynamics in real-time."""

    def __init__(self, state: State):
        self._state = state
        self._log_file = "logs/social.log"
        self._recent_interactions = []

        self._ensure_log_directory()
        self._state.clock.on_tick(self.log_social_state)

    # ============================================================================
    # MAIN LOGGING METHODS
    # ============================================================================

    def log_social_state(self):
        """Log a comprehensive summary of all villagers' social states."""
        current_time = self._state.clock.get_time()
        villagers = get_map_items_by_type(self._state, Villager)

        log_lines = [
            f"=== SOCIAL STATE REPORT - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===",
            f"Current game time: {current_time} minutes",
            f"Total villagers: {len(villagers)}",
            "",
        ]

        # Individual villager reports
        for villager_id, villager in villagers.items():
            log_lines.append(
                self._get_villager_social_summary(villager, current_time, villagers)
            )
            log_lines.append("")

        # Recent interactions summary
        log_lines.append(self._get_recent_interactions_summary())
        log_lines.append("")

        self._write_log(log_lines)

    def record_interaction(
        self,
        villager1_id: str,
        villager2_id: str,
        compatibility: float,
        start_time: int,
        duration: int,
        opinion_change: int,
    ):
        """Record a new social interaction for debugging."""
        interaction = {
            "villager1_id": villager1_id,
            "villager2_id": villager2_id,
            "compatibility": compatibility,
            "start_time": start_time,
            "duration": duration,
            "opinion_change": opinion_change,
        }

        self._recent_interactions.append(interaction)

        # Keep only the last 10 interactions to prevent memory bloat
        if len(self._recent_interactions) > 10:
            self._recent_interactions = self._recent_interactions[-10:]

    # ============================================================================
    # VILLAGER SUMMARY METHODS
    # ============================================================================

    def _get_villager_social_summary(
        self, villager: Villager, current_time: int, all_villagers: Dict
    ) -> str:
        """Generate a detailed social summary for a single villager."""
        time_since_last_social = (
            current_time - villager.social_instinct.last_social_time
        )
        current_activity = self._state.activities.get_activity(villager) or "idle"
        base_openness = villager.social_instinct.personality.get_base_openness()

        lines = [
            f"Villager {villager.get_id()}:",
            f"  Current activity: {current_activity}",
            f"  Base openness: {base_openness:.3f}",
            f"  Chance to socialize / hr: {villager.social_instinct.social_need * 60 * 100:.3f}%",
            f"  Time since last social: {time_since_last_social} minutes",
            f"  Social opinions: {self._get_opinion_summary(villager)}",
            f"  Compatibility: {self._get_compatibility_summary(villager, all_villagers)}",
            f"  Interactions: {self._get_interaction_summary(villager)}",
        ]
        return "\n".join(lines)

    def _get_opinion_summary(self, villager: Villager) -> str:
        """Get a summary of villager's opinions of others."""
        if not villager.social_instinct.social_opinions:
            return "No opinions yet"

        opinions = []
        for target_id, opinion in villager.social_instinct.social_opinions.items():
            score = opinion.score
            if score > 50:
                sentiment = "❤️"
            elif score > 20:
                sentiment = "😊"
            elif score > -20:
                sentiment = "😐"
            elif score > -50:
                sentiment = "😕"
            else:
                sentiment = "💔"
            opinions.append(f"{target_id}:{score}{sentiment}")

        # Sort alphabetically by target_id
        opinions.sort()
        return ", ".join(opinions)

    def _get_compatibility_summary(
        self, villager: Villager, all_villagers: Dict
    ) -> str:
        """Get a summary of villager's compatibility with others."""
        if not all_villagers:
            return "No other villagers"

        compatibilities = []
        for other_id, other_villager in all_villagers.items():
            if other_id == villager.get_id():
                continue  # Skip self

            compatibility = villager.social_instinct.personality.get_compatibility_with(
                other_villager.social_instinct.personality
            )
            compatibilities.append(f"{other_id}:{compatibility:.3f}")

        # Sort alphabetically by other_id
        compatibilities.sort()
        return ", ".join(compatibilities)

    def _get_interaction_summary(self, villager: Villager) -> str:
        """Get a summary of all interactions for a villager."""
        interactions = self._state.social_registry.get_villager_interactions(
            str(villager.get_id())
        )

        if not interactions:
            return "None"

        interaction_parts = []
        for interaction in interactions:
            # Determine villager's role in this interaction
            if interaction.villager1_id == str(villager.get_id()):
                role = "initiator"
                other_id = interaction.villager2_id
            else:
                role = "target"
                other_id = interaction.villager1_id

            # Format the interaction summary
            status = "started" if interaction.started else "pending"
            interaction_parts.append(f"{other_id}({role},{status})")

        return ", ".join(interaction_parts)

    # ============================================================================
    # RECENT INTERACTIONS METHODS
    # ============================================================================

    def _get_recent_interactions_summary(self) -> str:
        """Get a summary of the 5 most recent social interactions."""
        if not self._recent_interactions:
            return "No recent social interactions"

        summary = f"Recent social interactions (last 5):"
        for interaction in self._recent_interactions[-5:]:  # Get last 5
            summary += (
                f"\n  - {interaction['villager1_id']} ↔ {interaction['villager2_id']}"
            )
            summary += f" (Compat: {interaction['compatibility']:.3f})"
            summary += f" | Started: {interaction['start_time']} min"
            summary += f" | Duration: {interaction['duration']} min"
            summary += f" | Opinion change: {interaction['opinion_change']:+d}"

        return summary

    # ============================================================================
    # UTILITY METHODS
    # ============================================================================

    def _ensure_log_directory(self):
        """Ensure the logs directory exists."""
        os.makedirs(os.path.dirname(self._log_file), exist_ok=True)

    def _write_log(self, log_lines):
        """Write log lines to the log file."""
        try:
            with open(self._log_file, "w") as f:
                f.write("\n".join(log_lines))
        except Exception as e:
            debug_log(f"Warning: Could not write to social log: {e}")
