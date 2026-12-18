
class ValidationError(ValueError):
    """Исключение при некорректных входных данных."""
    pass


class DataValidator:
    """Класс для валидации данных объектов, материалов и работ."""

    VALID_OBJECT_STATUSES = ("Запланирован", "В работе", "Завершен")
    VALID_WORK_STATUSES = ("Запланировано", "В процессе", "Выполнено")

    @classmethod
    def validate_object(cls, name: str, address: str, status: str) -> None:
        if not name or not name.strip():
            raise ValidationError("Название объекта ремонта не может быть пустым.")
        if len(name.strip()) < 3:
            raise ValidationError("Название объекта должно содержать минимум 3 символа.")
        if not address or not address.strip():
            raise ValidationError("Адрес/описание объекта не может быть пустым.")
        if status not in cls.VALID_OBJECT_STATUSES:
            raise ValidationError(f"Недопустимый статус объекта: {status}.")

    @classmethod
    def validate_material(cls, name: str, quantity: float, unit: str, unit_price: float) -> None:
        if not name or not name.strip():
            raise ValidationError("Наименование материала не может быть пустым.")
        if not unit or not unit.strip():
            raise ValidationError("Единица измерения не может быть пустой.")
        if quantity <= 0:
            raise ValidationError("Количество материала должно быть больше 0.")
        if unit_price < 0:
            raise ValidationError("Цена за единицу не может быть отрицательной.")

    @classmethod
    def validate_work(cls, name: str, worker: str, cost: float, status: str) -> None:
        if not name or not name.strip():
            raise ValidationError("Наименование работы не может быть пустым.")
        if not worker or not worker.strip():
            raise ValidationError("Исполнитель работы не может быть пустым.")
        if cost < 0:
            raise ValidationError("Стоимость работы не может быть отрицательной.")
        if status not in cls.VALID_WORK_STATUSES:
            raise ValidationError(f"Недопустимый статус работы: {status}.")


def validate_positive_number():
    return None