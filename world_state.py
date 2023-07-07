from id_generator import IDGenerator
from weather import Weather
from world_clock import Clock
from world_map import WorldMap


class State:

    def __init__(self):
        self.clock = Clock()
        self.weather = Weather(self.clock)
        self.ids = IDGenerator
        self.map = WorldMap()
