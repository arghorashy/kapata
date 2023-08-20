from colorist import ColorRGB
from map_item_base import MapItemBase
from resource_storage import ResourceType
from utils import CharMap
from enum import Enum

colour = ColorRGB(5, 97, 23)
coloured_char = f"{colour}T{colour.OFF}"

class TreeStatus(Enum):
    GROWING = 1
    NON_EXISTENT = 2

class Tree(MapItemBase):
    def __init__(self, state, x, y):
        super().__init__(state, x, y, True)
        self._status = TreeStatus.GROWING
        self._hitpoints = 100

    def cut(self, progress_percentage: float):
        self._hitpoints -= progress_percentage
        if self._hitpoints > 0:
            return
        self._state.storage.increment_resource(ResourceType.WOOD, 50)
        self.die()
        self._status = TreeStatus.NON_EXISTENT

    def get_status(self) -> TreeStatus:
        return self._status

    def render(self) -> CharMap:
        T = coloured_char
        return [
            [T]
        ]
    
