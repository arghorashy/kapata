import random

from custom_logging import debug_log
from map_items.fire import Fire
from resource_storage import ResourceType
from state_selectors.map_item_selectors import get_map_items_by_type
from state_selectors.position_selectors import (
    get_closest_water_position,
    get_valid_positions,
)
from utils import (
    CharMap,
    Coords,
    add_coords,
    are_coords_adjacent,
    calc_success_by_percentage,
    get_direction,
)
from world_clock import MINS_IN_DAY, MINS_IN_HOUR

from .map_item_base import MapItemBase


class Creature(MapItemBase):
    def __init__(self, state, x, y, *, test_tired: bool = False):
        super().__init__(state, x, y, False)

        self._thirst = 0
        self._hunger = 0
        self._sleepiness = 0
        self._health = 100

        self._is_asleep = False

        self._clock_token = self._state.clock.on_tick(self.__vibe)

        if test_tired:
            self._sleepiness = 30

    def defer_vibe_until(self, timestep: int):
        self._clock_token.defer_until(timestep)

    def get_loc(self) -> Coords:
        return self._loc

    def get_shortname(self) -> str:
        raise NotImplementedError()

    def get_info(self):
        info = super().get_info()
        details = []
        details.extend(
            [
                ("health", str(round(self._health, 1))),
                ("thirst", str(round(self._thirst, 1))),
                ("sleepiness", str(round(self._sleepiness, 1))),
                ("activity", self._state.activities.get_activity(self)),
            ]
        )
        info.set_details(details)
        return info

    def _update_sleepiness(self):
        clock = self._state.clock

        if self._is_asleep:
            self._sleepiness -= 150 / MINS_IN_DAY
        else:
            self._sleepiness += 150 / MINS_IN_DAY
            if clock.is_dark():
                self._sleepiness += 50 / MINS_IN_DAY

    def __vibe(self):
        self._thirst += 1 * random.uniform(0, 1) / MINS_IN_HOUR * 4
        self._hunger += 1 * random.uniform(0, 1) / MINS_IN_HOUR * 12
        self._update_sleepiness()

        # low health lowers chances of doing something
        if not calc_success_by_percentage(self._health / 100):
            return

        food_avail = self._state.storage.get_amount(ResourceType.SIMPLE_MEAL) > 0
        busy = False

        if self._sleepiness < 1:
            self._is_asleep = True
            self._log_activity("sleeping")
            busy = True
        if not self._is_asleep and self._should_sleep():
            sleep_spot = self._find_sleep_spot()
            if sleep_spot is not None:
                self._go_to_sleep(sleep_spot)
                self._log_activity("going to sleep")
                busy = True
        elif self._is_asleep and self._should_awake():
            self._is_asleep = False
        elif self._is_asleep:
            self._log_activity("sleeping")
            busy = True
            return
        elif self._thirst > 80:
            self._log_activity("drinking")
            self._drink()
            busy = True
        elif self._hunger > 80 and food_avail:
            self._log_activity("eating")
            self._eat()
            busy = True

        self._vibe(busy)

    def _vibe(self, busy: bool):
        raise NotImplementedError()

    def walk_towards(self, dest):
        valid_pos = get_valid_positions(self._state)
        dir = get_direction(self._loc, dest)
        newloc = add_coords(self._loc, dir)
        if newloc in valid_pos:
            self.set_loc(newloc)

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

    def _should_awake(self):
        temp = self._state.temp.get_temp_by_loc(self.get_loc())
        if temp < 10:
            return True
        clock = self._state.clock
        if clock.is_dark() and self._sleepiness < 5:
            return True
        if not clock.is_dark() and self._sleepiness < 25:
            return True
        return False

    def _should_sleep(self):
        clock = self._state.clock
        if clock.is_dark() and self._sleepiness > 75:
            return True
        if not clock.is_dark() and self._sleepiness > 95:
            return True
        return False

    def _go_to_sleep(self, loc: Coords):
        if self.get_loc() != loc:
            self.walk_towards(loc)
        else:
            self._on_sleep()
            self._log_activity("sleeping")
            self._is_asleep = True

    def _log_activity(self, activity: str) -> None:
        self._state.activities.set(self, activity)

    def render(self) -> CharMap:
        raise NotImplementedError()

    def _on_sleep(self) -> None:
        pass

    # Only supports avoiding cold temps
    def _find_sleep_spot(self) -> Coords | None:
        state = self._state
        temps_by_loc = state.temp.get_locs_with_modified_temp()
        locs_and_temps = list((temps_by_loc.items()))
        locs_and_temps = list(filter(lambda item: item[1] > 10, locs_and_temps))
        locs_and_temps.sort(key=lambda item: item[1], reverse=True)
        locs = list(map(lambda item: item[0], locs_and_temps))
        locs = list(filter(lambda loc: state.map.is_free_land_loc_for(self, loc), locs))

        # Assume that all locs_and_temps > curr_temp
        if len(locs) > 0:
            return locs[0]

        curr_temp = state.weather.get_curr_temp()
        if curr_temp > 10:
            return self.get_loc()

        return None
