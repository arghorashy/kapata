from enum import Enum

from colorist import ColorRGB
from emitter_token import EmitterTokenBase

from map_item_base import MapItemBase
from resource_storage import ResourceType
from utils import CharMap

class FireStatus(Enum):
    BUILDING = 1
    BURNING = 2

class Fire(MapItemBase):
    def __init__(self, state, x, y):
        super().__init__(state, x, y, True)
        self._status = FireStatus.BUILDING
        self._construction_progress = 0
        self._state.storage.increment_resource(ResourceType.WOOD, -5)
        self._wood = 5
        self._token = EmitterTokenBase()

    def build_fire(self) -> bool:
        self._construction_progress += 25
        built =  self._construction_progress >= 100
        if built:
            self._status = FireStatus.BURNING
            self._token.absorb(self._state.clock.on_tick(self.burn_wood))
        return built
    
    def burn_wood(self, timestep):
        wood = self._state.storage.get_amount(ResourceType.WOOD)
        self._wood -= 0.5
        if self._wood < 2 and wood > 0:
            self._state.storage.increment_resource(ResourceType.WOOD, - 5)
            self._wood += 5
        if self._wood <= 0:
            self.die()

    def render(self) -> CharMap:
        if self._status == FireStatus.BUILDING:
            return [
                ['F']
            ]
        elif self._status == FireStatus.BURNING:
            percent = min(5, self._wood) / 5
            colour = ColorRGB(round(255 * percent), 0, 0)
            F = f"{colour}F{colour.OFF}"
            return [
                [F]
            ]
        raise Exception()
             
