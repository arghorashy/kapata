from typing import Dict, Set
from custom_logging import debug_log
from map_items.map_item_base import MapItemBase
from utils import Coords

class OccupiedLocs:
    def __init__(self):
        self._occupied_locs: Dict[Coords, Set[int]] = {}

    def set(self, item: MapItemBase, locs: list[Coords]) -> None:
        id = item.get_id()
        for loc in locs:
            if loc not in self._occupied_locs:
                self._occupied_locs[loc] = set()
            self._occupied_locs[loc].add(id)

    def remove(self, item: MapItemBase, locs: list[Coords]) -> None:
        id = item.get_id()
        for loc in locs:
            if loc not in self._occupied_locs:
                continue
            self._occupied_locs[loc].remove(id)

    def is_free_for(self, item: MapItemBase, locs: list[Coords]) -> bool:
        id = item.get_id()
        for loc in locs:
            if loc not in self._occupied_locs:
                continue
            ids_in_loc = self._occupied_locs[loc]
            if len(ids_in_loc) == 0:
                continue
            if len(ids_in_loc) == 1:
                if id in ids_in_loc:
                    continue
                else:
                    return False
            if len(ids_in_loc) > 1:
                return False
        return True
    
    def get_all_occupied_locs(self) -> Set[Coords]:
        return set(self._occupied_locs.keys())

    def get_all_ids_in_loc(self, loc: Coords) -> list[int]:
        if loc in self._occupied_locs.keys():
            return list(self._occupied_locs[loc])
        return []