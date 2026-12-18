import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional
from app.services import RepairService
from app.validators import DataValidator, ValidationError


class RepairAppGUI:
    """Графический интерфейс системы учета ремонтных работ."""

    def __init__(self, root: tk.Tk, service: RepairService) -> None:
        self.root = root
        self.service = service
        self.selected_object_id: Optional[int] = None

        self.root.title("Система учета ремонтных работ (УП.01 — Вариант 29)")
        self.root.geometry("1100x680")

        self._build_ui()
        self.refresh_objects()

    def _build_ui(self) -> None:
        main_pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- ЛЕВАЯ ПАНЕЛЬ: ОБЪЕКТЫ РЕМОНТА ---
        left_frame = ttk.LabelFrame(main_pane, text="Объекты ремонта", padding=8)
        main_pane.add(left_frame, weight=1)

        filter_frame = ttk.Frame(left_frame)
        filter_frame.pack(fill=tk.X, pady=(0, 6))

        ttk.Label(filter_frame, text="Поиск:").grid(row=0, column=0, sticky=tk.W)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh_objects())
        ttk.Entry(filter_frame, textvariable=self.search_var, width=18).grid(row=0, column=1, padx=4)

        ttk.Label(filter_frame, text="Статус:").grid(row=0, column=2, sticky=tk.W)
        self.status_filter_var = tk.StringVar(value="Все")
        status_cb = ttk.Combobox(
            filter_frame,
            textvariable=self.status_filter_var,
            values=("Все",) + DataValidator.VALID_OBJECT_STATUSES,
            state="readonly",
            width=13
        )
        status_cb.grid(row=0, column=3, padx=4)
        status_cb.bind("<<ComboboxSelected>>", lambda _: self.refresh_objects())

        ttk.Label(filter_frame, text="Сортировка:").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.sort_var = tk.StringVar(value="id")
        sort_cb = ttk.Combobox(
            filter_frame,
            textvariable=self.sort_var,
            values=("id", "name", "status"),
            state="readonly",
            width=15
        )
        sort_cb.grid(row=1, column=1, padx=4, pady=4)
        sort_cb.bind("<<ComboboxSelected>>", lambda _: self.refresh_objects())

        cols = ("id", "name", "address", "status")
        self.obj_tree = ttk.Treeview(left_frame, columns=cols, show="headings", height=15)
        self.obj_tree.heading("id", text="ID")
        self.obj_tree.heading("name", text="Объект")
        self.obj_tree.heading("address", text="Адрес / Описание")
        self.obj_tree.heading("status", text="Статус")
        self.obj_tree.column("id", width=35, anchor=tk.CENTER)
        self.obj_tree.column("name", width=130)
        self.obj_tree.column("address", width=150)
        self.obj_tree.column("status", width=95)
        self.obj_tree.pack(fill=tk.BOTH, expand=True)
        self.obj_tree.bind("<<TreeviewSelect>>", self.on_object_select)

        obj_form = ttk.LabelFrame(left_frame, text="Управление объектом", padding=6)
        obj_form.pack(fill=tk.X, pady=(8, 0))

        ttk.Label(obj_form, text="Название:").grid(row=0, column=0, sticky=tk.W)
        self.obj_name_var = tk.StringVar()
        ttk.Entry(obj_form, textvariable=self.obj_name_var, width=28).grid(row=0, column=1, pady=2)

        ttk.Label(obj_form, text="Адрес:").grid(row=1, column=0, sticky=tk.W)
        self.obj_addr_var = tk.StringVar()
        ttk.Entry(obj_form, textvariable=self.obj_addr_var, width=28).grid(row=1, column=1, pady=2)
        ttk.Label(obj_form, text="Статус:").grid(row=2, column=0, sticky=tk.W)
        self.obj_status_var = tk.StringVar(value="В работе")
        ttk.Combobox(
            obj_form,
            textvariable=self.obj_status_var,
            values=DataValidator.VALID_OBJECT_STATUSES,
            state="readonly",
            width=25
        ).grid(row=2, column=1, pady=2)

        btn_frame = ttk.Frame(obj_form)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=6)
        ttk.Button(btn_frame, text="Добавить", command=self.add_object).pack(side=tk.LEFT, padx=3)
        ttk.Button(btn_frame, text="Обновить", command=self.update_object).pack(side=tk.LEFT, padx=3)
        ttk.Button(btn_frame, text="Удалить", command=self.delete_object).pack(side=tk.LEFT, padx=3)

        # --- ПРАВАЯ ПАНЕЛЬ: МАТЕРИАЛЫ, РАБОТЫ И СМЕТА ---
        right_frame = ttk.Frame(main_pane)
        main_pane.add(right_frame, weight=2)

        self.selected_label = ttk.Label(
            right_frame, text="Выберите объект ремонта слева", font=("Arial", 11, "bold")
        )
        self.selected_label.pack(anchor=tk.W, pady=(0, 6))

        notebook = ttk.Notebook(right_frame)
        notebook.pack(fill=tk.BOTH, expand=True)

        # Вкладка 1: Материалы
        mat_tab = ttk.Frame(notebook, padding=8)
        notebook.add(mat_tab, text="Материалы")

        m_cols = ("id", "name", "qty", "unit", "price", "total")
        self.mat_tree = ttk.Treeview(mat_tab, columns=m_cols, show="headings", height=10)
        for col, title, w in [
            ("id", "ID", 35), ("name", "Материал", 180), ("qty", "Кол-во", 65),
            ("unit", "Ед.", 50), ("price", "Цена (₽)", 85), ("total", "Сумма (₽)", 95)
        ]:
            self.mat_tree.heading(col, text=title)
            self.mat_tree.column(col, width=w)
        self.mat_tree.pack(fill=tk.BOTH, expand=True)

        m_form = ttk.Frame(mat_tab)
        m_form.pack(fill=tk.X, pady=8)
        self.m_name = tk.StringVar()
        self.m_qty = tk.StringVar()
        self.m_unit = tk.StringVar(value="шт.")
        self.m_price = tk.StringVar()

        ttk.Label(m_form, text="Название:").grid(row=0, column=0)
        ttk.Entry(m_form, textvariable=self.m_name, width=18).grid(row=0, column=1, padx=3)
        ttk.Label(m_form, text="Кол-во:").grid(row=0, column=2)
        ttk.Entry(m_form, textvariable=self.m_qty, width=8).grid(row=0, column=3, padx=3)
        ttk.Label(m_form, text="Ед.:").grid(row=0, column=4)
        ttk.Entry(m_form, textvariable=self.m_unit, width=7).grid(row=0, column=5, padx=3)
        ttk.Label(m_form, text="Цена:").grid(row=0, column=6)
        ttk.Entry(m_form, textvariable=self.m_price, width=10).grid(row=0, column=7, padx=3)

        ttk.Button(m_form, text="Добавить материал", command=self.add_material).grid(row=1, column=0, columnspan=4,
                                                                                     pady=6)
        ttk.Button(m_form, text="Удалить выбранный", command=self.delete_material).grid(row=1, column=4, columnspan=4,
                                                                                        pady=6)

        # Вкладка 2: Работы
        work_tab = ttk.Frame(notebook, padding=8)
        notebook.add(work_tab, text="Ремонтные работы")

        w_cols = ("id", "name", "worker", "cost", "status")
        self.work_tree = ttk.Treeview(work_tab, columns=w_cols, show="headings", height=10)
        for col, title, w in [
            ("id", "ID", 35), ("name", "Вид работы", 190), ("worker", "Исполнитель", 130),
            ("cost", "Стоимость (₽)", 95), ("status", "Статус", 100)
        ]:
            self.work_tree.heading(col, text=title)
            self.work_tree.column(col, width=w)
        self.work_tree.pack(fill=tk.BOTH, expand=True)

        w_form = ttk.Frame(work_tab)
        w_form.pack(fill=tk.X, pady=8)
        self.w_name = tk.StringVar()
        self.w_worker = tk.StringVar()
        self.w_cost = tk.StringVar()
        self.w_status = tk.StringVar(value="Запланировано")

        ttk.Label(w_form, text="Работа:").grid(row=0, column=0)
        ttk.Entry(w_form, textvariable=self.w_name, width=18).grid(row=0, column=1, padx=3)
        ttk.Label(w_form, text="Исполнитель:").grid(row=0, column=2)
        ttk.Entry(w_form, textvariable=self.w_worker, width=14).grid(row=0, column=3, padx=3)
        ttk.Label(w_form, text="Цена:").grid(row=0, column=4)
        ttk.Entry(w_form, textvariable=self.w_cost, width=10).grid(row=0, column=5, padx=3)
        ttk.Combobox(
            w_form, textvariable=self.w_status,
            values=DataValidator.VALID_WORK_STATUSES, state="readonly", width=13
        ).grid(row=0, column=6, padx=3)

        ttk.Button(w_form, text="Добавить работу", command=self.add_work).grid(row=1, column=0, columnspan=3, pady=6)
        ttk.Button(w_form, text="Удалить выбранную", command=self.delete_work).grid(row=1, column=3, columnspan=4,
                                                                                    pady=6)

        summary_frame = ttk.LabelFrame(right_frame, text="Итоговый расчет затрат по объекту", padding=10)
        summary_frame.pack(fill=tk.X, pady=(8, 0))

        self.cost_summary_var = tk.StringVar(value="Материалы: 0.00 ₽  |  Работы: 0.00 ₽  |  ИТОГО: 0.00 ₽")
        ttk.Label(summary_frame, textvariable=self.cost_summary_var, font=("Arial", 11, "bold")).pack(anchor=tk.W)

    def refresh_objects(self) -> None:
        for item in self.obj_tree.get_children():
            self.obj_tree.delete(item)
        objects = self.service.get_objects(
            search_query=self.search_var.get(),
            status_filter=self.status_filter_var.get(),
            sort_by=self.sort_var.get()
        )
        for obj in objects:
            self.obj_tree.insert("", tk.END, values=(obj.id, obj.name, obj.address, obj.status))

    def on_object_select(self, _event) -> None:
        selection = self.obj_tree.selection()
        if not selection:
            return
        values = self.obj_tree.item(selection[0], "values")
        self.selected_object_id = int(values[0])
        self.obj_name_var.set(values[1])
        self.obj_addr_var.set(values[2])
        self.obj_status_var.set(values[3])
        self.selected_label.config(text=f"Объект #{values[0]}: {values[1]} ({values[2]})")
        self.refresh_details()

    def refresh_details(self) -> None:
        for item in self.mat_tree.get_children():
            self.mat_tree.delete(item)
        for item in self.work_tree.get_children():
            self.work_tree.delete(item)

        if self.selected_object_id is None:
            return

        for m in self.service.get_materials_by_object(self.selected_object_id):
            self.mat_tree.insert("", tk.END, values=(m.id, m.name, m.quantity, m.unit, m.unit_price, m.total_cost))

        for w in self.service.get_works_by_object(self.selected_object_id):
            self.work_tree.insert("", tk.END, values=(w.id, w.name, w.worker, w.cost, w.status))

        costs = self.service.calculate_object_costs(self.selected_object_id)
        self.cost_summary_var.set(
            f"Материалы: {costs['materials_cost']:.2f} ₽  |  "
            f"Работы: {costs['works_cost']:.2f} ₽  |  "
            f"ИТОГО: {costs['total_cost']:.2f} ₽"
        )

    def add_object(self) -> None:
        try:
            self.service.add_object(
                self.obj_name_var.get(), self.obj_addr_var.get(), self.obj_status_var.get()
            )
            self.refresh_objects()
            self.obj_name_var.set("")
            self.obj_addr_var.set("")
        except ValidationError as exc:
            messagebox.showerror("Ошибка ввода", str(exc))

    def update_object(self) -> None:
        if self.selected_object_id is None:
            messagebox.showwarning("Внимание", "Сначала выберите объект из списка.")
            return
        try:
            self.service.update_object(
                self.selected_object_id,
                self.obj_name_var.get(),
                self.obj_addr_var.get(),
                self.obj_status_var.get()
            )
            self.refresh_objects()
        except ValidationError as exc:
            messagebox.showerror("Ошибка ввода", str(exc))

    def delete_object(self) -> None:
        if self.selected_object_id is None:
            messagebox.showwarning("Внимание", "Выберите объект для удаления.")
            return
        if messagebox.askyesno("Подтверждение", "Удалить объект и все связанные материалы и работы?"):
            self.service.delete_object(self.selected_object_id)
            self.selected_object_id = None
            self.selected_label.config(text="Выберите объект ремонта слева")
            self.refresh_objects()
            self.refresh_details()

    def add_material(self) -> None:
        if self.selected_object_id is None:
            messagebox.showwarning("Внимание", "Выберите объект ремонта.")
            return
        try:
            qty = float(self.m_qty.get().replace(",", "."))
            price = float(self.m_price.get().replace(",", "."))
            self.service.add_material(
                self.selected_object_id, self.m_name.get(), qty, self.m_unit.get(), price
            )
            self.m_name.set("")
            self.m_qty.set("")
            self.m_price.set("")
            self.refresh_details()
        except ValueError:
            messagebox.showerror("Ошибка", "Количество и цена должны быть числами.")
        except ValidationError as exc:
            messagebox.showerror("Ошибка ввода", str(exc))

    def delete_material(self) -> None:
        sel = self.mat_tree.selection()
        if not sel:
            return
        mat_id = int(self.mat_tree.item(sel[0], "values")[0])
        self.service.delete_material(mat_id)
        self.refresh_details()

    def add_work(self) -> None:
        if self.selected_object_id is None:
            messagebox.showwarning("Внимание", "Выберите объект ремонта.")
            return
        try:
            cost = float(self.w_cost.get().replace(",", "."))
            self.service.add_work(
                self.selected_object_id, self.w_name.get(), self.w_worker.get(), cost, self.w_status.get()
            )
            self.w_name.set("")
            self.w_worker.set("")
            self.w_cost.set("")
            self.refresh_details()
        except ValueError:
            messagebox.showerror("Ошибка", "Стоимость работы должна быть числом.")
        except ValidationError as exc:
            messagebox.showerror("Ошибка ввода", str(exc))

    def delete_work(self) -> None:
        sel = self.work_tree.selection()
        if not sel:
            return
        work_id = int(self.work_tree.item(sel[0], "values")[0])
        self.service.delete_work(work_id)
        self.refresh_details()

        def add_material(self) -> None:
            if self.selected_object_id is None:
                messagebox.showwarning("Внимание", "Выберите объект ремонта.")
                return
            try:
                qty = float(self.m_qty.get().replace(",", "."))
                price = float(self.m_price.get().replace(",", "."))
                self.service.add_material(
                    self.selected_object_id, self.m_name.get(), qty, self.m_unit.get(), price
                )
                self.m_name.set("")
                self.m_qty.set("")
                self.m_price.set("")
                self.refresh_details()
            except ValueError:
                messagebox.showerror("Ошибка", "Количество и цена должны быть числами.")
            except ValidationError as exc:
                messagebox.showerror("Ошибка ввода", str(exc))

        def delete_material(self) -> None:
            sel = self.mat_tree.selection()
            if not sel:
                return
            mat_id = int(self.mat_tree.item(sel[0], "values")[0])
            self.service.delete_material(mat_id)
            self.refresh_details()

        def add_work(self) -> None:
            if self.selected_object_id is None:
                messagebox.showwarning("Внимание", "Выберите объект ремонта.")
                return
            try:
                cost = float(self.w_cost.get().replace(",", "."))
                self.service.add_work(
                    self.selected_object_id, self.w_name.get(), self.w_worker.get(), cost, self.w_status.get()
                )
                self.w_name.set("")
                self.w_worker.set("")
                self.w_cost.set("")
                self.refresh_details()
            except ValueError:
                messagebox.showerror("Ошибка", "Стоимость работы должна быть числом.")
            except ValidationError as exc:
                messagebox.showerror("Ошибка ввода", str(exc))

        def delete_work(self) -> None:
            sel = self.work_tree.selection()
            if not sel:
                return
            work_id = int(self.work_tree.item(sel[0], "values")[0])
            self.service.delete_work(work_id)
            self.refresh_details()