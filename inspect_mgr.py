# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from map_items.map_item_base import MapItemInfo
from selectors.map_item_selectors import get_items_by_loc
from utils import Coords
from typing import TYPE_CHECKING

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class InspectInfo:
    def __init__(
            self,
            world_info: list[tuple[str, str]],
            item_info: list[MapItemInfo],
        ):
        self.world_info = world_info
        self.item_info = item_info


class InspectMgr:
    def __init__(self, state: State):
        self._state = state
        self._width = state.map.get_width()
        self._height = state.map.get_height()

        self._running: bool = False
        self._loc: Coords = (round(self._width / 2), round(self._height / 2))

    def get_loc(self):
        return self._loc

    def up(self):
        self._loc = (self._loc[0], max(0, self._loc[1] - 1))

    def down(self):
        self._loc = (self._loc[0], min(self._height - 1, self._loc[1] + 1))

    def right(self):
        self._loc = (min(self._width - 1, self._loc[0] + 1), self._loc[1])

    def left(self):
        self._loc = (max(0, self._loc[0] - 1), self._loc[1])

    def get_info(self) -> InspectInfo:
        temp = self._state.temp.get_temp_by_loc(self._loc)

        items = get_items_by_loc(self._state, self._loc)
        item_info = list(map(lambda item: item.get_info(), items))

        return InspectInfo(
            [('temp', str(round(temp, 1)) + '°C')],
            item_info,
        )




    