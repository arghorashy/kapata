
import time
from Clock import Clock
from Weather import Weather

clock = Clock()
weather = Weather(clock)

while True:
    clock.tick()
    timestamp = clock.get_real_timedate()
    print(timestamp, weather.temp)
    time.sleep(0.05)
