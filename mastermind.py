from map_item_selectors import get_map_items_by_type
from position_selectors import get_tree_positions
from world_state import State
from villager import Villager

class Mastermind:
    def __init__(self, state: State):
        self._state = state
        self._state.clock.on_tick(self._plan)
        
        self._planned_trees = set()

    def _plan(self, timestep):
        villagers = get_map_items_by_type(self._state, Villager)
        tree_positions = get_tree_positions(self._state)
        for villager in villagers.values():
            if len(villager.get_jobs()) != 0:
                continue
            for tree_pos in tree_positions:
                if tree_pos not in self._planned_trees:
                    self._planned_trees.add(tree_pos)
                    villager.add_job(tree_pos)
                    break
            
