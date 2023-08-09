# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations 
from id_generator import IDGenerator
from job import JobBase
from job_ledger import build_job_ledger_apis
from resource_storage import ResourceStorage
from user_input_handler import UserInputHandler
from weather import Weather
from world_clock import Clock
from world_map import WorldMap
from villager import Villager
from typing import TYPE_CHECKING, Mapping
from tree import Tree
from sheep import Sheep

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from map_item_base import MapItemBase


class State:
    def __init__(self):
        self.clock = Clock(self)
        self.weather = Weather(self.clock)
        self.ids = IDGenerator()
        self.map = WorldMap()
        self.map_items: dict[int, MapItemBase] = dict()
        self.storage = ResourceStorage()
        
        self.user_input = UserInputHandler()
        self.user_input.start()

        job_leadger_restricted_api, job_ledger_api = build_job_ledger_apis()
        JobBase.set_job_ledger_api(job_ledger_api)
        self.jobs = job_leadger_restricted_api

        Villager(self, 15, 15)
        Villager(self, 16, 15)
        Villager(self, 17, 15)
        Sheep(self, 12, 12)
        Sheep(self, 16, 10)
        Tree(self, 0, 0)
        Tree(self, 1, 0)
        Tree(self, 0, 1)
        Tree(self, 1, 1)
        Tree(self, 2, 1)
        Tree(self, 1, 2)
        Tree(self, 5, 5)
        Tree(self, 6, 5)
        Tree(self, 5, 6)
        Tree(self, 6, 6)

    def add_map_item(self, item: MapItemBase):
        self.map_items[item.get_id()] = item

    def remove_map_item(self, id):
        del self.map_items[id]
        
    def get_map_items(self) -> Mapping[int, MapItemBase]:
        return self.map_items


