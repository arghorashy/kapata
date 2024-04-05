# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from map_items.fire import Fire, FireStatus
from selectors.map_item_selectors import get_map_items_by_type
from utils import Coords, get_locs_n_spaces_away

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State


class WorldTemps:
    def __init__(self, state: State):
        self._state = state
        self._temps_by_loc = {}
        state.clock.on_tick(self.__compute_temps)

    def __compute_temps(self):
        self._temps_by_loc = {}

        state = self._state
        map = state.map
        world_temp = state.weather.get_curr_temp()

        fires = get_map_items_by_type(self._state, Fire).values()
        for fire in fires:
            if fire.get_status() != FireStatus.BURNING:
                continue
            for i in range(0, 4):
                locs = get_locs_n_spaces_away(fire.get_loc(), 1, 1, i)
                locs = list(filter(lambda loc: map.is_valid_loc(loc), locs))
                modifier = 100 * fire.get_strength() / (5 ** i)
                for loc in locs:
                    self._temps_by_loc[loc] = world_temp + modifier
            
    def get_temp_by_loc(self, loc: Coords):
        if (loc in self._temps_by_loc):
            return self._temps_by_loc[loc]
        return self._state.weather.get_curr_temp()
    
    def get_locs_with_modified_temp(self):
        return self._temps_by_loc