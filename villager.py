# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
import random
from position_selectors import get_closest_water_position, get_valid_positions
from map_item_base import MapItemBase
from utils import CharMap, nonethrows, sign, add_coords, Coords
from world_types import JobType

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from job import Job


class Villager(MapItemBase):
    def __init__(self, state, x, y):
        super().__init__(state, x, y, False)
        self._thirst = 0
        self._state.clock.on_tick(self._vibe)

    def get_loc(self) -> Coords:
        return self._loc

    def is_idle(self) -> bool:
        return self._state.jobs.is_idle(self)

    def get_nullable_job(self) -> Job | None:
        jobs = self._state.jobs
        return jobs.get_job_by_villager(self)

    def get_job(self) -> Job:
        return nonethrows(self.get_nullable_job())

    def set_job(self, job: Job | None):
        id = self.get_id()
        jobs = self._state.jobs
        jobs.assign_job(self, job)

    def _vibe(self):
        job = self.get_nullable_job()
        if self._thirst > 80:
            self._drink()
        elif job is None:
            self._random_walk()
        elif job.type == JobType.CUT_TREE:
            self.cut_tree()
        elif job.type == JobType.BUILD_FIRE:
            self.build_fire()

    def cut_tree(self):
        if not self._walk_to_job():
            return
        job = self.get_job()
        self._thirst += 3 * random.uniform(0, 1)
        if (job.tick()):
            self.set_job(None)

    def build_fire(self):
        if not self._walk_to_job():
            return
        job = self.get_job()
        self._thirst += 3 * random.uniform(0, 1)
        if job.tick():
            self.set_job(None)

    def _random_walk(self):
        valid_pos = get_valid_positions(self._state)
        while True:
            loc = self._loc
            dx = round(random.uniform(-1, 1))
            dy = round(random.uniform(-1, 1))
            new_pos = add_coords(loc, (dx, dy))
            if new_pos in valid_pos:
                self._walk_towards((dx, dy))
                break

    def _drink(self):
        water_pos = get_closest_water_position(self._state, self._loc)
        loc = self._loc
        dx = water_pos[0] - loc[0]
        dy = water_pos[1] - loc[1]

        if (dx <= 1) and (dy <= 1):
            self._thirst = 0
            return
        dir = (sign(dx), sign(dy))
        self._walk_towards(dir)

    def _walk_to_job(self):
        job_loc = self.get_job().target_item.get_loc()
        dir = (sign(job_loc[0]-self._loc[0]), sign(job_loc[1]-self._loc[1]))
        if dir[0] == 0 and dir[1] == 0:
            return True
        self._walk_towards(dir)
        return False

    def _walk_towards(self, dir):
        valid_pos = get_valid_positions(self._state)
        newloc = add_coords(self._loc, dir)
        if newloc in valid_pos:
            self._loc = newloc
            self._thirst += 5 * random.uniform(0, 1)

    def render(self) -> CharMap:
        return [
            ['X']
        ]
