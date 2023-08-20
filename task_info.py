

from enum import Enum
from typing import TypedDict

from world_clock import MINS_IN_HOUR


class TaskName(Enum):
    CUT_TREE = 1

class TaskInfo(TypedDict):
    # Duration in hours for someone of skill 5
    duration_mins: int

task_info: dict[TaskName, TaskInfo] = {
    TaskName.CUT_TREE: {
        "duration_mins": MINS_IN_HOUR * 6,
    }
    
}