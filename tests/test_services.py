import os
import tempfile
import unittest
from app.database import DatabaseManager
from app.services import RepairService


class TestRepairService(unittest.TestCase):

    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        self.db = DatabaseManager(self.temp_db.name)
        self.service = RepairService(self.db)

    def tearDown(self):
        if os.path.exists(self.temp_db.name):
            os.remove(self.temp_db.name)

    def test_create_and_get_object(self):
        obj = self.service.add_object("Капитальный ремонт гаража", "ГСК-4, бокс 12", "Запланирован")
        objects = self.service.get_objects()
        self.assertEqual(len(objects), 1)
        self.assertEqual(objects[0].name, "Капитальный ремонт гаража")
        self.assertEqual(objects[0].id, obj.id)

    def test_search_and_filter_objects(self):
        self.service.add_object("Ремонт квартиры", "ул. Мира, 5", "В работе")
        self.service.add_object("Отделка балкона", "пр-т Победы, 12", "Завершен")

        found = self.service.get_objects(search_query="балкон")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].name, "Отделка балкона")

        filtered = self.service.get_objects(status_filter="В работе")
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].name, "Ремонт квартиры")

    def test_calculate_object_costs(self):
        obj = self.service.add_object("Ремонт ванной", "ул. Садовая, 3", "В работе")
        self.service.add_material(obj.id, "Плитка", 10.0, "кв.м", 1200.0)
        self.service.add_material(obj.id, "Затирка", 2.0, "кг", 450.0)
        self.service.add_work(obj.id, "Укладка плитки", "Мастер О.В.", 15000.0, "Выполнено")

        costs = self.service.calculate_object_costs(obj.id)
        self.assertEqual(costs["materials_cost"], 12900.0)
        self.assertEqual(costs["works_cost"], 15000.0)
        self.assertEqual(costs["total_cost"], 27900.0)

    def test_cascade_delete_object(self):
        obj = self.service.add_object("Тестовый объект", "Адрес 1", "В работе")
        self.service.add_material(obj.id, "Гипсокартон", 5.0, "лист", 400.0)
        self.service.add_work(obj.id, "Монтаж перегородки", "Бригада 1", 5000.0, "Запланировано")

        self.service.delete_object(obj.id)
        self.assertEqual(len(self.service.get_objects()), 0)
        self.assertEqual(len(self.service.get_materials_by_object(obj.id)), 0)
        self.assertEqual(len(self.service.get_works_by_object(obj.id)), 0)


if __name__ == "__main__":
    unittest.main()