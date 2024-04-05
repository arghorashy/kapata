import os, atexit, sys
from mastermind import Mastermind
from world_state import State
from rendering.renderer import Renderer


clock_tick_duration_ms = 600

args = sys.argv
if len(args) > 1:
    if args[1] == '--dev':
        clock_tick_duration_ms = 50
    else:
        print('Use argument `--dev` to run in accelerated mode.')
        exit(-1)


state = State()
renderer = Renderer(state)
mastermind = Mastermind(state)

# Turn echo back on so you can see what you're typing
# in the terminal once the program ends
def exit_handler():
    os.system('stty sane')

atexit.register(exit_handler)

while True:
    state.clock.run_clock(clock_tick_duration_ms) 
    
