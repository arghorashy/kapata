# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from enum import Enum
from colorist import ColorRGB
from emitter_token import EmitterTokenBase
from map_item_base import MapItemBase
from resource_storage import ResourceType
from utils import CharMap

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State

class FireStatus(Enum):
    BUILDING = 1
    BURNING = 2


class Fire(MapItemBase):
    def __init__(self, state: State, x, y):
        super().__init__(state, x, y, True)
        self._status = FireStatus.BUILDING
        self._construction_progress = 0
        self.feed_fire()
        self._token = EmitterTokenBase()
        self._wood: float = 0

    def get_status(self) -> FireStatus:
        return self._status

    def build(self):
        self._construction_progress += 25
        if self._construction_progress < 100:
            return
        self._status = FireStatus.BURNING
        self._token.absorb(
            self._state.clock.on_tick(self._burn_wood),
        )

    def feed_fire(self):
        self._state.storage.increment_resource(ResourceType.WOOD, -5)
        self._wood = 5  

    def can_be_fed_wood(self) -> bool:
        if self._state == FireStatus.BUILDING:
            return False
        wood = self._state.storage.get_amount(ResourceType.WOOD)
        return self._wood < 2 and wood > 0
    
    def _burn_wood(self):
        self._wood -= 0.1
        if self._wood <= 0:
            self.die()

    def render(self) -> CharMap:
        if self._status == FireStatus.BUILDING:
            return [
                ['F']
            ]
        elif self._status == FireStatus.BURNING:
            percent = min(5, self._wood) / 5
            colour = ColorRGB(max(round(255 * percent), 0), 0, 0)
            F = f"{colour}F{colour.OFF}"
            return [
                [F]
            ]
        raise Exception()
             
