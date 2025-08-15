# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

import random
from typing import TYPE_CHECKING, Mapping

from activity_tracker import ActivityTracker
from id_generator import IDGenerator
from inspect_mgr import InspectMgr
from job_mgmt.job_ledger import build_job_ledger_apis
from jobs.job import JobBase
from map_items.fire import Fire
from map_items.house import House
from map_items.sheep import Sheep
from map_items.tree import Tree, TreeStatus
from resource_storage import ResourceStorage
from social_registry import SocialRegistry
from user_input_handler import UserInputHandler
from weather import Weather
from world_clock import Clock
from world_map import WorldMap
from world_temps import WorldTemps

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from map_items.map_item_base import MapItemBase


class State:
    def __init__(self):
        self.clock = Clock(self)
        self.weather = Weather(self.clock)
        self.ids = IDGenerator()
        self.map = WorldMap()
        self.temp = WorldTemps(self)
        self.map_items: dict[int, MapItemBase] = dict()
        self.storage = ResourceStorage()
        self.activities = ActivityTracker()

        self.initUserInputMgrs()

        job_leadger_restricted_api, job_ledger_api = build_job_ledger_apis()
        self.jobs = job_leadger_restricted_api
        # This unrestricted API should only be used by JobBase. We are holding
        # on to a ref here to recover from saves. (See reinit.)
        self._jobs_DONT_USE = job_ledger_api
        JobBase.set_job_ledger_api(job_ledger_api)

        self.social_registry = SocialRegistry(self)

        # Import Villager here to avoid circular dependency
        from map_items.villager import Villager

        Villager(self, 15, 15)
        Villager(self, 16, 15)
        Villager(self, 17, 15)
        Villager(self, 16, 15)

        Sheep(self, 12, 12)
        Sheep(self, 16, 10)

        House(self, 8, 13)

        # The idea here is that there is a diagonal line delineating the start
        # of the forest. And then above that line, the forest gets thicker and
        # thicker the further you get to that line. The values chosen below
        # were determined experimentally until something decent was generated.
        for ii in range(0, self.map.get_width()):
            for jj in range(0, self.map.get_height()):
                val = 0.75 * ii + 5 * jj
                if val < 100 and random.uniform(0, 100) > val + 25:
                    mature = random.uniform(0, 100) < 20
                    maturity = random.uniform(0, 100) if mature else 100
                    Tree(self, ii, jj, maturity)

    def add_map_item(self, item: MapItemBase):
        self.map_items[item.get_id()] = item

    def remove_map_item(self, id):
        del self.map_items[id]

    def get_map_items(self) -> Mapping[int, MapItemBase]:
        return self.map_items

    def initUserInputMgrs(self) -> None:
        self.inspect_mgr = InspectMgr(self)

        self.user_input = UserInputHandler(self.inspect_mgr)
        self.user_input.start()

    def reinit(self) -> None:
        JobBase.set_job_ledger_api(self._jobs_DONT_USE)
        self.initUserInputMgrs()
