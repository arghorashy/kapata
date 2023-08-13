from enum import Enum
from map_item_base import MapItemBase
from utils import CharMap


class BuildingStatus(Enum):
    CONSTRUCTION = 1
    BUILT = 2


WOOD_PER_PERCENT = 3


class House(MapItemBase):
    def __init__(self, state, x, y):
        super().__init__(state, x, y, is_static=True)

        self._status = BuildingStatus.CONSTRUCTION
        self._construction_wood = 0
        self._construction_progress = 0

    def render(self) -> CharMap:
        return [
            ['H', '-', '+'],
            ['|', ' ', '|'],
            ['+', '-', 'H'],
        ]