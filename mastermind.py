from job_mgmt.get_building_jobs import get_building_jobs
from jobs.build_fire_job import BuildFireJob
from jobs.cook_meal_job import CookMealJob
from jobs.cut_tree_job import CutTreeJob
from jobs.feed_fire_job import FeedFireJob
from jobs.fishing_job import FishingJob
from jobs.shear_sheep_job import ShearSheepJob
from map_items.fire import Fire, FireStatus
from map_items.house import House
from map_items.sheep import Sheep
from map_items.villager import Villager
from resource_storage import ResourceType
from state_selectors.map_item_selectors import get_map_items_by_type
from state_selectors.villager_selectors import get_idle_villagers
from world_state import State


class Mastermind:
    def __init__(self, state: State):
        self._state = state
        self._state.clock.on_tick(self._plan)

    def _plan(self):
        self._state.jobs.delete_unassigned_jobs(only_disposable=True)
        self._plan_job_sites()
        self._plan_jobs()
        self._plan_job_assignments()

    def _plan_job_sites(self):
        self._maybe_add_fire()

    def _maybe_add_fire(self):
        wood = self._state.storage.get_amount(ResourceType.WOOD)
        fires = get_map_items_by_type(self._state, Fire)
        if wood > 5 and len(fires) == 0:
            fire = Fire(self._state, 15, 15)

    ###################################
    # Job Planning Logic
    ###################################
    def _plan_jobs(self):
        self._maybe_add_cut_wood_jobs()
        self._maybe_add_fire()
        self._maybe_build_fire()
        self._maybe_feed_fire()
        self._maybe_fish()
        self._maybe_cook_simple_meal()
        self._maybe_shear_sheep()
        self._maybe_add_building_jobs()

    def _maybe_add_cut_wood_jobs(self):
        state = self._state
        jobs = state.jobs
        wood = state.storage.get_amount(ResourceType.WOOD)
        if wood > 50:
            return
        cut_tree_jobs = list(
            filter(lambda job: isinstance(job, CutTreeJob), jobs.get_jobs())
        )
        jobs_to_add = max(0, 2 - len(cut_tree_jobs))
        for ii in range(0, jobs_to_add):
            state.jobs.add_job(CutTreeJob(state=state))
        if jobs_to_add == 0:
            return

    def _maybe_build_fire(self):
        state = self._state
        fires = get_map_items_by_type(self._state, Fire).values()
        for fire in fires:
            if fire.get_status() == FireStatus.BUILDING:
                state.jobs.add_job(
                    BuildFireJob(state=self._state, target_item=fire),
                )

    def _maybe_feed_fire(self):
        state = self._state
        fires = get_map_items_by_type(self._state, Fire).values()
        for fire in fires:
            if fire.can_be_fed_wood():
                state.jobs.add_job(
                    FeedFireJob(state=self._state, target_item=fire),
                )

    def _maybe_fish(self):
        state = self._state
        jobs = state.jobs
        fish = self._state.storage.get_amount(ResourceType.FISH)
        villagers = get_map_items_by_type(state, Villager)
        shortfall = 2 * len(villagers) - fish
        if shortfall > 0:
            fishing_jobs = list(
                filter(
                    lambda job: isinstance(job, FishingJob),
                    jobs.get_jobs(),
                )
            )
            target_jobs = max(1, round(0.5 * shortfall / len(villagers)))
            jobs_to_add = target_jobs - len(fishing_jobs)
            for ii in range(0, jobs_to_add):
                state.jobs.add_job(FishingJob(state=state))

    def _maybe_cook_simple_meal(self):
        state = self._state
        fires = get_map_items_by_type(state, Fire).values()
        if len(fires) == 0:
            return
        jobs = state.jobs
        meals = self._state.storage.get_amount(ResourceType.SIMPLE_MEAL)
        villagers = get_map_items_by_type(state, Villager)
        shortfall = 2 * len(villagers) - meals
        if shortfall > 0:
            cooking_jobs = list(
                filter(
                    lambda job: isinstance(job, CookMealJob),
                    jobs.get_jobs(),
                )
            )
            if len(cooking_jobs) == 0:
                state.jobs.add_job(CookMealJob(state=state))

    def _maybe_shear_sheep(self):
        state = self._state
        sheeps = get_map_items_by_type(state, Sheep)
        for sheep in sheeps.values():
            if sheep.get_wool() > 90:
                state.jobs.add_job(ShearSheepJob(state=state, target_item=sheep))

    def _maybe_add_building_jobs(self):
        state = self._state
        buildings = get_map_items_by_type(state, House)
        for b in buildings.values():
            jobs = get_building_jobs(state, b)
            for job in jobs:
                state.jobs.add_job(job)

    ###################################
    # Job Assignment Logic
    ###################################
    def _plan_job_assignments(self):
        state = self._state
        villagers = get_idle_villagers(self._state)
        jobs = state.jobs.get_unassigned_jobs()
        jobs = list(jobs)
        jobs.sort(key=lambda job: int(job._priority), reverse=True)
        for villager in villagers:
            if villager._is_asleep:
                continue
            if len(jobs) > 0:
                job = jobs.pop()
                job.assign(villager)
