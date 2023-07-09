# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from utils import Coords
from typing import TYPE_CHECKING


# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class MapItemBase:
    def __init__(self, state: State, x: int, y: int):
        self._state = state
        self._id = self._state.ids.next()
        self._loc = (x, y)
        self._type = type
        self._state.add_map_item(self)

    def get_id(self) -> int:
        return self._id

    def get_loc(self) -> Coords:
        return self._loc
