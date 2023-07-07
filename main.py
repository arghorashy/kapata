import time

from State import State

state = State()

while True:
    state.clock.tick()
    timestamp = state.clock.get_real_timedate()
    print(timestamp, state.weather.temp)
    time.sleep(0.05)
