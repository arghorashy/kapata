from functools import update_wrapper, wraps
from typing import Any, Callable

from custom_logging import debug_log


class InvocationSkipper:
    def __init__(self, fun: Callable, ctr_target: int):
        self._fun = fun
        self._ctr_target = ctr_target
        self._ctr = ctr_target

    def __call__(self, *args, **kwargs):
        self._ctr += 1
        if self._ctr % self._ctr_target == 0:
            self._fun(*args, **kwargs)
