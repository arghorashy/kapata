# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from utils import Coords
from typing import TYPE_CHECKING

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class InspectMgr:
    def __init__(self, state: State):
        self._state = state
        self._width = state.map.get_width()
        self._height = state.map.get_height()

        self._running: bool = False
        self._loc: Coords = (0, 0)

    def start(self):
        self._loc = (round(self._width / 2), round(self._height / 2))
        self._running = True

    def stop(self):
        self._running = False

    def up(self):
        self._loc = (self._loc[0], min(self._height - 1, self._loc[1] + 1))

    def down(self):
        self._loc = (self._loc[0], max(0, self._loc[1] - 1))

    def right(self):
        self._loc = (min(self._width - 1, self._loc[0] + 1), self._loc[1])

    def left(self):
        self._loc = (max(0, self._loc[0] - 1), self._loc[1])



    