from typing import TypeAlias


Coords: TypeAlias = tuple[int, int]

def sign(num):
    if (num == 0):
        return 0
    return -1 if num < 0 else 1

def add_coords(coords1: Coords, coords2: Coords) -> Coords:
    return (coords1[0] + coords2[0], coords1[1] + coords2[1])
