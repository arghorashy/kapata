import sys
from cursor_mgr import CursorMgr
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
        state.clock.on_rerender_for_user_input(
            self.render_with_updates, 
        )
        state.clock.on_quarter_tick(
            self.render, 
            True, # with_args
        )
        state.clock.on_tick(self.prepare_for_new_state)
        
        self._prev_canvas = self.build_empty_canvas()
        self._next_canvas = None

        map = self.state.map
        self._cursor = CursorMgr()
        self._cursor.print_lns(len(map.map) + 1)

        self._last_rendered = self._prev_canvas.get_canvas(0)

    def render_with_updates(self, timestep):
        self.prepare_for_new_state()
        self.render(timestep)

    def render(self, timestep):
        canvas = self.get_canvas()
        last_rendered = self._last_rendered
        canvas_to_render = canvas.get_canvas(0) if timestep % 0.5 < 0.25 else canvas.get_canvas(1)

        for jj in range(0, len(canvas_to_render)):
            render_row = canvas_to_render[jj]
            for ii in range(0, len(render_row)):
                render_char = render_row[ii]
                reference_char = last_rendered[jj][ii]
                if render_char == reference_char:
                    continue
                self._cursor.print_at(ii + 1, jj + 1, render_char)
        self._cursor.flush()
        self._last_rendered = canvas_to_render

    def get_canvas(self) -> MultiCanvas:
        if self._next_canvas is None:
            return self.build_canvas()
        return nonethrows(self._next_canvas, 'canvas_cache should be non-None.')

    def prepare_for_new_state(self):
        if self._next_canvas is not None:
            self._prev_canvas = self._next_canvas.duplicate()
            self._next_canvas = None

    def build_empty_canvas(self) -> MultiCanvas:
        map = self.state.map
        return MultiCanvas(
            map.get_width() + RIGHT_PANEL_WIDTH_OUTSIDE,
            map.get_height() + 1, # Add one row at the bottom for user input
            2,  # number of canvases
        )

    def build_canvas(self) -> MultiCanvas:
        self._next_canvas = self.build_empty_canvas()
        self.render_background()
        self.render_static_items()
        self.render_villager_overlay()
        self.render_right_panel()
        self.render_cmd_line()
        return self._next_canvas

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
        user_input = self.state.user_input.current_input

        canvas = self.get_canvas()
        box = canvas.render_box(
            map.get_width(),
            0,
            RIGHT_PANEL_WIDTH_OUTSIDE,
            map.get_height(),
            [0, 1],
        )

        box.render_string(
            (0, -1),
            'RESOURCES',
            [0,1]
        )

        resource_infos = self.state.storage.get_resource_info()
        for ii, ri in enumerate(resource_infos):
            box.render_string(
                (2, ii),
                ri['list_entry'],
                [0,1]
            )

    def render_cmd_line(self): 
        canvas = nonethrows(self._next_canvas)
        user_input = self.state.user_input.current_input

        map = self.state.map
        y = map.get_height()
        
        text = '> ' + user_input
        canvas.render_string(
            (0, y),
            text,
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
