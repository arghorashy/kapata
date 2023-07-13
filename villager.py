import random
from syslog import LOG_DEBUG
from typing import Callable, TypedDict
from position_selectors import get_closest_water_position, get_valid_positions
from world_types import Terrain
from map_item_base import MapItemBase
from utils import CharMap, nonethrows, sign, add_coords, Coords
from enum import Enum


class JobType(Enum):
    CUT_TREE = 1
    BUILD_FIRE = 2


class Job(TypedDict):
    type: JobType
    loc: Coords
    tick: Callable[[], bool]


class Villager(MapItemBase):
    def __init__(self, state, x, y):
        super().__init__(state, x, y, False)
        self._thirst = 0
        self._state.clock.on_tick(self._vibe)
        self._job: Job | None = None

    def get_loc(self) -> Coords:
        return self._loc

    def get_nullable_job(self) -> Job | None:
        return self._job
    
    def get_job(self) -> Job:
        return nonethrows(self._job)

    def set_job(self, job: Job | None):
        self._job = job

    def _vibe(self, timestep):
        if self._thirst > 80:
            self._drink()
        elif self._job is None:
            self.random_walk()
        elif self._job['type'] == JobType.CUT_TREE:
            self.cut_tree()
        elif self._job['type'] == JobType.BUILD_FIRE:
            self.build_fire()

    def execute_walk(self, newloc):
        self._loc = newloc
        self._thirst += 5 * random.uniform(0, 1)

    def random_walk(self):
        valid_pos = get_valid_positions(self._state)
        while True:
            loc = self._loc
            dx = round(random.uniform(-1, 1))
            dy = round(random.uniform(-1, 1))
            new_pos = add_coords(loc, (dx, dy))
            if new_pos in valid_pos:
                self.execute_walk(new_pos)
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
        self.walk_towards(dir)

    def walk_towards(self, dir):
        valid_pos = get_valid_positions(self._state)
        newloc = add_coords(self._loc, dir)
        if newloc in valid_pos:
            self.execute_walk(newloc)

    def walk_to_job(self):
        job_loc = self.get_job()['loc']
        dir = (sign(job_loc[0]-self._loc[0]), sign(job_loc[1]-self._loc[1]))
        if dir[0] == 0 and dir[1] == 0:
            return True
        self.walk_towards(dir)
        return False

    def cut_tree(self):
        if not self.walk_to_job():
            return
        map = self._state.map.map
        job = self.get_job()
        self._thirst += 3 * random.uniform(0, 1)
        if (job['tick']()):
            self.set_job(None)
    
    def build_fire(self):
        if not self.walk_to_job():
            return
        map = self._state.map.map
        job = self.get_job()
        self._thirst += 3 * random.uniform(0, 1)
        if job['tick']():
            self.set_job(None)

    def render(self) -> CharMap:
        return [
            ['X']
        ]
