from fire import Fire
from job_selectors import get_how_many_jobs_by_type, get_unassigned_jobs
from map_item_selectors import get_fires_to_feed, get_idle_villagers, get_map_items_by_type
from resource_storage import ResourceType
from tree import Tree
from world_state import State
from villager import Villager
from world_types import JobType

class Mastermind:
    def __init__(self, state: State):
        self._state = state
        self._state.clock.on_tick(self._plan)

    def _plan(self):
        self._plan_jobs()
        self._plan_job_assignments()

    ###################################
    # Job Planning Logic
    ###################################
    def _plan_jobs(self):
        self._maybe_add_cut_wood_jobs()
        self._maybe_add_fire()
        self._maybe_feed_fire()
        

    def _maybe_add_cut_wood_jobs(self):
        state = self._state
        wood = state.storage.get_amount(ResourceType.WOOD)
        if wood > 50:
            return
        jobs = state.jobs.get_jobs()
        trees_with_cut_job = set()
        for job in jobs:
            if isinstance(job.target_item, Tree) and job.type == JobType.CUT_TREE:
                trees_with_cut_job.add(job.target_item)
        jobs_to_add = max(0, 2 - len(trees_with_cut_job))
        if jobs_to_add == 0:
            return
        
        trees = set(get_map_items_by_type(state, Tree).values())
        trees_without_cut_jobs = trees.difference(trees_with_cut_job)
        for ii in range(0, jobs_to_add + 1):
            if len(trees_without_cut_jobs) == 0:
                return
            tree = trees_without_cut_jobs.pop()
            state.jobs.create_job(tree.create_cut_tree_job())
    
    def _maybe_add_fire(self):
        wood = self._state.storage.get_amount(ResourceType.WOOD)
        fires = get_map_items_by_type(self._state, Fire)
        if wood > 5 and len(fires) == 0:
            Fire(self._state, 15, 15)

    def _maybe_feed_fire(self):
        state = self._state
        fires = get_map_items_by_type(self._state, Fire).values()
        for fire in fires:
            if fire.can_be_fed_wood():
                state.jobs.create_job(fire.create_feed_fire_job())


    ###################################
    # Job Assignment Logic
    ###################################
    def _plan_job_assignments(self):
        state = self._state
        villagers = get_idle_villagers(self._state)
        jobs = get_unassigned_jobs(self._state)
        for villager in villagers:
            if len(jobs) > 0:
                job = jobs.pop()
                state.jobs.assign_job(villager, job)
