from typing import Dict, Set
from custom_logging import debug_log
from default_world_map import default_world_map
from map_items.map_item_base import MapItemBase
from utils import Coords
from world_types import Terrain
from occupied_locs import OccupiedLocs

class WorldMap:
    def __init__(self):
        self.map = default_world_map
        self.occupied_locs = OccupiedLocs()

    def get_height(self):
        return len(self.map)
    
    def get_width(self):
        return len(self.map[0])

    def is_valid_loc(self, loc: Coords) -> bool:
        if loc[0] < 0 or loc[1] < 0:
            return False
        if loc[0] >= len(self.map[0]) or loc[1] > len(self.map):
            return False
        return True
    
    def is_free_land_loc_for(self, item: MapItemBase, loc: Coords) -> bool:
        if not self.is_valid_loc(loc):
            return False
        if not self.occupied_locs.is_free_for(item, [loc]):
            return False
        return self.map[loc[1]][loc[0]] == Terrain.GRASS
    
