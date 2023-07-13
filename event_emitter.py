from typing import Callable
from copy import copy
from emitter_token import EventEmitterToken


class Listener:
    def __init__(self, callback: Callable, with_args: bool):
        self._callback = callback
        self._with_args = with_args

    def __call__(self, *args, **kwargs):
        if self._with_args:
            self._callback(*args, **kwargs)
        else:
            self._callback()


class EventEmitter:
    def __init__(self):
        self._listeners: dict[str, dict[int, Listener]] = dict()
        self._next_id = 1

    def emit(self, event: str, *args, **kwargs):
        if event in self._listeners:
            # Make copy in case a listener adds a new event
            event_listeners = copy(self._listeners[event])
            for listener in event_listeners.values():
                    listener(*args, **kwargs)

    def listen(self, event: str, callback: Callable, with_args: bool = False) -> EventEmitterToken:
        if event not in self._listeners:
            self._listeners[event] = dict()
        id = self._get_id()
        self._listeners[event][id] = Listener(callback, with_args)
        return EventEmitterToken(lambda: self._unlisten(event, id))
    
    def _unlisten(self, event: str, id: int): 
        if event in self._listeners and id in self._listeners[event]:
            del self._listeners[event][id]

    def _get_id(self):
        id = self._next_id
        self._next_id += 1
        return id


