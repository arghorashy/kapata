from typing import TypeAlias, TypeVar
from math import dist as math_dist
from random import uniform as random_uniform

Coords: TypeAlias = tuple[int, int]
CharMap: TypeAlias = list[list[str]]
TType = TypeVar('TType')

def sign(num):
    if (num == 0):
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

def get_direction(src: Coords, dest: Coords) -> Coords:
    dx = sign(dest[0] - src[0])
    dy = sign(dest[1] - src[1])
    return (dx, dy)

def nonethrows(v: TType | None, msg = None) -> TType:
    if v is None:
        message = msg if msg is not None else 'Unexpected none.'
        raise TypeError(message)
    return v

def get_closest(src: Coords, dests: list[Coords]) -> Coords:
    closest = None
    distance = float('inf')
    for dest in dests:
        dist = math_dist(src, dest)
        if dist < distance:
            distance = dist
            closest = dest
    if closest == None:
        raise Exception()
    return closest

def calc_success_by_percentage(chance_of_success: float) -> bool:
    roll = random_uniform(0,1)
    return roll < chance_of_success