from IDGenerator import IDGenerator
from Weather import Weather
from Clock import Clock
from WorldMap import WorldMap


class State:

    def __init__(self):
        self.clock = Clock()
        self.weather = Weather(self.clock)
        self.ids = IDGenerator
        self.map = WorldMap()
