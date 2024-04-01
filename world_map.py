from default_world_map import default_world_map
from utils import Coords

class WorldMap:
    def __init__(self):
        self.map = default_world_map
        self.occupied_locs = set()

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