from .map_item_selectors import get_map_items_by_type
from map_items.villager import Villager
from world_state import State


def get_idle_villagers(state: State) -> list[Villager]:
    villagers = list(get_map_items_by_type(state, Villager).values())
    return list(filter(
        lambda villager: villager.get_nullable_job() is None, 
        villagers
    ))