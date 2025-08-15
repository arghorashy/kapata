from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from map_items.villager import Villager


class InstinctBase(ABC):
    """Base class for villager instincts that drive specific behaviors."""

    def __init__(self, villager: "Villager"):
        self.villager = villager
        self.state = villager._state

    @abstractmethod
    def tick(self) -> None:
        """Called each tick to update this system."""
        pass

    @abstractmethod
    def is_busy(self) -> bool:
        """Return True if this system is currently busy (villager should not do other activities)."""
        pass

    @abstractmethod
    def get_activity(self) -> str:
        """Return the current activity for this system, or empty string if idle."""
        pass
