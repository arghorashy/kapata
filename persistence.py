import os

import dill

from mastermind import Mastermind
from rendering.renderer import Renderer
from world_state import State

FullState = tuple[State, Renderer, Mastermind]


def save(full_state: FullState):
    os.makedirs("saves", exist_ok=True)
    with open("saves/save", "wb") as f:
        dill.dump(full_state, f)


def load() -> FullState:
    with open("saves/save", "rb") as f:
        full_state: FullState = dill.load(f)
        full_state[0].reinit()
        full_state[1].init()
        return full_state
