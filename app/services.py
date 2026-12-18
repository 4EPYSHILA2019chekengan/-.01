
from typing import Dict, List, Optional
from app.database import DatabaseManager
from app.models import MaterialItem, RepairObject, WorkItem
from app.validators import DataValidator, ValidationError


class RepairService:
    """Сервис бизнес-логики системы учета ремонтных работ."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    # --- ОБЪЕКТЫ РЕМОНТА ---

    def add_object(self, name: str, address: str, status: str = "В работе") -> RepairObject:
        DataValidator.validate_object(name, address, status)
        obj_id = self.db.execute_query(
            "INSERT INTO repair_objects (name, address, status) VALUES (?, ?, ?)",
            (name.strip(), address.strip(), status)
        )
        return RepairObject(id=obj_id, name=name.strip(), address=address.strip(), status=status)

    def update_object(self, obj_id: int, name: str, address: str, status: str) -> None:
        DataValidator.validate_object(name, address, status)
        self.db.execute_query(
            "UPDATE repair_objects SET name = ?, address = ?, status = ? WHERE id = ?",
            (name.strip(), address.strip(), status, obj_id)
        )

    def delete_object(self, obj_id: int) -> None:
        self.db.execute_query("DELETE FROM repair_objects WHERE id = ?", (obj_id,))

    def get_objects(
        self,
        search_query: str = "",
        status_filter: str = "Все",
        sort_by: str = "id"
    ) -> List[RepairObject]:
        query = "SELECT id, name, address, status FROM repair_objects WHERE 1=1"
        params = []

        if search_query.strip():
            query += " AND (LOWER(name) LIKE ? OR LOWER(address) LIKE ?)"
            pattern = f"%{search_query.strip().lower()}%"
            params.extend([pattern, pattern])

        if status_filter != "Все":
            query += " AND status = ?"
            params.append(status_filter)

        allowed_sorts = {"id": "id ASC", "name": "name ASC", "status": "status ASC"}
        query += f" ORDER BY {allowed_sorts.get(sort_by, 'id ASC')}"

        rows = self.db.fetch_all(query, tuple(params))
        return [RepairObject(id=r[0], name=r[1], address=r[2], status=r[3]) for r in rows]

    def get_object_by_id(self, obj_id: int) -> Optional[RepairObject]:
        row = self.db.fetch_one(
            "SELECT id, name, address, status FROM repair_objects WHERE id = ?",
            (obj_id,)
        )
        if row:
            return RepairObject(id=row[0], name=row[1], address=row[2], status=row[3])
        return None

    # --- МАТЕРИАЛЫ ---

    def add_material(
        self, object_id: int, name: str, quantity: float, unit: str, unit_price: float
    ) -> MaterialItem:
        if not self.get_object_by_id(object_id):
            raise ValidationError("Указанный объект ремонта не найден.")
        DataValidator.validate_material(name, quantity, unit, unit_price)
        mat_id = self.db.execute_query(
            """INSERT INTO materials (object_id, name, quantity, unit, unit_price)
               VALUES (?, ?, ?, ?, ?)""",
            (object_id, name.strip(), quantity, unit.strip(), unit_price)
        )
        return MaterialItem(
            id=mat_id, object_id=object_id, name=name.strip(),
            quantity=quantity, unit=unit.strip(), unit_price=unit_price
        )

    def delete_material(self, material_id: int) -> None:
        self.db.execute_query("DELETE FROM materials WHERE id = ?", (material_id,))

    def get_materials_by_object(self, object_id: int) -> List[MaterialItem]:
        rows = self.db.fetch_all(
            "SELECT id, object_id, name, quantity, unit, unit_price FROM materials WHERE object_id = ?",
            (object_id,)
        )
        return [
            MaterialItem(id=r[0], object_id=r[1], name=r[2], quantity=r[3], unit=r[4], unit_price=r[5])
            for r in rows]

    # --- РЕМОНТНЫЕ РАБОТЫ ---

    def add_work(
        self, object_id: int, name: str, worker: str, cost: float, status: str = "Запланировано"
    ) -> WorkItem:
        if not self.get_object_by_id(object_id):
            raise ValidationError("Указанный объект ремонта не найден.")
        DataValidator.validate_work(name, worker, cost, status)
        work_id = self.db.execute_query(
            """INSERT INTO works (object_id, name, worker, cost, status)
               VALUES (?, ?, ?, ?, ?)""",
            (object_id, name.strip(), worker.strip(), cost, status)
        )
        return WorkItem(
            id=work_id, object_id=object_id, name=name.strip(),
            worker=worker.strip(), cost=cost, status=status
        )

    def delete_work(self, work_id: int) -> None:
        self.db.execute_query("DELETE FROM works WHERE id = ?", (work_id,))

    def get_works_by_object(self, object_id: int) -> List[WorkItem]:
        rows = self.db.fetch_all(
            "SELECT id, object_id, name, worker, cost, status FROM works WHERE object_id = ?",
            (object_id,)
        )
        return [
            WorkItem(id=r[0], object_id=r[1], name=r[2], worker=r[3], cost=r[4], status=r[5])
            for r in rows
        ]

    # --- РАСЧЕТ ЗАТРАТ ---

    def calculate_object_costs(self, object_id: int) -> Dict[str, float]:
        """Расчет стоимости материалов, работ и итоговых затрат по объекту."""
        materials = self.get_materials_by_object(object_id)
        works = self.get_works_by_object(object_id)

        materials_total = round(sum(m.total_cost for m in materials), 2)
        works_total = round(sum(w.cost for w in works), 2)
        grand_total = round(materials_total + works_total, 2)

        return {
            "materials_cost": materials_total,
            "works_cost": works_total,
            "total_cost": grand_total
        }
