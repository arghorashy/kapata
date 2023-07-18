# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations 
from typing import TYPE_CHECKING, Mapping
from typing import TypeVar
from map_item_base import MapItemBase
from villager import Villager

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State
    from fire import Fire
    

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

def get_idle_villagers(state: State) -> list[Villager]:
    villagers = list(get_map_items_by_type(state, Villager).values())
    return list(filter(
        lambda villager: villager.get_nullable_job() is None, 
        villagers
    ))

def get_static_map_items(state: State) -> list[MapItemBase]:
    items = list(state.map_items.values())
    return list(filter(lambda item: item.is_static(), items))

def get_fires_to_feed(state: State) -> list[Fire]:
    fires = get_map_items_by_type(state, Fire)
    output = []
    for fire in list(fires.values()):
        if fire.can_be_fed_wood():
            output.append(fire)
    return output
