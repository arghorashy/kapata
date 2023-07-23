# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from utils import Coords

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
        dx, dy = coords
        x0, y0 = self._x0, self._y0
        x1, y1 = x0 + dx, y0 + dy
        assert x1 <= self._x_max
        assert y1 <= self._y_max
        self._canvas.set_cell((x1, y1), char, canvas_ids)

    def render_string(self, coords: Coords, string: str, canvas_ids=[0]):
        dx, dy = coords
        x0, y0 = self._x0, self._y0
        x1, y1 = x0 + dx, y0 + dy
        x_end = x1 + len(string)
        assert x_end <= self._x_max
        assert y1 <= self._y_max
        self._canvas.render_string((x1, y1), string, canvas_ids)

