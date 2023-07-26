# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from utils import CharMap, Coords

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from multi_canvas import MultiCanvas

class MultiCanvasBox:
    def __init__(self, canvas: MultiCanvas, x0: int, y0: int, x_max: int, y_max: int):
        self._x0 = x0
        self._y0 = y0
        self._x_max = x_max
        self._y_max = y_max
        self._canvas = canvas

    def set_cell(self, coords: Coords, char: str, canvas_ids=[0]):
        global_coords = self._convert_to_global_coords(coords)
        self._canvas.set_cell(global_coords, char, canvas_ids)

    def render_char_map(self, coords: Coords, char_map: CharMap, canvas_ids=[0]):
        (x1, y1) = self._convert_to_global_coords(coords) 
        char_map_height = len(char_map)
        char_map_width = len(char_map[0])
        x_max = x1 + char_map_width
        y_max = y1 + char_map_height
        assert x_max <= self._x_max
        assert y_max <= self._y_max
        self._canvas.render_char_map((x1, y1), char_map, canvas_ids)  

    def render_string(self, coords: Coords, string: str, canvas_ids=[0]):
        (x1, y1) = self._convert_to_global_coords(coords)
        x_end = x1 + len(string)
        assert x_end <= self._x_max
        self._canvas.render_string((x1, y1), string, canvas_ids)

    def _convert_to_global_coords(self, coords: Coords) -> Coords:
        dx, dy = coords
        x0, y0 = self._x0, self._y0
        x1, y1 = x0 + dx, y0 + dy
        assert x1 <= self._x_max
        assert y1 <= self._y_max 
        return (x1, y1)