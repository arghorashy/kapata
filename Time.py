
MINS_IN_HOURS = 60
HOURS_IN_DAYS = 24
DAYS_IN_MONTH = 30
MONTHS_IN_YEAR = 12

MINS_IN_DAYS = MINS_IN_HOURS * HOURS_IN_DAYS
MINS_IN_MONTH = MINS_IN_DAYS * DAYS_IN_MONTH
MINS_IN_YEAR = MINS_IN_MONTH * MONTHS_IN_YEAR

class Time:
    
    def __init__(self):
        self.timestep = 0

    def get_real_timedate(self):
        return timestep_to_real_timedate(self.timestep)
    
    def increment_timestep(self):
        self.timestep += 1

def timestep_to_real_timedate(step):
    year = str(int(step / MINS_IN_YEAR)).zfill(4)
    month = str(int((step % MINS_IN_YEAR) / MINS_IN_MONTH)).zfill(2)
    day = str(int((step % MINS_IN_MONTH) / MINS_IN_DAYS)).zfill(2)
    hour = str(int((step % MINS_IN_DAYS) / MINS_IN_HOURS)).zfill(2)
    minute = str(step % MINS_IN_HOURS).zfill(2)

    return '{}-{}-{} {}:{}'.format(year, month, day, hour, minute)
