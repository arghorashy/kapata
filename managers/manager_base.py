from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from world_state import State


class ManagerBase(ABC):
    def __init__(self, state: "State"):
        self._state = state

    @abstractmethod
    def manage(self) -> None:
        """Main management method - each manager must implement this"""
        pass
