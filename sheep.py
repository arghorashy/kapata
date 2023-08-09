# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations
from creature import Creature
from utils import CharMap


class Sheep(Creature):
    def __init__(self, state, x, y):
        super().__init__(state, x, y)

    def get_shortname(self) -> str:
        return "V{}".format(str(self.get_id()))

    def _vibe(self):
        self._random_walk()

    def render(self) -> CharMap:
        return [
            ['S']
        ]
