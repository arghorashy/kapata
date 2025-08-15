from instincts.instinct_base import InstinctBase
from resource_storage import ResourceType


class ClothingInstinct(InstinctBase):
    """Manages a villager's clothing needs and wear."""

    def __init__(self, villager):
        super().__init__(villager)
        # Clothing attributes
        self._wearing_clothes = False
        self._clothes_wear_timer = 0
        self.CLOTHES_DURABILITY_MINS = 60  # 1 hour of wear time

    def tick(self) -> None:
        """Update clothing wear and try to put on clothes if needed."""
        # Check if we need to put on clothes
        if not self._wearing_clothes:
            self._try_put_on_clothes()
            return

        self._clothes_wear_timer += 1

        if self._clothes_wear_timer >= self.CLOTHES_DURABILITY_MINS:
            # Clothes are worn out
            self._wearing_clothes = False
            self._clothes_wear_timer = 0

    def is_busy(self) -> bool:
        """Clothing system is never busy - it doesn't prevent other activities."""
        return False

    def get_activity(self) -> str:
        """Return current clothing activity."""
        if not self._wearing_clothes:
            return "putting on clothes"
        return ""

    def _try_put_on_clothes(self) -> None:
        """Try to put on clothes from storage"""
        storage = self.state.storage
        clothes_available = storage.get_amount(ResourceType.CLOTHES)

        if clothes_available > 0:
            # Take one set of clothes from storage
            storage.increment_resource(ResourceType.CLOTHES, -1)
            self._wearing_clothes = True
            self._clothes_wear_timer = 0

    def is_wearing_clothes(self) -> bool:
        """Check if villager is currently wearing clothes"""
        return self._wearing_clothes

    def get_clothing_status(self) -> dict:
        """Get clothing status for debugging"""
        return {
            "wearing_clothes": self._wearing_clothes,
            "clothes_wear_timer": self._clothes_wear_timer,
            "clothes_durability_mins": self.CLOTHES_DURABILITY_MINS,
            "clothes_remaining_mins": (
                max(0, self.CLOTHES_DURABILITY_MINS - self._clothes_wear_timer)
                if self._wearing_clothes
                else 0
            ),
        }
