# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from world_types import Terrain
from utils import Coords, get_closest

# Needed to avoid circular depen
# dencies due to type hints.
if TYPE_CHECKING:
    from world_state import State
    

def get_valid_positions(state: State):
    valid_pos = set()
    map = state.map.map
    for ii, row in enumerate(map):
        for jj, col in enumerate(row):
            if col != Terrain.WATER:
                valid_pos.add((jj, ii))
    return valid_pos

def get_water_positions(state: State):
    pos = set()
    map = state.map.map
    for ii, row in enumerate(map):
        for jj, col in enumerate(row):
            if col == Terrain.WATER:
                pos.add((jj, ii))
    return pos

def get_closest_water_position(state: State, loc: Coords):
    all_water_pos = get_water_positions(state)
    return get_closest(loc, list(all_water_pos))

