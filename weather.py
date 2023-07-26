import math
import random
from world_clock import MINS_IN_DAY, MINS_IN_HOUR, Clock
from custom_logging import debug_log

TEMP_TARGET = 20
TEMP_MAX_DEVIATION = 15
TEMP_MIN = TEMP_TARGET - TEMP_MAX_DEVIATION
TEMP_MAX = TEMP_TARGET + TEMP_MAX_DEVIATION
TEMP_FULL_RANGE = TEMP_MAX - TEMP_MIN
TEMP_NEAR_RANGE = 3
EXPECTED_LOW_DEVIATION = 10


class Weather:
    def __init__(self, clock: Clock):
        self._daily_high = TEMP_TARGET
        self._current_temp = TEMP_TARGET - EXPECTED_LOW_DEVIATION
        clock.on_tick(self._tick, True)
        clock.on_new_day(self._compute_next_daily_high)

    def get_curr_temp(self):
        return round(self._current_temp, 1)

    def _tick(self, timestep):
        high = self._daily_high
        curr = self._current_temp
        cos_amp = EXPECTED_LOW_DEVIATION / 2
        # Have the cycle take a whole day.
        # Have the min happen at 3am and the max at 3pm
        cos_arg = (timestep * 2 * math.pi / MINS_IN_DAY) - 3 * MINS_IN_HOUR
        expected_current = cos_amp * math.cos(cos_arg) + high - cos_amp
        # The cosine curve will change abruptly when _daily_high gets updated.
        # Don't abruptly update to the new cosine curve - use an average to get
        # there somewhat smoothly.
        self._current_temp = (curr + expected_current) / 2
        debug_log("curr: %0.1f  high: %0.1f  expected: %0.1f" % (
            curr, 
            high, 
            expected_current,
        ))

    def _compute_next_daily_high(self):
        temps = range(TEMP_MIN, TEMP_MAX + 1)
        weights = [0] * len(temps)
        for ii in range(0, len(temps)):
            temp = temps[ii]
            weight = 1

            is_near_last = abs(temp - self._daily_high) <= TEMP_NEAR_RANGE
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
        self._daily_high = random.choices(temps, weights=weights, k=1)[0]
