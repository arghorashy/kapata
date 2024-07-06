from map_items.creature import Creature


class ActivityTracker:
    def __init__(self):
        self._curr_activities: dict[Creature, str] = {}

    def set(self, c: Creature, activity: str) -> None:
        self._curr_activities[c] = activity

    def get_activities(self):
        return self._curr_activities

    def get_activity(self, c: Creature) -> str | None:
        if c in self._curr_activities.keys():
            return self._curr_activities[c]
        return None

    