import time
from mastermind import Mastermind
from world_state import State
from renderer import Renderer

state = State()
renderer = Renderer(state)
mastermind = Mastermind(state)

while True:
    state.clock.quarter_tick()
    time.sleep(0.05)
