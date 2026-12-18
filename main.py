
import tkinter as tk
from app.database import DatabaseManager
from app.interface import RepairAppGUI
from app.services import RepairService


def seed_demo_data(service: RepairService) -> None:
    """Заполняет базу демонстрационными данными при первом запуске."""
    if not service.get_objects():
        obj = service.add_object(
            "Ремонт кухни и коридора", "г. Тверь, ул. Советская, д. 15, кв. 42", "В работе"
        )
        service.add_material(obj.id, "Плитка керамогранит", 14.5, "кв.м", 1450.0)
        service.add_material(obj.id, "Клей плиточный Ceresit", 6.0, "меш.", 680.0)
        service.add_work(obj.id, "Демонтаж старого покрытия", "Иванов А.С.", 4500.0, "Выполнено")
        service.add_work(obj.id, "Укладка керамогранита", "Петров В.И.", 18000.0, "В процессе")


def main() -> None:
    db = DatabaseManager("data/database.db")
    service = RepairService(db)
    seed_demo_data(service)

    root = tk.Tk()
    RepairAppGUI(root, service)
    root.mainloop()


if __name__ == "__main__":
    main()