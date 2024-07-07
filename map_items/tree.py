import random
from colorist import ColorRGB
from map_items.map_item_base import MapItemBase
from resource_storage import ResourceType
from utils import CharMap
from enum import Enum

from world_clock import MINS_IN_YEAR

colour = ColorRGB(5, 97, 23)
coloured_immature_char = f"{colour}t{colour.OFF}"
coloured_mature_char = f"{colour}T{colour.OFF}"

class TreeStatus(Enum):
    IMMATURE = 1
    MATURE = 2

class Tree(MapItemBase):
    def __init__(self, state, x: int, y: int, status: TreeStatus):
        self._status = status

        super().__init__(state, x, y, True)

        self._progress_to_maturity = 0
        self._hitpoints = 100

        self._state.clock.on_tick(self.__vibe)

    def cut(self, progress_percentage: float) -> bool:
        self._hitpoints -= progress_percentage
        if self._hitpoints > 0:
            return False
        self._state.storage.increment_resource(ResourceType.WOOD, 250)
        self.die()
        return True

    def get_status(self) -> TreeStatus:
        return self._status

    def __vibe(self):
        if self._status == TreeStatus.IMMATURE:
            self._progress_to_maturity += 1 / (2 * MINS_IN_YEAR)
            if self._progress_to_maturity >= 1:
                self._status = TreeStatus.MATURE
        else:
            map = self._state.map
            occupied_locs = map.occupied_locs.get_all_occupied_locs()
            free_adjacent_locs = set(self._get_adjacent_locs()) - occupied_locs
            if len(free_adjacent_locs) == 0:
                return
            if random.uniform(0, 1) < 1 / (2* MINS_IN_YEAR):
                loc = random.choice(list(free_adjacent_locs))
                Tree(self._state, loc[0], loc[1], TreeStatus.IMMATURE)

    def get_info(self):
        info = super().get_info()
        details = []
        details.append(('status', self._status.name.capitalize()))
        if self._status == TreeStatus.IMMATURE:
            details.extend([
                ('progress', str(round(self._progress_to_maturity, 2)) + '%'),
            ])
        details.extend([
            ('hp', str(round(self._hitpoints, 2)) + '%'),
        ])
        info.set_details(details)
        return info

    def render(self) -> CharMap:
        T = coloured_mature_char
        t = coloured_immature_char
        if self._status == TreeStatus.IMMATURE:
            return [
                [t]
            ]
        return [
            [T]
        ]
