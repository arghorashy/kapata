# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
import random
from position_selectors import get_closest_water_position, get_valid_positions
from map_item_base import MapItemBase
from resource_storage import ResourceType
from utils import CharMap, are_coords_adjacent, get_direction, nonethrows, add_coords, Coords

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from job import JobBase


class Villager(MapItemBase):
    def __init__(self, state, x, y):
        super().__init__(state, x, y, False)
        self._thirst = 0
        self._hunger = 0
        self._state.clock.on_tick(self._vibe)

    def get_loc(self) -> Coords:
        return self._loc

    def is_idle(self) -> bool:
        return self._state.jobs.is_idle(self)

    def get_nullable_job(self) -> JobBase | None:
        jobs = self._state.jobs
        return jobs.get_job_by_villager(self)

    def get_job(self) -> JobBase:
        return nonethrows(self.get_nullable_job())

    def get_shortname(self) -> str:
        return "V{}".format(str(self.get_id()))

    def _vibe(self):
        self._thirst += 5 * random.uniform(0, 1)
        self._hunger += 1 * random.uniform(0, 1)

        food_avail = self._state.storage.get_amount(ResourceType.SIMPLE_MEAL) > 0

        job = self.get_nullable_job()
        if self._thirst > 80:
            self._drink()
        elif self._hunger > 80 and food_avail:
            self._eat()
        elif job is None:
            self._random_walk()
        else:
            job.tick() 

    def walk_towards(self, dest):
        valid_pos = get_valid_positions(self._state)
        dir = get_direction(self._loc, dest)
        newloc = add_coords(self._loc, dir)
        if newloc in valid_pos:
            self._loc = newloc
            
    def _random_walk(self):
        valid_pos = get_valid_positions(self._state)
        while True:
            loc = self._loc
            dx = round(random.uniform(-1, 1))
            dy = round(random.uniform(-1, 1))
            new_pos = add_coords(loc, (dx, dy))
            if new_pos in valid_pos:
                self.walk_towards(new_pos)
                break

    def _drink(self):
        water_pos = get_closest_water_position(self._state, self._loc)
        if are_coords_adjacent(self._loc, water_pos):
            self._thirst = 0
            return
        self.walk_towards(water_pos)

    def _eat(self):
        storage = self._state.storage
        if storage.get_amount(ResourceType.SIMPLE_MEAL) > 0:
            storage.increment_resource(ResourceType.SIMPLE_MEAL, -1)
            self._hunger = max(0, self._hunger - 80)

    def render(self) -> CharMap:
        return [
            ['X']
        ]
