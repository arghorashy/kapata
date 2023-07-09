from enum import Enum
from default_world_map import default_world_map

class WorldMap:
    def __init__(self):
        self.map = default_world_map

    def get_height(self):
        return len(self.map)
    
    def get_width(self):
        return len(self.map[0])