from emitter_token import EmitterTokenBase, EventEmitterToken
from event_emitter import EventEmitter

MINS_IN_HOURS = 60
HOURS_IN_DAYS = 24
DAYS_IN_MONTH = 30
MONTHS_IN_YEAR = 12

MINS_IN_DAYS = MINS_IN_HOURS * HOURS_IN_DAYS
MINS_IN_MONTH = MINS_IN_DAYS * DAYS_IN_MONTH
MINS_IN_YEAR = MINS_IN_MONTH * MONTHS_IN_YEAR

class Clock:
    def __init__(self):
        self._timestep = 0
        self._emitter = EventEmitter()

    def get_real_timedate(self):
        return timestep_to_real_timedate(self._timestep)

    def quarter_tick(self):
        self._timestep += 0.25
        self._emitter.emit('quarter_tick', timestep=self._timestep)
        if self._timestep % 1 == 0:
            self._emitter.emit('tick', timestep=self._timestep)

    def on_tick(self, callback, with_args: bool = False) -> EmitterTokenBase:
        return self._emitter.listen('tick', callback, with_args)

    def on_quarter_tick(self, callback, with_args: bool = False) -> EmitterTokenBase:
        return self._emitter.listen('quarter_tick', callback, with_args)

def timestep_to_real_timedate(step):
    year = str(int(step / MINS_IN_YEAR)).zfill(4)
    month = str(int((step % MINS_IN_YEAR) / MINS_IN_MONTH)).zfill(2)
    day = str(int((step % MINS_IN_MONTH) / MINS_IN_DAYS)).zfill(2)
    hour = str(int((step % MINS_IN_DAYS) / MINS_IN_HOURS)).zfill(2)
    minute = str(step % MINS_IN_HOURS).zfill(2)

    return '{}-{}-{} {}:{}'.format(year, month, day, hour, minute)
