import atexit
import os
import pickle
import sys

from debug.debug_social import SocialDebugger
from mastermind import Mastermind
from persistence import FullState, load, save
from rendering.renderer import Renderer
from world_state import State

clock_tick_duration_ms = 600


def build_new_state(dev_mode: bool = False) -> FullState:
    state = State()
    renderer = Renderer(state)
    mastermind = Mastermind(state)
    state.clock.on_hour(lambda: save((state, renderer, mastermind)))

    # Initialize debug utilities in dev mode
    if dev_mode:
        debugger = SocialDebugger(state, mastermind._social_manager)
        mastermind.set_social_debugger(debugger)

    return (state, renderer, mastermind)


args = sys.argv

dev_mode = False
full_state = None
if len(args) > 1:
    for ii in range(1, len(args)):
        arg = args[ii]
        if arg == "--load":
            full_state = load()
        elif arg == "--dev":
            clock_tick_duration_ms = 50
            dev_mode = True
        else:
            print("Use argument `--dev` to run in accelerated mode.")
            print("Use argument `--load` to load a saved run.")
            exit(-1)
if full_state is None:
    full_state = build_new_state(dev_mode)

if full_state is None:
    exit(-2)


# Turn echo back on so you can see what you're typing
# in the terminal once the program ends
def exit_handler():
    if full_state is not None:
        save(full_state)
    os.system("stty sane")


atexit.register(exit_handler)

while True:
    full_state[0].clock.run_clock(clock_tick_duration_ms)
