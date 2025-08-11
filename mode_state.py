from enum import Enum


class AppMode(Enum):
    NONE = 1
    RESOURCES = 2
    JOBS = 3
    ACTIVITIES = 4
    INSPECT = 5


class ModeState:
    def __init__(self, mode: AppMode):
        self.mode = mode
        self.capture_keystrokes = False
