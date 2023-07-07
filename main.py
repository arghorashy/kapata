import time, sys
from colorist import ColorRGB, BgColorRGB
from State import State
from Renderer import Renderer

state = State()
renderer = Renderer(state)

#steel_blue = ColorRGB(70, 130, 180)
#first = True



while True:
    state.clock.tick()
#    timestamp = state.clock.get_real_timedate()
#    if not first:
#        delete_last_line()
#        delete_last_line()
#    print(f"I want this text in {steel_blue}blue{steel_blue.OFF} RGB colors")
#    print(timestamp, state.weather.temp)
#    first = False
    time.sleep(0.05)


