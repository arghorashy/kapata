import copy
from .multi_canvas_base import MultiCanvasBase
from .multi_canvas_box import MultiCanvasBox
from .multi_canvas_line_renderer import MultiCanvasLineRenderer
from utils import CharMap, Coords


class MultiCanvas(MultiCanvasBase):
    def __init__(self, width, height, no_canvases=1):
        if int(no_canvases) != no_canvases or no_canvases < 1:
            raise Exception()
        self._width = width
        self._height = height
        self._canvases: list[CharMap] = []
        for _ in range(0, no_canvases):
            canvas = []
            for jj in range(0, height):
                canvas.append([])
                for _ in range(0, width):
                    canvas[jj].append(' ')
            self._canvases.append(canvas)
            
    def duplicate(self) -> 'MultiCanvas':
        new_mc = MultiCanvas(self._width, self._height, len(self._canvases))
        new_mc._canvases = copy.deepcopy(self._canvases)
        return new_mc
    
    def get_canvas(self, canvas_id: int) -> CharMap:
        return self._canvases[canvas_id]

    def set_cell(self, coords: Coords, char, canvas_ids=None):
        canvas_ids = self._maybe_get_canvas_ids(canvas_ids)
        x, y = coords
        for ii in canvas_ids:
            self._canvases[ii][y][x] = char

    def render_box(self, x, y, width, height, canvas_ids=None, render_border=True, add_padding=True):
        canvas_ids = self._maybe_get_canvas_ids(canvas_ids)
        if render_border and (width < 2 or height < 2):
            raise Exception()
        horz_border = set([y, y + height - 1])
        vert_border = set([x, x + width - 1])
        for ii in canvas_ids:
            for jj in range(x, x + width):
                for kk in range(y, y + height):
                    coord = (jj, kk)
                    if render_border:
                        if kk in horz_border and jj in vert_border:
                            self.set_cell(coord, '+', [ii])
                        elif kk in horz_border:
                            self.set_cell(coord, '-', [ii])
                        elif jj in vert_border:
                            self.set_cell(coord, '|', [ii])
                    if kk not in horz_border and jj not in vert_border:
                        self.set_cell(coord, ' ', [ii])

        offsets = 0
        if render_border:
            offsets += 1
        if add_padding:
            offsets += 1

        return MultiCanvasBox(
            self, 
            x + offsets,
            y + offsets,
            x + width - offsets, 
            y + height - offsets,
        )

    def render_char_map(self, loc: Coords, char_map: CharMap, canvas_ids=None): 
        canvas_ids = self._maybe_get_canvas_ids(canvas_ids)
        x0, y0 = loc
        for canvas_id in canvas_ids:
            canvas = self._canvases[canvas_id]
            for (ii, row) in enumerate(char_map):
                for (jj, char) in enumerate(row):
                    dx = jj
                    dy = ii
                    canvas[y0 + dy][x0 + dx] = char

    def render_string(self, loc: Coords, string: str, canvas_ids=None):
        canvas_ids = self._maybe_get_canvas_ids(canvas_ids)
        x0, y0 = loc
        if y0 < 0 or y0 >= self._height or x0 < 0:
            print(y0, self._height, x0)
            raise Exception()
        for canvas_id in canvas_ids:
            canvas = self._canvases[canvas_id]
            for dx, char in enumerate(string):
                x = x0 + dx
                if x > self._width:
                    raise Exception()
                canvas[y0][x] = char

    def render_lines(self, loc: Coords, lines: list[str], canvas_ids=None) -> MultiCanvasLineRenderer:
        canvas_ids = self._maybe_get_canvas_ids(canvas_ids)
        x0, y0 = loc
        for ii, line in enumerate(lines):
            self.render_string((x0, y0 + ii), line, canvas_ids)
        return MultiCanvasLineRenderer(self, (x0, y0 + len(lines)))
    
    def get_line_renderer(self, coords) -> MultiCanvasLineRenderer:
        return MultiCanvasLineRenderer(self, coords)

    # We can likely get rid of this
    def to_string(self, canvas_id):
        content = ''
        for ii, row in enumerate(self._canvases[canvas_id]):
            for jj, _ in enumerate(row):
                content += row[jj]
            content += '\n'
        return content
    
    def get_width(self) -> int:
        return self._width
    
    def get_height(self) -> int:
        return self._height
    
    def _maybe_get_canvas_ids(self, canvas_ids: list[int] | None) -> list[int]:
        if canvas_ids is not None:
            return canvas_ids
        return list(range(0, len(self._canvases)))

