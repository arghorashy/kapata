import random
import math
from position_selectors import get_closest_water_position, get_tree_positions, get_valid_positions
from world_types import Terrain
from map_item_base import MapItemBase
from utils import sign, add_coords, Coords


class Villager(MapItemBase):
    def __init__(self, state, x, y):
        super().__init__(state, x, y)
        self._thirst = 0
        self._state.clock.on_tick(self._vibe)
        self._jobs = []

    def get_loc(self) -> Coords:
        return self._loc
    
    def get_jobs(self): 
        return self._jobs
    
    def add_job(self, coords: Coords):
        self._jobs.append(coords)

    def _vibe(self, timestep):
        if self._thirst > 80:
            self._drink()
            return
        if len(self._jobs) == 0:
            self.random_walk()
        else:
            self.cut_down_tree(self._jobs[0])

    def execute_walk(self, newloc):
        self._loc = newloc
        self._thirst += 5 * random.uniform(0, 1)

    def random_walk(self):
        valid_pos = get_valid_positions(self._state)
        while True:
            loc = self._loc
            dx = round(random.uniform(-1, 1))
            dy = round(random.uniform(-1, 1))
            new_pos = add_coords(loc, (dx, dy))
            if new_pos in valid_pos:
                self.execute_walk(new_pos)
                break

    def _drink(self):
        water_pos = get_closest_water_position(self._state, self._loc)
        loc = self._loc
        dx = water_pos[0] - loc[0]
        dy = water_pos[1] - loc[1]

        if (dx <= 1) and (dy <= 1):
            self._thirst = 0
            return
        dir = (sign(dx), sign(dy))
        self.walk_towards(dir)

    def walk_towards(self, dir):
        valid_pos = get_valid_positions(self._state)
        newloc = add_coords(self._loc, dir)
        if newloc in valid_pos:
            self.execute_walk(newloc)

    def walk_to_tree(self, coords: Coords):
        #tree_locs = get_tree_positions(self._state)
        tree_loc = coords
        dir = (sign(tree_loc[0]-self._loc[0]), sign(tree_loc[1]-self._loc[1]))
        if dir[0] == 0 and dir[1] == 0:
            return True
        self.walk_towards(dir)
        return False

    def cut_down_tree(self, coords: Coords):
        if not self.walk_to_tree(coords):
            return
        map = self._state.map.map
        self._thirst += 20 * random.uniform(0, 1)
        map[self._loc[1]][self._loc[0]] = Terrain.GRASS
        self._jobs.pop()
