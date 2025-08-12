# Needed to avoid circular dependencies due to type hints.
from __future__ import annotations

import time
from typing import TYPE_CHECKING

from custom_logging import debug_log
from emitter_token import EmitterTokenBase
from event_emitter import EventEmitter

# Needed to avoid circular dependencies due to type hints.
if TYPE_CHECKING:
    from world_state import State

MINS_IN_HOUR = 60
HOURS_IN_DAYS = 24
DAYS_IN_MONTH = 30
MONTHS_IN_YEAR = 12

# One minute in simulation is a tick
MINS_IN_DAY = MINS_IN_HOUR * HOURS_IN_DAYS
MINS_IN_MONTH = MINS_IN_DAY * DAYS_IN_MONTH
MINS_IN_YEAR = MINS_IN_MONTH * MONTHS_IN_YEAR
DAYS_IN_YEAR = DAYS_IN_MONTH * MONTHS_IN_YEAR


class Clock:
    def __init__(self, state: State):
        self._state = state
        self._timestep = 0
        self._emitter = EventEmitter()

    def get_current_time_ms(self) -> int:
        return round(time.time() * 1000.0)

    def run_clock(self, tick_duration_ms: int):
        quarter_tick_duration = tick_duration_ms / 4
        while True:
            start_time = self.get_current_time_ms()
            time_passed = self.get_current_time_ms() - start_time
            # Handle user input while waiting for the next quarter tick
            while time_passed < quarter_tick_duration:
                time_left = quarter_tick_duration - time_passed
                if self._state.user_input.wait_for_user_input(round(time_left)):
                    self._emitter.emit(
                        "rerender_for_user_input", timestep=self._timestep
                    )
                time_passed = self.get_current_time_ms() - start_time
            self.quarter_tick()

    def get_real_timedate(self):
        return timestep_to_real_timedate(self._timestep)

    def get_real_date(self):
        return timestep_to_real_date(self._timestep)

    def quarter_tick(self):
        self._timestep += 0.25
        self._emitter.emit("quarter_tick", timestep=self._timestep)
        if self._timestep % 1 == 0:
            self._emitter.emit("tick", timestep=self._timestep)
        if self._timestep % MINS_IN_HOUR == 0:
            self._emitter.emit("hour", timestep=self._timestep)
        if self._timestep % MINS_IN_DAY == 0:
            self._emitter.emit("new_day", timestep=self._timestep)
        if self._timestep % MINS_IN_MONTH == 0:
            self._emitter.emit("month", timestep=self._timestep)

    def on_tick(self, callback, with_args: bool = False) -> EmitterTokenBase:
        return self._emitter.listen("tick", callback, with_args)

    def on_quarter_tick(self, callback, with_args: bool = False) -> EmitterTokenBase:
        return self._emitter.listen("quarter_tick", callback, with_args)

    def on_new_day(self, callback, with_args: bool = False) -> EmitterTokenBase:
        return self._emitter.listen("new_day", callback, with_args)

    def on_hour(self, callback, with_args: bool = False) -> EmitterTokenBase:
        return self._emitter.listen("hour", callback, with_args)

    def on_month(self, callback, with_args: bool = False) -> EmitterTokenBase:
        return self._emitter.listen("month", callback, with_args)

    def on_rerender_for_user_input(self, callback) -> EmitterTokenBase:
        return self._emitter.listen("rerender_for_user_input", callback, True, True)

    def get_time(self) -> int:
        """Get the current simulation time in minutes."""
        return int(self._timestep)

    def get_hours(self) -> float:
        return self._timestep % MINS_IN_DAY / MINS_IN_HOUR

    def is_dark(self) -> bool:
        curr_hour = self.get_hours()
        return curr_hour < 6 or curr_hour > 21


def timestep_to_real_date(step):
    year = str(int(step / MINS_IN_YEAR)).zfill(4)
    month = str(int((step % MINS_IN_YEAR) / MINS_IN_MONTH) + 1).zfill(2)
    day = str(int((step % MINS_IN_MONTH) / MINS_IN_DAY) + 1).zfill(2)

    return "{}-{}-{}".format(year, month, day)


def timestep_to_real_timedate(step):
    date = timestep_to_real_date(step)
    hour = str(int((step % MINS_IN_DAY) / MINS_IN_HOUR)).zfill(2)
    minute = str(round(step % MINS_IN_HOUR)).zfill(2)

    return "{} {}:{}".format(date, hour, minute)
