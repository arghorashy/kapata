from enum import Enum
from typing import TypedDict


class JobType(Enum):
    DRINK_WATER = 1
    CUT_TREE = 2
    BUILD_FIRE = 3
    FEED_FIRE = 4


class JobTypeInfo(TypedDict):
    detailsDependOnAssignee: bool


JobTypeInfos: dict[JobType, JobTypeInfo] = {
    JobType.DRINK_WATER: {
        "detailsDependOnAssignee": True,
    },
    JobType.CUT_TREE: {
        "detailsDependOnAssignee": True,
    },
    JobType.BUILD_FIRE: {
        "detailsDependOnAssignee": False,
    },
    JobType.FEED_FIRE: {
        "detailsDependOnAssignee": False,
    },
}
