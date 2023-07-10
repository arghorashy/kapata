from colorist import ColorRGB
from map_item_base import MapItemBase
from resource_storage import ResourceType
from utils import CharMap

colour = ColorRGB(5, 97, 23)
coloured_char = f"{colour}T{colour.OFF}"

class Tree(MapItemBase):
    def __init__(self, state, x, y):
        super().__init__(state, x, y, True)
        self._hitpoints = 100

    def render(self) -> CharMap:
        T = coloured_char
        return [
            [T]
        ]
    
    def cut_tree(self) -> bool:
        self._hitpoints -= 1
        if self._hitpoints > 0:
            return False
        self._state.storage.increment_resource(ResourceType.WOOD, 50)
        self._state.remove_map_item(self._id)
        del self
        return True