import time
import sys
from colorist import ColorRGB, BgColorRGB
from State import State
from Renderer import Renderer

state = State()
renderer = Renderer(state)

while True:
    state.clock.tick()
    time.sleep(0.05)
