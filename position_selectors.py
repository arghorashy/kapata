# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations 
from typing import TYPE_CHECKING
from world_types import Terrain
from utils import Coords
import math

# Needed to avoid circular dependencies due to type hints.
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

def get_tree_positions(state: State):
    pos = set()
    map = state.map.map
    for ii, row in enumerate(map):
        for jj, col in enumerate(row):
            if col == Terrain.TREE:
                pos.add((jj, ii))
    return pos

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
    closest = None
    distance = float('inf')
    for water_pos in all_water_pos:
        dist = math.dist(loc, water_pos)
        if dist < distance:
            distance = dist
            closest = water_pos
    if closest == None:
        raise Exception()
    return closest
