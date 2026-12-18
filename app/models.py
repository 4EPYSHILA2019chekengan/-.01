
from dataclasses import dataclass
from typing import Optional


@dataclass
class RepairObject:
    """Модель объекта ремонта (квартира, офис, автомобиль и т.д.)."""
    name: str
    address: str
    status: str = "В работе"
    id: Optional[int] = None


@dataclass
class MaterialItem:
    """Модель строительного/расходного материала."""
    object_id: int
    name: str
    quantity: float
    unit: str
    unit_price: float
    id: Optional[int] = None

    @property
    def total_cost(self) -> float:
        return round(self.quantity * self.unit_price, 2)


@dataclass
class WorkItem:
    """Модель выполненной ремонтной работы."""
    object_id: int
    name: str
    worker: str
    cost: float
    status: str = "Запланировано"
    id: Optional[int] = None


