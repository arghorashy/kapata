import event_emitter as events

MINS_IN_HOURS = 60
HOURS_IN_DAYS = 24
DAYS_IN_MONTH = 30
MONTHS_IN_YEAR = 12

MINS_IN_DAYS = MINS_IN_HOURS * HOURS_IN_DAYS
MINS_IN_MONTH = MINS_IN_DAYS * DAYS_IN_MONTH
MINS_IN_YEAR = MINS_IN_MONTH * MONTHS_IN_YEAR


class Clock:
    def __init__(self):
        self.timestep = 0
        self.emitter = events.EventEmitter()

    def get_real_timedate(self):
        return timestep_to_real_timedate(self.timestep)

    def quarter_tick(self):
        self.timestep += 0.25
        self.emitter.emit('quarter_tick', timestep=self.timestep)
        if self.timestep % 1 == 0:
            self.emitter.emit('tick', timestep=self.timestep)

    def on_tick(self, callback):
        self.emitter.on('tick', callback)

    def on_quarter_tick(self, callback):
        self.emitter.on('quarter_tick', callback)


def timestep_to_real_timedate(step):
    year = str(int(step / MINS_IN_YEAR)).zfill(4)
    month = str(int((step % MINS_IN_YEAR) / MINS_IN_MONTH)).zfill(2)
    day = str(int((step % MINS_IN_MONTH) / MINS_IN_DAYS)).zfill(2)
    hour = str(int((step % MINS_IN_DAYS) / MINS_IN_HOURS)).zfill(2)
    minute = str(step % MINS_IN_HOURS).zfill(2)

    return '{}-{}-{} {}:{}'.format(year, month, day, hour, minute)
