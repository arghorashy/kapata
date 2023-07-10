from map_item_selectors import get_map_items_by_type
from tree import Tree
from world_state import State
from villager import JobType, Villager

class Mastermind:
    def __init__(self, state: State):
        self._state = state
        self._state.clock.on_tick(self._plan)
        
        self._planned_trees: set[Tree] = set()

    def _plan(self, timestep):
        villagers = get_map_items_by_type(self._state, Villager)
        trees = get_map_items_by_type(self._state, Tree)
        for villager in villagers.values():
            if villager.get_nullable_job() is not None:
                continue
            for tree in trees.values():
                if tree not in self._planned_trees:
                    self._planned_trees.add(tree)
                    villager.set_job({
                        'type': JobType.CUT_TREE,
                        'loc': tree.get_loc(),
                        'tick': tree.cut_tree
                    })
                    break
            
