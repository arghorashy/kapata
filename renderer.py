import sys
from map_item_selectors import get_map_items_by_coords
from world_state import State
from colorist import ColorRGB, BgColorRGB
from world_types import Terrain
from canvas import Canvas
from villager import Villager

water = ColorRGB(70, 130, 180)
grass = ColorRGB(70, 180, 130)
tree = ColorRGB(5, 97, 23)

class Renderer:
    def __init__(self, state: State):
        self.nothing_rendered = True
        self.state = state
        state.clock.on_quarter_tick(self.render)
        state.clock.on_tick(self.clear_cache)

        self.passive_canvas_cache = None
        self.active_canvas_cache = None

    def render(self, timestep):
        map = self.state.map.map
        maps = self.get_maps()
        if not self.nothing_rendered:
            # Add 1 to account for the fact that an extra line gets printed.
            delete_lines(len(map) + 1)
        else:
            self.nothing_rendered = False
        if timestep % 0.5 == 0:
            print(maps[1].to_string())
        else:
            print(maps[0].to_string())     
              

    def get_maps(self):
        if self.passive_canvas_cache is None or self.active_canvas_cache is None:
            self.build_passive_map()
            self.build_active_map(self.passive_canvas_cache)
            self.render_overlay()
        if self.passive_canvas_cache is None or self.active_canvas_cache is None:
            raise Exception()
        return (self.passive_canvas_cache, self.active_canvas_cache)

    def clear_cache(self, timestep):
        self.passive_canvas_cache = None
        self.active_canvas_cache = None

    def build_passive_map(self):
        map = self.state.map
        self.passive_canvas_cache = Canvas(map.get_width(), map.get_height())
        for ii, row in enumerate(map.map):
            for jj, col in enumerate(row):
                colour = get_colour(col)
                char = get_char(col)
                self.passive_canvas_cache.set_cell(
                    (jj, ii),
                    f"{colour}{char}{colour.OFF}",
                )

    def build_active_map(self, passive_canvas):
        self.active_canvas_cache = passive_canvas.copy()
        lookup = get_map_items_by_coords(self.state)
        for loc, item in lookup.items():
            if isinstance(item, Villager):
                self.active_canvas_cache.set_cell(loc, 'X')
                
    def render_overlay(self):
        maps = self.get_maps()
        maps[0].render_box(0, 0, 15, 3)
        maps[1].render_box(0, 0, 15, 3)

def get_colour(terrain):
    if terrain == Terrain.GRASS:
        return grass
    elif terrain == Terrain.WATER:
        return water
    elif terrain == Terrain.TREE:
        return tree
    raise Exception()
    
def get_char(terrain):
    if terrain == Terrain.GRASS:
        return '~'
    elif terrain == Terrain.WATER:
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

