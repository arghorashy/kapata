# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from emitter_token import EmitterTokenBase
from utils import CharMap, Coords, get_locs_n_spaces_away

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class MapItemInfo:
    def __init__(self, type: str, id: int):
        self.type = type
        self.id = id
        self.details = None

    def set_details(self, details: list[tuple[str, str]]):
        if self.details is None:
            self.details = details
        else:
            self.details.extend(details)

class MapItemBase:
    def __init__(self, state: State, x: int, y: int, is_static: bool):
        self._state = state
        self._id = self._state.ids.next()
        self._loc = (x, y)
        self._type = type
        self._is_static = is_static
        self._token = EmitterTokenBase()
        self._state.add_map_item(self)
        self._state.map.occupied_locs.set(self, self._get_occupied_locs())

    def get_id(self) -> int:
        return self._id

    def get_loc(self) -> Coords:
        return self._loc
    
    def set_loc(self, loc: Coords):
        map = self._state.map
        map.occupied_locs.remove(self,  self._get_occupied_locs())
        self._loc = loc
        self._state.map.occupied_locs.set(self, self._get_occupied_locs())
    
    def is_static(self) -> bool:
        return self._is_static

    def is_adjacent_or_closer(self, other: Coords) -> bool: # type: ignore
        footprint = self.render()
        width, height = len(footprint[0]), len(footprint)
        x0, y0 = self._loc
        x1, y1 = x0 + width - 1, y0 + height - 1
        in_x_range = other[0] >= x0 - 1 and other[0] <= x1 + 1
        in_y_range = other[1] >= y0 - 1 and other[1] <= y1 + 1
        return in_x_range and in_y_range
    
    def die(self):
        self._token.unlisten()
        self._state.remove_map_item(self._id)
        map = self._state.map
        map.occupied_locs.remove(self,  self._get_occupied_locs())
        if self is not None:
            del self

    def _get_occupied_locs(self) -> list[Coords]:
        footprint = self.render()
        (x,y) = self.get_loc()
        height = len(footprint)
        width = len(footprint[0])
        locs = []
        for ii in range(0, width):
            for jj in range(0, height):
                locs.append((x + ii, y + jj))
        return locs

    def _get_adjacent_locs(self) -> list[Coords]:
        footprint = self.render()
        (x,y) = self.get_loc()
        height = len(footprint)
        width = len(footprint[0])
        locs = get_locs_n_spaces_away(self.get_loc(), width, height, 1)

        map = self._state.map
        return list(filter(lambda loc: map.is_valid_loc(loc), list(locs)))
    
    def get_info(self):
        return MapItemInfo(self.__class__.__name__, self._id)

    def render(self) -> CharMap:
        raise Exception('Not implemented.')
    
    def __repr__(self):
        return "{}~{}".format(self.__class__.__name__, self._id)

