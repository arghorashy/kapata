from enum import Enum

from colorist import ColorRGB

from map_items.map_item_base import MapItemBase
from resource_storage import ResourceType
from utils import CharMap


class BuildingStatus(Enum):
    BUILDING = 1
    BUILT = 2


CONSTRUCTION_MATLS_PER_PERCENT: dict[ResourceType, int] = {ResourceType.WOOD: 50}

# The material for the next 10% of the construction progress is
# considered urgent.
URGENT_PERCENT = 10


class MaterialNeedScope(Enum):
    TOTAL = 1
    URGENT = 2


class House(MapItemBase):
    def __init__(self, state, x, y):
        self._status = BuildingStatus.BUILDING
        super().__init__(state, x, y, is_static=True)

        self._status = BuildingStatus.BUILDING
        self._construction_progress = 0

        self._construction_matls: dict[ResourceType, float] = {}
        for resource in CONSTRUCTION_MATLS_PER_PERCENT:
            self._construction_matls[resource] = 0

        self._construction_date = None

    def get_matls_for_construction(
        self, scope: MaterialNeedScope
    ) -> dict[ResourceType, int] | None:
        needed = {}
        progress = self._construction_progress
        percents = 100 - progress
        if scope == MaterialNeedScope.URGENT:
            percents = min(URGENT_PERCENT, percents)
        all_0s = True
        for resource in self._construction_matls.keys():
            amt = (
                percents * CONSTRUCTION_MATLS_PER_PERCENT[resource]
                - self._construction_matls[resource]
            )
            if amt > 0:
                needed[resource] = amt
                all_0s = False
        if all_0s:
            return None
        return needed

    def can_build(self, progress: float):
        for resource in self._construction_matls.keys():
            per_percent = CONSTRUCTION_MATLS_PER_PERCENT[resource]
            progress = min(progress, 100 - self._construction_progress)
            needed_for_progress = progress * per_percent
            onsite = self._construction_matls[resource]
            lacking_for_progress = needed_for_progress - onsite
            if lacking_for_progress > 0:
                return False
        return True

    def drop_off_matls(self, resource, amt):
        self._construction_matls[resource] += amt

    def build(self, progress: float):
        if not self.can_build(progress):
            return
        for resource in self._construction_matls.keys():
            per_percent = CONSTRUCTION_MATLS_PER_PERCENT[resource]
            needed_for_progress = progress * per_percent
            self._construction_matls[resource] -= needed_for_progress
        self._construction_progress += progress
        if self._construction_progress >= 100:
            self._status = BuildingStatus.BUILT
            self._construction_date = self._state.clock.get_real_date()

    def get_status(self) -> BuildingStatus:
        return self._status

    def get_info(self):
        info = super().get_info()
        details = []
        details.append(("status", self._status.name.lower()))
        if self._status == BuildingStatus.BUILDING:
            details.extend(
                [
                    ("progress", str(round(self._construction_progress, 2)) + "%"),
                ]
            )
            work_left = 100 - self._construction_progress
            for resource in self._construction_matls.keys():
                resources_needed = str(
                    round(work_left * CONSTRUCTION_MATLS_PER_PERCENT[resource])
                )
                resources_avail = str(round(self._construction_matls[resource]))
                details.extend(
                    [
                        (
                            resource.name.lower(),
                            resources_avail + "/" + resources_needed,
                        ),
                    ]
                )
        if self._construction_date is not None:
            details.append(("built", self._construction_date))

        info.set_details(details)
        return info

    def render(self) -> CharMap:
        shape = [
            ["H", "-", "+"],
            ["|", " ", "|"],
            ["+", "-", "H"],
        ]
        in_construction = self._status == BuildingStatus.BUILDING
        colour = ColorRGB(128, 128, 128) if in_construction else ColorRGB(255, 255, 255)
        for jj in range(0, len(shape)):
            row = shape[jj]
            for ii in range(0, len(row)):
                char = row[ii]
                shape[jj][ii] = f"{colour}{char}{colour.OFF}"
        return shape
