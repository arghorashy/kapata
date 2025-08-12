# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

from enum import IntEnum, auto
from typing import TYPE_CHECKING

from job_mgmt.job_ledger import JobLedgerAPI
from map_items.map_item_base import MapItemBase
from utils import nonethrows

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from map_items.villager import Villager
    from world_state import State


class JobPriority(IntEnum):
    FIRE_TENDING = auto()
    URGENT_HAULING = auto()
    COOKING = auto()
    HUNTING = auto()
    IMPORTANT_HAULING = auto()
    TAILORING = auto()
    ANIMAL_TENDING = auto()
    CONSTRUCTING = auto()
    WOOD_CHOPPING = auto()
    BUSY_WORK = auto()


class JobBase:
    job_ledger_api: JobLedgerAPI | None = None

    @classmethod
    def set_job_ledger_api(cls, api: JobLedgerAPI):
        cls.job_ledger_api = api

    @classmethod
    def get_job_ledger_api(cls) -> JobLedgerAPI:
        return nonethrows(
            cls.job_ledger_api, "set_job_ledger_api was not called on JobBase."
        )

    def __init__(
        self,
        state: State,
        # lower is higher priority
        priority: JobPriority,
        # Typical duration for a skill of 5
        total_duration_mins: int | None = None,
        target_item: MapItemBase | None = None,
        # Useful if you only want one instance of this job
        # to exist at a time.
        exclude_target_from_hash=False,
        # Most tasks are disposed of when unassigned, but some jobs like the
        # cut_tree_job makes progress on a specific tree, so it shouldn't be
        # dropped unless there is a strong reason to do so.
        not_disposable=False,
    ):
        self._state = state
        self._total_duration_mins = total_duration_mins
        # Don't read this directly, use get_effective_priority() instead
        self._priority = priority
        self._target_item: MapItemBase | None = target_item
        self._villager: "Villager" | None = None
        self._exclude_target_from_hash = exclude_target_from_hash
        self._not_disposable = not_disposable

    def assign(self, villager: "Villager"):
        JobBase.get_job_ledger_api().assign_job(villager, self)
        self.update_job_for_assignment(villager)

    def unassign(self):
        JobBase.get_job_ledger_api().unassign_job(self)
        self.update_job_for_unassignment()

    def update_job_for_assignment(self, villager: "Villager"):
        self._villager = villager

    def update_job_for_unassignment(self):
        self._villager = None

    def get_target_item(self) -> MapItemBase | None:
        return self._target_item

    def tick(self):
        raise Exception("tick() not implemented.")

    def get_percent_progress_per_tick(self) -> float:
        return 100 / nonethrows(self._total_duration_mins)

    def get_job_name(self) -> str:
        raise Exception("get_job_name() not implemented.")

    def get_effective_priority(self) -> JobPriority:
        """Get the effective priority considering any dynamic overrides."""
        if hasattr(self, "get_dynamic_priority"):
            return self.get_dynamic_priority()
        return self._priority

    def get_assignee(self) -> "Villager" | None:
        return self._villager

    def remove(self):
        JobBase.get_job_ledger_api().remove_job(self)

    def __repr__(self):
        return "~".join(self._repr())

    def __hash__(self):
        repr = self._repr()
        if self._exclude_target_from_hash:
            return hash(repr[0])
        else:
            return hash("{}~{}".format(repr[0], repr[1]))

    def __eq__(self, other):
        return hash(self) == hash(other)

    def _repr(self) -> list[str]:
        villager = self._villager
        villager = villager if villager is not None else "Not Assigned"
        target = self._target_item
        target = target if target is not None else "No Target"
        return [self.__class__.__name__, str(target), str(villager)]
