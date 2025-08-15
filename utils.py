# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

import math
from math import dist as math_dist
from random import uniform as random_uniform
from typing import TYPE_CHECKING, TypeAlias, TypeVar

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from map_items.map_item_base import MapItemBase

Coords: TypeAlias = tuple[int, int]
CharMap: TypeAlias = list[list[str]]

TMapItemBase = TypeVar("TMapItemBase", bound="MapItemBase")
TType = TypeVar("TType")


def sign(num):
    if num == 0:
        return 0
    return -1 if num < 0 else 1


def add_coords(coords1: Coords, coords2: Coords) -> Coords:
    return (coords1[0] + coords2[0], coords1[1] + coords2[1])


def are_coords_equal(coords1: Coords, coords2: Coords) -> bool:
    return coords1[0] == coords2[0] and coords1[1] == coords2[1]


def are_coords_adjacent(coords1: Coords, coords2: Coords) -> bool:
    dx = abs(coords1[0] - coords2[0])
    dy = abs(coords1[1] - coords2[1])
    return dx <= 1 and dy <= 1


def manhattan_distance(coords1: Coords, coords2: Coords) -> int:
    """Calculate Manhattan distance between two coordinate tuples."""
    dx = abs(coords1[0] - coords2[0])
    dy = abs(coords1[1] - coords2[1])
    return dx + dy


def get_direction(src: Coords, dest: Coords) -> Coords:
    dx = sign(dest[0] - src[0])
    dy = sign(dest[1] - src[1])
    return (dx, dy)


def nonethrows(v: TType | None, msg=None) -> TType:
    if v is None:
        message = msg if msg is not None else "Unexpected none."
        raise TypeError(message)
    return v


def get_closest(src: Coords, dests: list[Coords]) -> Coords:
    if len(dests) == 0:
        raise IndexError()
    closest = None
    distance = float("inf")
    for dest in dests:
        dist = math_dist(src, dest)
        if dist < distance:
            distance = dist
            closest = dest
    if closest == None:
        raise Exception()
    return closest


def get_closest_map_item(
    ref_loc: Coords, items: list[TMapItemBase]
) -> TMapItemBase | None:
    if len(items) == 0:
        return None
    closest = None
    distance = float("inf")
    for item in items:
        dist = math_dist(ref_loc, item.get_loc())
        if dist < distance:
            distance = dist
            closest = item
    if closest == None:
        raise Exception()
    return closest


def calc_success_by_percentage(chance_of_success: float) -> bool:
    roll = random_uniform(0, 1)
    return roll < chance_of_success


def get_locs_n_spaces_away(coords: Coords, width: int, height: int, n: int):
    locs = set()
    x = coords[0]
    y = coords[1]
    # For an item represented by i's, the goal here is to capture the cells
    # marked by X:
    #
    # xxxx
    # xiix
    # xiix
    # xxxx
    for ii in range(x - n, x + width + n):
        locs.add((ii, y - n))
        locs.add((ii, y + n))
    for jj in range(y - n, y + height + n):
        locs.add((x - n, jj))
        locs.add((x + n, jj))
    return locs


def clamp(n: float, min: float, max: float) -> float:
    if n < min:
        return min
    elif n > max:
        return max
    else:
        return n


def get_scurve_value(
    x: float, min: float = 1, max: float = 1, x_for_halfway: float = 0.5
) -> float:
    """
    Returns a value between min and max based on the input x.
    The curve is a sigmoid function that starts at min, ends at max, and
    passes through (x_for_halfway, (min + max) / 2).
    """
    return min + (max - min) / (1 + math.exp(-(x - x_for_halfway)))
