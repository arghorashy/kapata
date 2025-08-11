# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

from typing import TYPE_CHECKING

from custom_logging import debug_log
from utils import Coords

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from multi_canvas_base import MultiCanvasBase


class MultiCanvasLineRenderer:
    def __init__(self, canvas: "MultiCanvasBase", coords: Coords):
        self._canvas = canvas
        self._coords = coords

    def render_lines(self, lines: list[str], canvas_ids=None):
        x0, y0 = self._coords
        max_ii = 0
        for ii, line in enumerate(lines):
            max_ii = ii
            if ii >= self._canvas.get_height() - 1:
                break
            self._canvas.render_string((x0, y0 + ii), line, canvas_ids)
        self._coords = (x0, y0 + max_ii)
        return self
