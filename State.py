from IDGenerator import IDGenerator
from Weather import Weather
from Clock import Clock
from Map import Map


class State:

    def __init__(self):
        self.clock = Clock()
        self.weather = Weather(self.clock)
        self.ids = IDGenerator
        self.map = Map()
