from enum import Enum


class Terrain(Enum):
    WATER = 1
    GRASS = 2
    TREE = 3

class JobType(Enum):
    DRINK_WATER = 1
    CUT_TREE = 2
    BUILD_FIRE = 3
    FEED_FIRE = 4