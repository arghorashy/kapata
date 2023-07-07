import time
from world_state import State
from renderer import Renderer

state = State()
renderer = Renderer(state)

while True:
    state.clock.tick()
    time.sleep(0.05)
