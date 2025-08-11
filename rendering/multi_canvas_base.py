from utils import CharMap, Coords

from .multi_canvas_line_renderer import MultiCanvasLineRenderer


class MultiCanvasBase:

    def get_height(self) -> int:
        raise NotImplementedError()

    def set_cell(self, coords: Coords, char: str, canvas_ids: list[int] | None):
        raise NotImplementedError()

    def render_char_map(
        self, coords: Coords, char_map: CharMap, canvas_ids: list[int] | None
    ):
        raise NotImplementedError()

    def render_string(self, coords: Coords, string: str, canvas_ids: list[int] | None):
        raise NotImplementedError()

    def render_lines(
        self, coords: Coords, lines: list[str], canvas_ids: list[int] | None
    ) -> MultiCanvasLineRenderer:
        raise NotImplementedError()

    def get_line_renderer(self, coords) -> MultiCanvasLineRenderer:
        raise NotImplementedError()

    def _convert_to_global_coords(self, coords: Coords) -> Coords:
        raise NotImplementedError()
