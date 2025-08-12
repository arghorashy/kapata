from datetime import datetime
import os
from typing import Dict

from custom_logging import debug_log
from map_items.villager import Villager
from state_selectors.map_item_selectors import get_map_items_by_type
from world_state import State


class SocialDebugger:
    """Debug utility for monitoring social dynamics in real-time."""

    def __init__(self, state: State, social_manager=None):
        self._state = state
        self._social_manager = social_manager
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
            f"Unassigned social jobs: {self._count_unassigned_social_jobs()}",
            f"Total unassigned jobs: {len(self._state.jobs.get_unassigned_jobs())}",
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
        time_since_last_social = current_time - villager.last_social_time
        current_activity = self._state.activities.get_activity(villager) or "idle"
        base_openness = villager.personality.get_base_openness()
        current_willingness = villager.personality.get_willingness_to_socialize(
            time_since_last_social
        )

        lines = [
            f"Villager {villager.get_id()}:",
            f"  Current activity: {current_activity}",
            f"  Base openness: {base_openness:.3f}",
            f"  Time since last social: {time_since_last_social} minutes",
            f"  Likelihood to create job / job: {self._get_social_job_info(villager, current_willingness)}",
            f"  Current willingness: {current_willingness:.3f}",
            f"  Social job priority vs. curr job priority: {self._get_relative_job_priorities(villager)}",
            f"  Social opinions: {self._get_opinion_summary(villager)}",
            f"  Compatibility: {self._get_compatibility_summary(villager, all_villagers)}",
        ]
        return "\n".join(lines)

    def _get_opinion_summary(self, villager: Villager) -> str:
        """Get a summary of villager's opinions of others."""
        if not villager.social_opinions:
            return "No opinions yet"

        opinions = []
        for target_id, opinion in villager.social_opinions.items():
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

            compatibility = villager.personality.get_compatibility_with(
                other_villager.personality
            )
            compatibilities.append(f"{other_id}:{compatibility:.3f}")

        # Sort alphabetically by other_id
        compatibilities.sort()
        return ", ".join(compatibilities)

    # ============================================================================
    # SOCIAL JOB ANALYSIS METHODS
    # ============================================================================

    def _get_social_jobs(self, villager: Villager):
        """Get all social jobs involving this villager."""
        jobs = []
        villager_id = villager.get_id()

        # Check all jobs to find social jobs involving this villager
        all_jobs = self._state.jobs.get_jobs()
        for job in all_jobs:
            if hasattr(job, "villager1_id") and hasattr(job, "villager2_id"):
                # This is a social job
                jobs.append((job, job.villager1_id, job.villager2_id))

        return jobs

    def _get_social_job_info(
        self, villager: Villager, current_willingness: float
    ) -> str:
        """Get information about villager's social job status or likelihood to create one."""
        villager_id = villager.get_id()
        jobs = self._get_social_jobs(villager)

        # Check if villager is already in a social job
        for job in jobs:
            if job[1] == villager_id:
                return f"Socializing with Villager {job[2]} (initiator)"
            elif job[2] == villager_id:
                return f"Socializing with Villager {job[1]} (partner)"

        # Calculate likelihood to create a new social job
        if self._social_manager:
            should_socialize_likelihood = (
                self._social_manager.calculate_socialize_likelihood(current_willingness)
            )
            return f"{should_socialize_likelihood:.3f} ({should_socialize_likelihood*100:.1f}%)"
        else:
            return "Social Manager not available"

    def _get_relative_job_priorities(self, villager: Villager) -> str:
        """Compare social job priority with current job priority."""
        villager_id = villager.get_id()
        jobs = self._get_social_jobs(villager)

        for job in jobs:
            if job[1] == villager_id:
                if job[0]._villager == villager:
                    return "Social job in progress."
                else:
                    social_job_priority = job[0].get_effective_priority()
                    curr_job = villager.get_nullable_job()
                    if curr_job is None:
                        other_job_priority = "None"
                    else:
                        other_job_priority = curr_job.get_effective_priority()
                    return f"{social_job_priority} / {other_job_priority}"
        return "No social job."

    def _count_unassigned_social_jobs(self) -> int:
        """Count how many unassigned social jobs exist."""
        unassigned_jobs = self._state.jobs.get_unassigned_jobs()
        count = 0
        for job in unassigned_jobs:
            if hasattr(job, "villager1_id") and hasattr(job, "villager2_id"):
                count += 1
        return count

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
