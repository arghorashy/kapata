import random
import math
from world_types import Terrain

class Villager:
    def __init__(self, state, id, x, y):
        self.state = state
        self.id = id
        self.loc = (x, y)
        self.state.clock.on_tick(self.vibe) 
        self.water_need = 100

    def execute_walk(self, newloc):
        self.loc = newloc
        self.water_need -= 5 * random.uniform(0, 1)

    def random_walk(self):
        valid_pos = self.get_valid_positions()
        while True:
            dx = random.uniform(-1,1)
            dy = random.uniform(-1,1)
            new_pos = (self.loc[0] + round(dx), self.loc[1] + round(dy))
            if new_pos in valid_pos:
                self.execute_walk(new_pos)
                break

    def vibe(self, timestep):
        if self.water_need < 20:
            self.drink()
            return
        tree_locs = self.get_tree_positions()
        if len(tree_locs) == 0:
            self.random_walk()
        else:
            self.cut_down_tree()

    def drink(self):
        water_pos = self.get_closest_water_position()
        dx = water_pos[0]-self.loc[0]
        dy = water_pos[1]-self.loc[1]
        
        if (dx <= 1) and (dy <= 1):
            self.water_need = 100
            return
        dir = (sign(dx), sign(dy))
        self.walk_towards(dir)

    def walk_towards(self, dir):
        valid_pos = self.get_valid_positions()
        newloc = (self.loc[0] + dir[0], self.loc[1] + dir[1])
        if newloc in valid_pos:
            self.execute_walk(newloc)

    def walk_to_tree(self):
        tree_locs = self.get_tree_positions()
        tree_loc = next(iter(tree_locs))
        dir = (sign(tree_loc[0]-self.loc[0]), sign(tree_loc[1]-self.loc[1]))
        if dir[0] == 0 and dir[1] == 0:
            return True
        self.walk_towards(dir)
        return False

    def cut_down_tree(self):
        if not self.walk_to_tree():
            return
        map = self.state.map.map
        self.water_need -= 20 * random.uniform(0, 1)
        map[self.loc[1]][self.loc[0]] = Terrain.GRASS

    def get_valid_positions(self):
        valid_pos = set()
        map = self.state.map.map 
        for ii, row in enumerate(map):
            for jj, col in enumerate(row):
                if col != Terrain.WATER:
                    valid_pos.add((jj, ii))
        return valid_pos
    
    def get_tree_positions(self):
        pos = set()
        map = self.state.map.map 
        for ii, row in enumerate(map):
            for jj, col in enumerate(row):
                if col == Terrain.TREE:
                    pos.add((jj, ii))
        return pos
    
    def get_water_positions(self):
        pos = set()
        map = self.state.map.map 
        for ii, row in enumerate(map):
            for jj, col in enumerate(row):
                if col == Terrain.WATER:
                    pos.add((jj, ii))
        return pos
    
    def get_closest_water_position(self):
        all_water_pos = self.get_water_positions()
        closest = None
        distance = float('inf')
        for water_pos in all_water_pos:
            dist = math.dist(self.loc, water_pos)
            if dist < distance:
                distance = dist
                closest = water_pos
        if closest == None:
            raise Exception()
        return closest

        
    
def sign(num):
    if (num == 0):
        return 0
    return -1 if num < 0 else 1
                    

