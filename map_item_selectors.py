# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations 
from typing import TYPE_CHECKING, Mapping
from typing import Type, TypeVar
from map_item_base import MapItemBase

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State
    from villager import Villager

TMapItemBase = TypeVar('TMapItemBase', bound='MapItemBase')


def get_map_items_by_type(
    state: State, 
    map_item_class: type[TMapItemBase],
) -> Mapping[int, TMapItemBase]:
    map_items = state.get_map_items()
    output: dict[int, TMapItemBase] = dict()
    for id, map_item in map_items.items():
        if isinstance(map_item, map_item_class):
            chosen: TMapItemBase = map_item
            output[id] = chosen
    return output

def get_map_items_by_coords(state: State):
    lookup = dict()
    for item in state.map_items.values():
        lookup[item.get_loc()] = item
    return lookup

def get_static_map_items(state: State) -> list[MapItemBase]:
    items = list(state.map_items.values())
    return list(filter(lambda item: item.is_static(), items))