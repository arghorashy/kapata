import os, atexit
from mastermind import Mastermind
from world_state import State
from renderer import Renderer


state = State()
renderer = Renderer(state)
mastermind = Mastermind(state)

def exit_handler():
    os.system('stty sane')

atexit.register(exit_handler)

while True:
    state.clock.run_clock(200) 
    
