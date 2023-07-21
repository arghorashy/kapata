import sys
from map_item_selectors import get_map_items_by_type, get_static_map_items
from utils import nonethrows
from world_state import State
from colorist import ColorRGB, BgColorRGB
from world_types import Terrain
from multi_canvas import MultiCanvas
from villager import Villager

water = ColorRGB(70, 130, 180)
grass = ColorRGB(70, 180, 130)

RIGHT_PANEL_WIDTH_OUTSIDE = 25
RIGHT_PANEL_WIDTH_INSIDE = RIGHT_PANEL_WIDTH_OUTSIDE - 2


class Renderer:
    def __init__(self, state: State):
        self.nothing_rendered = True
        self.state = state
        state.clock.on_quarter_tick(
            self.render, 
            True, # with_args
        )
        state.clock.on_tick(self.clear_cache)

        self.canvas_cache = None

    def render(self, timestep):
        map = self.state.map.map
        canvas = self.get_canvas()
        if not self.nothing_rendered:
            # Add 1 to account for the fact that an extra line gets printed.
            delete_lines(len(map) + 1)
        else:
            self.nothing_rendered = False
        if timestep % 0.5 == 0:
            print(canvas.to_string(0))
        else:
            print(canvas.to_string(1))

    def get_canvas(self) -> MultiCanvas:
        if self.canvas_cache is None:
            return self.build_canvas()
        return nonethrows(self.canvas_cache, 'canvas_cache should be non-None.')

    def clear_cache(self):
        self.canvas_cache = None

    def build_canvas(self) -> MultiCanvas:
        map = self.state.map
        self.canvas_cache = MultiCanvas(
            map.get_width() + RIGHT_PANEL_WIDTH_OUTSIDE,
            map.get_height(),
            2,  # number of canvases
        )
        self.render_background()
        self.render_static_items()
        self.render_villager_overlay()
        self.render_right_panel()
        return self.canvas_cache

    def render_background(self):
        map = self.state.map
        canvas = self.get_canvas()
        for ii, row in enumerate(map.map):
            for jj, col in enumerate(row):
                colour = get_colour(col)
                char = get_char(col)
                canvas.set_cell(
                    (jj, ii),
                    f"{colour}{char}{colour.OFF}",
                    [0, 1]
                )

    def render_static_items(self):
        items = get_static_map_items(self.state)
        canvas = self.get_canvas()
        for item in items:
            canvas.render_char_map(
                item.get_loc(),
                item.render(),
                [0,1]
            )

    def render_villager_overlay(self):
        map = self.state.map
        canvas = self.get_canvas()
        villagers = get_map_items_by_type(self.state, Villager)
        for villager in villagers.values():
            canvas.render_char_map(
                villager.get_loc(), 
                villager.render(), 
                [1],
            )

    def render_right_panel(self):
        map = self.state.map
        canvas = self.get_canvas()
        canvas.render_box(
            map.get_width(),
            0,
            RIGHT_PANEL_WIDTH_OUTSIDE,
            map.get_height(),
            [0, 1],
        )

        resource_infos = self.state.storage.get_resource_info()
        for ii, ri in enumerate(resource_infos):
            canvas.render_string(
                (map.get_width() + 2, 1 + ii),
                ri['list_entry'],
                [0,1]
            )


def get_colour(terrain):
    if terrain == Terrain.GRASS:
        return grass
    elif terrain == Terrain.WATER:
        return water
    raise Exception()


def get_char(terrain):
    if terrain == Terrain.GRASS:
        return '~'
    elif terrain == Terrain.WATER:
        return '~'


def delete_lines(n):
    for i in range(0, n):
        delete_last_line()


def delete_last_line():
    "Deletes the last line in the STDOUT"
    # cursor up one line
    sys.stdout.write('\x1b[1A')
    # delete last line
    sys.stdout.write('\x1b[2K')
