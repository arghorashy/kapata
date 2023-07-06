
import time
import random
import Time

TEMP_TARGET = 20
TEMP_MAX_DEVIATION = 15
MIN_TEMP = TEMP_TARGET - TEMP_MAX_DEVIATION
MAX_TEMP = TEMP_TARGET + TEMP_MAX_DEVIATION
TEMP_FULL_RANGE = MAX_TEMP - MIN_TEMP
TEMP_NEAR_RANGE = 3


def calc_next_temp(curr_temp):
    temps = range(MIN_TEMP, MAX_TEMP + 1)
    weights = [0] * len(temps)
    for ii in range(0, len(temps)):
        temp = temps[ii]
        weight = 1

        is_near_last = abs(temp - curr_temp) <= TEMP_NEAR_RANGE
        if (is_near_last):
            weight += 500

        is_extreme = MAX_TEMP - temp <= TEMP_NEAR_RANGE
        is_extreme |= (temp - MIN_TEMP <= TEMP_NEAR_RANGE)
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
    return random.choices(temps, weights=weights, k=1)[0]


sim_time = Time.Time();
curr_temp = TEMP_TARGET

while True:
    sim_time.increment_timestep()
    curr_temp = calc_next_temp(curr_temp)

    timestamp = sim_time.get_real_timedate()
    curr_temp = calc_next_temp(curr_temp)
    print(timestamp, curr_temp)
    time.sleep(0.05)
