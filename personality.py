"""
Personality system for villagers.
Handles personality generation and compatibility calculation.
"""

import random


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
