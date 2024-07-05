import os, atexit, sys, pickle
from mastermind import Mastermind
from world_state import State
from rendering.renderer import Renderer
from persistence import FullState, save, load


clock_tick_duration_ms = 600

def build_new_state() -> FullState:
    state = State()
    renderer = Renderer(state)
    mastermind = Mastermind(state)
    state.clock.on_hour(lambda: save((state, renderer, mastermind)))
    return (state, renderer, mastermind)

args = sys.argv

full_state = None
if len(args) == 1:
    full_state = build_new_state()
elif args[1] == '--dev':
    clock_tick_duration_ms = 50
    full_state = build_new_state()
elif args[1] == '--load':
    full_state = load()
else:
    print('Use argument `--dev` to run in accelerated mode.')
    exit(-1)

# Turn echo back on so you can see what you're typing
# in the terminal once the program ends
def exit_handler():
    if full_state is not None:
        save(full_state)
    os.system('stty sane')

atexit.register(exit_handler)

while True:
    full_state[0].clock.run_clock(clock_tick_duration_ms)
    
