from typing import Callable


class EmitterTokenBase:
    def __init__(self):
        self._unlisteners = []
        self._listener_suspeders = []
        self._listener_resumers = []

    def unlisten(self):
        for unlisten in self._unlisteners:
            unlisten()

    def suspend(self):
        for suspend in self._listener_suspeders:
            suspend()

    def resume(self):
        for resume in self._listener_resumers:
            resume()

    def absorb(self, token: "EmitterTokenBase"):
        for unlistener in token._unlisteners:
            self._unlisteners.append(unlistener)
        for suspend in token._listener_suspeders:
            self._listener_suspeders.append(suspend)
        for resume in token._listener_resumers:
            self._listener_resumers.append(resume)

    def absorb_multiple(self, tokens: list["EmitterTokenBase"]):
        for token in tokens:
            self.absorb(token)


class EventEmitterToken(EmitterTokenBase):
    def __init__(self, unlisten: Callable, suspend: Callable, resume: Callable):
        super().__init__()
        self._unlisteners.append(unlisten)
        self._listener_suspeders.append(suspend)
        self._listener_resumers.append(resume)
