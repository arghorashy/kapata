import copy

from utils import Coords


class MultiCanvas:
    def __init__(self, width, height, no_canvases=1):
        if int(no_canvases) != no_canvases or no_canvases < 1:
            raise Exception()
        self.canvases: list[list[list[str]]] = []
        for ii in range(0, no_canvases):
            canvas = []
            for jj in range(0, height):
                canvas.append([])
                for kk in range(0, width):
                    canvas[jj].append(' ')
            self.canvases.append(canvas)

    def set_cell(self, coords: Coords, char, canvas_ids=[0]):
        x, y = coords
        for ii in canvas_ids:
            self.canvases[ii][y][x] = char

    def render_box(self, x, y, width, height, canvas_ids=[0]):
        if (width < 2 or height < 2):
            raise Exception()
        horz_border = set([x, x + height - 1])
        vert_border = set([y, y + width - 1])
        for ii in canvas_ids:
            for jj in range(x, x + width):
                for kk in range(y, y + height):
                    coord = (jj, kk)
                    if kk in horz_border and jj in vert_border:
                        self.set_cell(coord, '+', [ii])
                    elif kk in horz_border:
                        self.set_cell(coord, '-', [ii])
                    elif jj in vert_border:
                        self.set_cell(coord, '|', [ii])
                    else:
                        self.set_cell(coord, ' ', [ii])

    def to_string(self, canvas_id):
        content = ''
        for ii, row in enumerate(self.canvases[canvas_id]):
            for jj, col in enumerate(row):
                content += row[jj]
            content += '\n'
        return content

