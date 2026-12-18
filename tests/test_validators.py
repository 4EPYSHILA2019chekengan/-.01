import unittest


from app.validators import DataValidator, ValidationError


class TestDataValidator(unittest.TestCase):

    def test_valid_object_passes(self):
        DataValidator.validate_object("Ремонт офиса", "ул. Ленина, 10", "В работе")

    def test_empty_object_name_raises_error(self):
        with self.assertRaises(ValidationError):
            DataValidator.validate_object("", "ул. Ленина, 10", "В работе")

    def test_negative_material_quantity_raises_error(self):
        with self.assertRaises(ValidationError):
            DataValidator.validate_material("Краска белая", -2.0, "л", 500.0)

    def test_negative_work_cost_raises_error(self):
        with self.assertRaises(ValidationError):
            DataValidator.validate_work("Покраска стен", "Сидоров К.П.", -1000.0, "Запланировано")


if __name__ == "__main__":
    unittest.main()