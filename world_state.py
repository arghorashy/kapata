# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations 
from id_generator import IDGenerator
from weather import Weather
from world_clock import Clock
from world_map import WorldMap
from villager import Villager
from typing import TYPE_CHECKING, Mapping

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from map_item_base import MapItemBase


class State:

    def __init__(self):
        self.clock = Clock()
        self.weather = Weather(self.clock)
        self.ids = IDGenerator()
        self.map = WorldMap()
        self.map_items: dict[int, MapItemBase] = dict()
        Villager(self, 15, 15)
        Villager(self, 16, 15)
        Villager(self, 17, 15)

    def add_map_item(self, item: MapItemBase):
        self.map_items[item.get_id()] = item
        
    def get_map_items(self) -> Mapping[int, MapItemBase]:
        return self.map_items


