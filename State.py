from IDGenerator import IDGenerator
from Weather import Weather
from Clock import Clock


class State:

    def __init__(self):
        self.clock = Clock()
        self.weather = Weather(self.clock)
        self.ids = IDGenerator
