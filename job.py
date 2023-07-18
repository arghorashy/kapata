# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from typing import TYPE_CHECKING
from enum import Enum
from typing import Callable, TypedDict
from utils import Coords

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from villager import Villager

class JobType(Enum):
    CUT_TREE = 1
    BUILD_FIRE = 2

class Job(TypedDict):
    type: JobType
    loc: Coords
    tick: Callable[[], bool]
    villager: Villager | None

