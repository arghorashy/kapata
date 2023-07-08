import random

from world_clock import Clock

TEMP_TARGET = 20
TEMP_MAX_DEVIATION = 15
TEMP_MIN = TEMP_TARGET - TEMP_MAX_DEVIATION
TEMP_MAX = TEMP_TARGET + TEMP_MAX_DEVIATION
TEMP_FULL_RANGE = TEMP_MAX - TEMP_MIN
TEMP_NEAR_RANGE = 3


class Weather:
    def __init__(self, clock: Clock):
        self.temp = TEMP_TARGET
        clock.on_tick(self.tick)

    def tick(self, timestep):
        temps = range(TEMP_MIN, TEMP_MAX + 1)
        weights = [0] * len(temps)
        for ii in range(0, len(temps)):
            temp = temps[ii]
            weight = 1

            is_near_last = abs(temp - self.temp) <= TEMP_NEAR_RANGE
            if (is_near_last):
                weight += 500

            is_extreme = TEMP_MAX - temp <= TEMP_NEAR_RANGE
            is_extreme |= (temp - TEMP_MIN <= TEMP_NEAR_RANGE)
            if is_extreme:
                weights[ii] = weight
                continue

            is_near_target = abs(temp - TEMP_TARGET) <= TEMP_NEAR_RANGE
            if is_near_target:
                weight += 100
            else:
                diff = abs(temp - TEMP_TARGET) + 6
                diff_ratio = diff / TEMP_MAX_DEVIATION
                weight += 100 - max(100 * (diff_ratio ** 2), 0)

            weights[ii] = int(weight)
        self.temp = random.choices(temps, weights=weights, k=1)[0]
