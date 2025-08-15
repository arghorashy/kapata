"""
Social utility functions for social calculations and partner selection.
"""

import random
from typing import TYPE_CHECKING

from map_items.villager import Villager
from personality import SocialOpinion
from state_selectors.map_item_selectors import get_map_items_by_type
from utils import get_scurve_value, manhattan_distance

if TYPE_CHECKING:
    from world_state import State

# Base interaction time in minutes
INTERACTION_DURATION_BASE = 15


def find_best_social_partner(state: "State", villager: "Villager") -> "Villager":
    """Find the best social partner for a villager using weighted probabilities."""

    potential_partners = []
    current_time = state.clock.get_time()

    all_villagers = get_map_items_by_type(state, Villager)

    for other_id, other_villager in all_villagers.items():
        if other_villager == villager:
            continue

        # Check if other villager is busy with social interactions
        # Only exclude villagers who are initiators or in started interactions
        if state.social_registry.is_villager_busy_with_social(str(other_id)):
            continue

        # Calculate distance factor (closer = higher chance)
        # Up to 3 tiles away, full score, then drops off
        distance = manhattan_distance(villager.get_loc(), other_villager.get_loc())
        distance_factor = 1
        if distance > 2:
            distance_factor = 1 - get_scurve_value(distance - 2, 0, 1, 5)

        # Other villager's willingness to socialize
        # Let'S make the range 0.8 to 1.2 to make this a smaller factor
        other_social_need = 0.8 + (other_villager.social_instinct.social_need * 0.4)

        # Compatibility factor
        compatibility = villager.social_instinct.personality.get_compatibility_with(
            other_villager.social_instinct.personality
        )

        # Opinion factor (how much they like/dislike the other villager)
        opinion_factor = 1.0
        if (
            hasattr(villager, "social_opinions")
            and other_villager.get_id() in villager.social_opinions
        ):
            opinion = villager.social_opinions[other_villager.get_id()]
            # Convert -100 to 100 range to 0 to 1 range
            opinion_factor = (opinion.score + 100) / 200.0

        # Calculate final probability for this partner
        final_probability = (
            distance_factor * other_social_need * compatibility * opinion_factor
        )
        potential_partners.append((other_villager, final_probability))

    if not potential_partners:
        return None

    # Use weighted random selection based on probabilities
    total_probability = sum(prob for _, prob in potential_partners)
    if total_probability <= 0:
        return None

    # Pick a partner based on weighted probabilities
    random_value = random.uniform(0, total_probability)
    current_sum = 0

    for partner, probability in potential_partners:
        current_sum += probability
        if random_value <= current_sum:
            return partner

    # Fallback to random selection if something goes wrong
    return random.choice(list(potential_partners))[0]


def calculate_interaction_duration_for_villagers(
    villager1: "Villager", villager2: "Villager"
) -> int:
    """Calculate how long a social interaction should last between two villagers."""
    # Base duration from personality compatibility
    compatibility = villager1.social_instinct.personality.get_compatibility_with(
        villager2.social_instinct.personality
    )

    # Compatibility affects duration: higher compatibility = longer interaction
    # Range: 0.5 to 1.5x base duration
    compatibility_multiplier = 0.5 + compatibility

    # Personality openness affects duration
    openness1 = villager1.social_instinct.personality.get_base_openness()
    openness2 = villager2.social_instinct.personality.get_base_openness()
    average_openness = (openness1 + openness2) / 2.0

    # Openness multiplier: 0.5 to 1.5
    openness_multiplier = 0.5 + average_openness

    # Let's add a normally distributed random factor to the duration
    random_factor = max(0.1, random.gauss(1, 0.3))

    # Calculate final duration
    base_duration = INTERACTION_DURATION_BASE
    final_duration = int(
        base_duration * compatibility_multiplier * openness_multiplier * random_factor
    )

    return final_duration


def calculate_opinion_change_for_villagers(
    villager1: "Villager", villager2: "Villager", duration: int
) -> int:
    """Calculate how much a villager's opinion of another should change after an interaction."""
    # Base opinion change from compatibility
    compatibility = villager1.social_instinct.personality.get_compatibility_with(
        villager2.social_instinct.personality
    )

    # Compatibility affects opinion change: higher compatibility = more positive change
    compatibility_factor = (compatibility) * 30 - 15  # -15 to +15

    # Duration affects opinion change: longer interaction = more change
    # Range: 0.5x to 1.5x
    duration_multiplier = duration / 10.0

    # Personality openness affects opinion change
    openness1 = villager1.social_instinct.personality.get_base_openness()
    openness2 = villager2.social_instinct.personality.get_base_openness()
    average_openness = (openness1 + openness2) / 2.0

    # Openness multiplier: 0.8 to 1.2x
    openness_multiplier = 0.8 + (average_openness * 0.4)

    # Calculate base opinion change
    base_change = compatibility_factor
    base_final_change = int(base_change * duration_multiplier * openness_multiplier)

    # Apply current opinion influence
    current_opinion = villager1.social_instinct.social_opinions.get(villager2.get_id())
    if current_opinion:
        opinion_influence = current_opinion.score / 10
        base_final_change = int(base_final_change + opinion_influence)

    # Let's add a normally distributed random factor
    random_modifier = max(0, random.gauss(0, 3 + abs(base_final_change) / 3))
    base_final_change += random_modifier

    # Apply resistance based on current opinion
    current_opinion = villager1.social_instinct.social_opinions.get(villager2.get_id())
    if current_opinion:
        resistance_multiplier = calculate_opinion_resistance(
            current_opinion.score, base_final_change
        )
        final_change = int(base_final_change * resistance_multiplier)
    else:
        # No existing opinion, so no resistance
        final_change = base_final_change

    # Ensure reasonable bounds (-10 to +15)
    return final_change


def calculate_opinion_resistance(current_opinion: int, proposed_change: int) -> float:
    """
    Calculate resistance multiplier for opinion changes.

    We want to create some resistance to opinion of people getting to the extremes.

    Args:
      current_opinion: Current opinion score (-100 to 100)
      proposed_change: The proposed change to the opinion

    Returns:
      Multiplier between 0.0 and 1.0, where 1.0 = no resistance, 0.0 = complete resistance
    """
    # No resistance within neutral zone (-50 to +50)
    if -50 <= current_opinion <= 50:
        return 1.0

    # Calculate resistance only when moving away from 0
    if current_opinion > 50 and proposed_change > 0:
        # Positive opinion, trying to make it more positive
        # Resistance increases linearly from 50 to 100
        distance_from_neutral = current_opinion - 50
        resistance_strength = distance_from_neutral / 50.0  # 0.0 to 1.0
        return 1.0 - (resistance_strength * 0.9)  # Max 90% resistance at 100

    elif current_opinion < -50 and proposed_change < 0:
        # Negative opinion, trying to make it more negative
        # Resistance increases linearly from -50 to -100
        distance_from_neutral = abs(current_opinion) - 50
        resistance_strength = distance_from_neutral / 50.0  # 0.0 to 1.0
        return 1.0 - (resistance_strength * 0.9)  # Max 90% resistance at -100

    else:
        # Moving toward 0 (moderating opinion) - no resistance
        return 1.0


def record_interaction(
    debugger,
    villager1_id: str,
    villager2_id: str,
    compatibility: float,
    start_time: int,
    duration: int,
    opinion_change: int,
):
    """Record a social interaction for debugging purposes."""
    if debugger:
        debugger.record_interaction(
            villager1_id=villager1_id,
            villager2_id=villager2_id,
            compatibility=compatibility,
            start_time=start_time,
            duration=duration,
            opinion_change=opinion_change,
        )
