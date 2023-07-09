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
                