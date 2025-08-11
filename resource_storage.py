from enum import Enum
from typing import Mapping, TypedDict


class ResourceType(Enum):
    WOOD = 1
    FISH = 2
    SIMPLE_MEAL = 3
    WOOL = 4
    CLOTHES = 5


ResourceNames: Mapping[ResourceType, str] = {
    ResourceType.WOOD: "wood",
    ResourceType.FISH: "fish",
    ResourceType.SIMPLE_MEAL: "simple_meal",
    ResourceType.WOOL: "wool",
    ResourceType.CLOTHES: "clothes",
}


class ResourceInfo(TypedDict):
    type: ResourceType
    name: str
    amount: int
    list_entry: str


class ResourceStorage:
    def __init__(self):
        self._amounts: dict[ResourceType, int] = dict()

    def increment_resource(self, type: ResourceType, delta: int):
        if type not in self._amounts:
            self._amounts[type] = 0
        self._amounts[type] += delta

    def get_amount(self, type: ResourceType) -> int:
        if type not in self._amounts:
            return 0
        return self._amounts[type]

    def take_from(self, other: "ResourceStorage", type: ResourceType, amount: int):
        other.increment_resource(type, -amount)
        self.increment_resource(type, amount)

    def get_resource_info(self) -> list[ResourceInfo]:
        output = []
        for type, amount in self._amounts.items():
            output.append(
                {
                    "type": type,
                    "name": ResourceNames[type],
                    "amount": amount,
                    "list_entry": f"{ResourceNames[type]}: {amount}",
                }
            )
        output.sort(key=lambda info: info["name"])
        return output
