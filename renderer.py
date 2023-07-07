import sys
from world_state import State
from colorist import ColorRGB, BgColorRGB
from world_types import Terrain

water = ColorRGB(70, 130, 180)
grass = ColorRGB(70, 180, 130)

class Renderer:
    def __init__(self, state: State):
        self.nothing_rendered = True
        self.state = state
        state.clock.on_tick(self.render)

    def render(self):
        map = self.state.map.map
        content = ""
        for row in map:
            for col in row:
                color = grass if col == Terrain.GRASS else water
                content += f"{color}~{color.OFF}"
            content += '\n'

        if not self.nothing_rendered:
            # Add one to account for the fact that an extra line gets printed.
            delete_lines(len(map) + 1)
        else:
            self.nothing_rendered = False
            
        
        print(content)        

def delete_lines(n):
    for i in range(0, n):
        delete_last_line()

def delete_last_line():
    "Deletes the last line in the STDOUT"
    # cursor up one line
    sys.stdout.write('\x1b[1A')
    # delete last line
    sys.stdout.write('\x1b[2K')

