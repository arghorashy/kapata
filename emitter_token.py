from typing import Callable

class EmitterTokenBase:
    def __init__(self):
        self.unlisteners = []

    def unlisten(self):
        for unlisten in self.unlisteners:
            unlisten()

    def absorb(self, token: 'EmitterTokenBase'):
        for unlistener in token.unlisteners:
            self.unlisteners.append(unlistener)

    def absorb_multiple(self, tokens: list['EmitterTokenBase']):
        for token in tokens:
            self.absorb(token)


class EventEmitterToken(EmitterTokenBase):
    def __init__(self, unlisten: Callable):
        super().__init__()
        self.unlisteners.append(unlisten)

