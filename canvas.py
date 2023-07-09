import copy

from utils import Coords

class Canvas:
    def __init__(self, width, height):
        canvas = []
        for ii in range(0, height):
            canvas.append([])
            for (jj) in range(0, width):
                canvas[ii].append(' ')
        self.canvas: list[list[str]] = canvas

    def set_cell(self, coords: Coords, char):
        x, y = coords
        self.canvas[y][x] = char

    def render_box(self, x, y, width, height):
        if (width < 2 or height < 2):
            raise Exception()
        horz_border = set([x, x + height - 1])
        vert_border = set([y, y + width - 1])
        for ii in range(x, x + width):
            for jj in range(y, y + height):
                coord = (ii, jj)
                if jj in horz_border and ii in vert_border:
                    self.set_cell(coord, '+')
                elif jj in horz_border:
                    self.set_cell(coord, '-')
                elif ii in vert_border:
                    self.set_cell(coord, '|')
                else:
                    self.set_cell(coord, ' ')

              

    def to_string(self):
        content = ''
        for ii, row in enumerate(self.canvas):
            for jj, col in enumerate(row):
                content += row[jj]
            content += '\n'
        return content
    
    def copy(self):
        new_canvas = Canvas(len(self.canvas[0]), len(self.canvas))
        for ii, row in enumerate(self.canvas):
            for jj, char in enumerate(row):
                new_canvas.set_cell((jj, ii), char)
        return new_canvas
                