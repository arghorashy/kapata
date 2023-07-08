from id_generator import IDGenerator
from weather import Weather
from world_clock import Clock
from world_map import WorldMap
from villager import Villager


class State:

    def __init__(self):
        self.clock = Clock()
        self.weather = Weather(self.clock)
        self.ids = IDGenerator()
        self.map = WorldMap()
        self.map_items = dict()
        self.add_villager(15, 15)
        self.add_villager(16, 15)
        self.add_villager(17, 15)

    def add_villager(self, x, y):
        id = self.ids.next()
        self.map_items[id] = Villager(self, id, x, y)

