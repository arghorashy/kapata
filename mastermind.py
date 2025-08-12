from managers import (
    BuildingManager,
    ClothingManager,
    FireManager,
    FoodManager,
    SheepManager,
    SocialManager,
    WoodManager,
)
from state_selectors.villager_selectors import get_idle_villagers
from world_state import State


class Mastermind:
    def __init__(self, state: State):
        self._state = state

        # Initialize all the managers
        self._wood_manager = WoodManager(state)
        self._food_manager = FoodManager(state)
        self._fire_manager = FireManager(state)
        self._sheep_manager = SheepManager(state)
        self._building_manager = BuildingManager(state)
        self._clothing_manager = ClothingManager(state)
        self._social_manager = SocialManager(state)

        self._state.clock.on_tick(self._plan)

    def _plan(self):
        self._state.jobs.delete_unassigned_jobs(only_disposable=True)
        self._plan_all_systems()
        self._plan_job_assignments()

    def _plan_all_systems(self):
        """Coordinate all the managers to plan their respective systems"""
        self._wood_manager.manage()
        self._food_manager.manage()
        self._fire_manager.manage()
        self._sheep_manager.manage()
        self._building_manager.manage()
        self._clothing_manager.manage()
        self._social_manager.manage()

    def _plan_job_assignments(self):
        """Assign available jobs to idle villagers based on priority"""
        state = self._state
        villagers = get_idle_villagers(self._state)
        jobs = state.jobs.get_unassigned_jobs()
        jobs = list(jobs)
        jobs.sort(key=lambda job: int(job.get_effective_priority()))

        # This is too special case-y for social jobs.
        for villager in villagers:
            if villager._is_asleep:
                continue
            for i in range(len(jobs)):
                if hasattr(jobs[i], "villager1_ref"):
                    if jobs[i].villager1_ref != villager:
                        continue
                jobs[i].assign(villager)
                jobs.remove(jobs[i])
                break

    def set_social_debugger(self, debugger):
        """Set the debugger for the social manager."""
        self._social_manager.set_debugger(debugger)
