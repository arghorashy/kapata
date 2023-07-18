# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from emitter_token import EmitterTokenBase
from utils import CharMap, Coords

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class MapItemBase:
    def __init__(self, state: State, x: int, y: int, is_static: bool):
        self._state = state
        self._id = self._state.ids.next()
        self._loc = (x, y)
        self._type = type
        self._is_static = is_static
        self._token = EmitterTokenBase()
        self._state.add_map_item(self)

    def get_id(self) -> int:
        return self._id

    def get_loc(self) -> Coords:
        return self._loc
    
    def is_static(self) -> bool:
        return self._is_static
    
    def die(self):
        self._token.unlisten()
        self._state.remove_map_item(self._id)
        if self is None:
            del self
    
    def render(self) -> CharMap:
        raise Exception('Not implemented.')
    
    def __repr__(self):
        return "{}~{}".format(self.__class__.__name__, self._id)

