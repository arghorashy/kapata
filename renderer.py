import sys
from world_state import State
from colorist import ColorRGB, BgColorRGB
from world_types import Terrain

water = ColorRGB(70, 130, 180)
grass = ColorRGB(70, 180, 130)
tree = ColorRGB(5, 97, 23)

class Renderer:
    def __init__(self, state: State):
        self.nothing_rendered = True
        self.state = state
        state.clock.on_quarter_tick(self.render)
        state.clock.on_tick(self.clear_cache)

        self.passive_map_cache = None
        self.active_map_cache = None

    def render(self, timestep):
        map = self.state.map.map
        maps = self.get_maps()
        if not self.nothing_rendered:
            # Add 1 to account for the fact that an extra line gets printed.
            delete_lines(len(map) + 1)
        else:
            self.nothing_rendered = False
        if timestep % 0.5 == 0:
            print(maps[1])
        else:
            print(maps[0])       

    def get_maps(self):
        if self.passive_map_cache is None or self.active_map_cache is None:
            self.build_passive_map()
            self.build_active_map()
        return (self.passive_map_cache, self.active_map_cache)

    def clear_cache(self, timestep):
        self.passive_map_cache = None
        self.active_map_cache = None

    def build_passive_map(self):
        map = self.state.map.map
        content = ""
        for row in map:
            for col in row:
                colour = get_colour(col)
                char = get_char(col)
                content += f"{colour}{char}{colour.OFF}"
            content += '\n'
        self.passive_map_cache = content

    def build_active_map(self):
        map = self.state.map.map
        lookup = self.get_map_items_by_coords()
        content = ""
        for ii, row in enumerate(map):
            for jj, col in enumerate(row):
                coord = (jj, ii)
                if coord in lookup:
                    content += 'X'
                    continue
                colour = get_colour(col)
                char = get_char(col)
                content += f"{colour}{char}{colour.OFF}"
            content += '\n'
        self.active_map_cache = content

    def get_map_items_by_coords(self):
        lookup = dict()
        for villager in self.state.map_items.values():
            lookup[villager.get_loc()] = villager
        return lookup

def get_colour(terrain):
    if terrain == Terrain.GRASS:
        return grass
    elif terrain == Terrain.WATER:
        return water
    elif terrain == Terrain.TREE:
        return tree
    raise Exception()
    
def get_char(terrain):
    if terrain == Terrain.GRASS or terrain == Terrain.WATER:
        return '~'
    elif terrain == Terrain.TREE:
        return 'T'
        

def delete_lines(n):
    for i in range(0, n):
        delete_last_line()

def delete_last_line():
    "Deletes the last line in the STDOUT"
    # cursor up one line
    sys.stdout.write('\x1b[1A')
    # delete last line
    sys.stdout.write('\x1b[2K')

