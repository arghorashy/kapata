"""
Personality system for villagers.
Handles personality generation and compatibility calculation.
"""

import random
from typing import Dict, List, Tuple


class Personality:
    """Represents a villager's personality as a 16-bit binary number."""

    def __init__(self, personality_value: int = None):
        if personality_value is None:
            # Generate random personality
            self.value = random.randint(0, 65535)
        else:
            self.value = personality_value & 0xFFFF  # Ensure 16-bit

    def get_base_openness(self) -> float:
        """Get the base desire to socialize from 0.0 to 1.0 (0 = very closed, 1 = very open)."""
        ones_count = bin(self.value).count("1")
        # Normalize to 0.0 to 1.0 based on number of 1s in binary representation
        return ones_count / 16.0

    def get_compatibility_with(self, other: "Personality") -> float:
        """Calculate compatibility with another personality (0.0 to 1.0)."""
        # XOR the two personalities
        xor_result = self.value ^ other.value
        # Count 1s in result (more 1s = less compatible)
        ones_count = bin(xor_result).count("1")
        # Convert to compatibility (0 = least compatible, 1 = most compatible)
        compatibility = 1.0 - (ones_count / 16.0)
        return compatibility

    def get_willingness_to_socialize(self, time_since_last_socialization: int) -> float:
        """Get current willingness to socialize considering time since last interaction."""
        # Base openness from personality
        base_willingness = self.get_base_openness()

        # Time factor: willingness grows over time without socialization
        # Max 3x multiplier to prevent it from becoming too dominant
        time_multiplier = min(3.0, 1.0 + (time_since_last_socialization / 1000))

        return base_willingness * time_multiplier

    def __repr__(self) -> str:
        return f"Personality({self.value:016b})"


class SocialOpinion:
    """Tracks one villager's opinion of another villager."""

    def __init__(self, target_id: int):
        self.target_id = target_id
        self.score = 0  # -100 to 100
        self.last_interaction_time = 0

    def adjust_opinion(self, change: int):
        """Adjust opinion score, clamping to -100 to 100 range."""
        self.score = max(-100, min(100, self.score + change))

    def __repr__(self) -> str:
        return f"Opinion(target={self.target_id}, score={self.score})"
