from colorist import ColorRGB
from job import Job
from map_item_base import MapItemBase
from resource_storage import ResourceType
from utils import CharMap
from world_types import JobType

colour = ColorRGB(5, 97, 23)
coloured_char = f"{colour}T{colour.OFF}"

class Tree(MapItemBase):
    def __init__(self, state, x, y):
        super().__init__(state, x, y, True)
        self._hitpoints = 100

    def create_cut_tree_job(self) -> Job:
        def tick(job) -> bool:
            self._hitpoints -= 25
            if self._hitpoints > 0:
                return False
            self._state.storage.increment_resource(ResourceType.WOOD, 50)
            job.completed = True
            self.die()
            return True
        return Job(self._state, JobType.CUT_TREE, self, self.get_loc(), tick)

    def render(self) -> CharMap:
        T = coloured_char
        return [
            [T]
        ]
    
