from fire import Fire
from job_selectors import get_how_many_jobs_by_type
from job import JobType
from map_item_selectors import get_fires_to_feed, get_map_items_by_type
from resource_storage import ResourceType
from tree import Tree
from world_state import State
from villager import Villager

class Mastermind:
    def __init__(self, state: State):
        self._state = state
        self._state.clock.on_tick(self._plan)
        
        self._planned_trees: set[Tree] = set()

    def _plan(self):
        state = self._state
        villagers = get_map_items_by_type(state, Villager)
        trees = get_map_items_by_type(state, Tree)
        for villager in villagers.values():
            if villager.get_nullable_job() is not None:
                continue
            elif self._should_build_fire():
                fire = Fire(self._state, 15, 15)
                state.jobs[villager.get_id()] = {
                    'type': JobType.BUILD_FIRE,
                    'loc': fire.get_loc(),
                    'tick': fire.build_fire,
                    'villager': villager,
                }
            elif self._should_cut_trees():
                for tree in trees.values():
                    if tree not in self._planned_trees:
                        self._planned_trees.add(tree)
                        state.jobs[villager.get_id()] = {
                            'type': JobType.BUILD_FIRE,
                            'loc': tree.get_loc(),
                            'tick': tree.cut_tree,
                            'villager': villager,
                        }
                        break
                continue
            
    def _should_cut_trees(self):
        wood = self._state.storage.get_amount(ResourceType.WOOD)
        trees = get_map_items_by_type(self._state, Tree)
        cutting_trees = get_how_many_jobs_by_type(self._state, JobType.CUT_TREE)
        return wood < 50 and len(trees) > 0 and cutting_trees < 2
    
    def _should_build_fire(self):
        wood = self._state.storage.get_amount(ResourceType.WOOD)
        fires = get_map_items_by_type(self._state, Fire)
        return wood > 5 and len(fires) == 0
        
            