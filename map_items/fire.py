# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from enum import Enum
from colorist import ColorRGB
from emitter_token import EmitterTokenBase
from map_items.map_item_base import MapItemBase
from resource_storage import ResourceType
from utils import CharMap
from world_clock import MINS_IN_HOUR

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State

class FireStatus(Enum):
    BUILDING = 1
    BURNING = 2

# 20 kg of wood should last about 8 hours
BURN_RATE = 20 / (MINS_IN_HOUR * 12)


class Fire(MapItemBase):
    def __init__(self, state: State, x, y, *, test: bool = False):
        self._status = FireStatus.BUILDING
        super().__init__(state, x, y, True)
        self._status = FireStatus.BUILDING
        self._construction_progress = 0
        self.feed_fire()
        self._token = EmitterTokenBase()
        self._wood: float = 0

        if test:
            self._status = FireStatus.BURNING
            self._wood = 1000000

    def get_status(self) -> FireStatus:
        return self._status

    def build(self, progress: float):
        self._construction_progress += progress
        if self._construction_progress < 100:
            return
        self._status = FireStatus.BURNING
        self._token.absorb(
            self._state.clock.on_tick(self._burn_wood),
        )

    def feed_fire(self):
        wood_to_feed = min(20, self._state.storage.get_amount(ResourceType.WOOD))
        self._state.storage.increment_resource(ResourceType.WOOD, -wood_to_feed)
        self._wood = wood_to_feed 

    def can_be_fed_wood(self) -> bool:
        if self._status == FireStatus.BUILDING:
            return False
        wood = self._state.storage.get_amount(ResourceType.WOOD)
        return self._wood < 10 and wood > 0
    
    def get_strength(self) -> float:
        return min(5, self._wood) / 5
           
    def get_info(self):
        info = super().get_info()
        details = []
        details.append(('status', self._status.name.capitalize()))
        if self._status == FireStatus.BURNING:
            details.extend([
                ('wood', str(round(self._wood, 1)) + '/10'),
            ])
        if self._status == FireStatus.BUILDING:
            details.extend([
                ('progress', str(round(self._construction_progress, 2)) + '%'),
            ])
        info.set_details(details)
        return info

    def _burn_wood(self):
        self._wood -= BURN_RATE
        if self._wood <= 0:
            self.die()

    def render(self) -> CharMap:
        if self._status == FireStatus.BUILDING:
            return [
                ['F']
            ]
        elif self._status == FireStatus.BURNING:
            strength = self.get_strength()
            colour = ColorRGB(max(round(255 * strength), 0), 0, 0)
            F = f"{colour}F{colour.OFF}"
            return [
                [F]
            ]
        raise Exception()
