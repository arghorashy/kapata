from enum import Enum
from typing import Mapping, TypeAlias, TypedDict


class ResourceType(Enum):
    WOOD = 1
    FOOD = 2


ResourceNames: Mapping[ResourceType, str] = {
    ResourceType.WOOD: 'wood',
    ResourceType.FOOD: 'food',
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

    def get_resource_info(self) -> list[ResourceInfo]:
        output = []
        for (type, amount) in self._amounts.items():
            output.append({
                'type': type,
                'name': ResourceNames[type],
                'amount': amount,
                'list_entry': f"{ResourceNames[type]}: {amount}"
            })
        output.sort(key=lambda info: info['name'])
        return output
        

