"""
Вариант 16. Данные по штатам Австралии
Оконное приложение для работы с CSV-файлом
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import os
import matplotlib

matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

CSV_FILE = "australia.csv"
FIELDNAMES = ["Регион", "Штат", "Площадь (тыс. км²)", "Население (тыс. чел.)"]

DEFAULT_DATA = [
    ["Южный", "Новый Южный Уэльс", 801.4, 4382.4],
    ["Южный", "Виктория", 277.6, 3324.2],
    ["Северный", "Квинсленд", 1726.7, 1732.4],
    ["Южный", "Южная Австралия", 984.4, 1125.4],
    ["Западный", "Западная Австралия", 2527.6, 904.4],
    ["Южный", "Тасмания", 68.4, 382.0],
]


# ─────────────────────── Класс модели ───────────────────────

class AustraliaDB:
    """Все операции с данными и CSV-файлом."""

    # 1. Создание файла
    def create_file(self, path=CSV_FILE):
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(FIELDNAMES)
            for row in DEFAULT_DATA:
                writer.writerow(row)
        return path

    # 2. Чтение файла → список словарей
    def read_file(self, path=CSV_FILE):
        if not os.path.exists(path):
            return []
        with open(path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            return [dict(row) for row in reader]

    # 3. Добавление одной записи
    def add_record(self, record: dict, path=CSV_FILE):
        write_header = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            if write_header:
                writer.writeheader()
            writer.writerow(record)

    # 4. Корректировка записи по индексу
    def update_record(self, index: int, record: dict, path=CSV_FILE):
        data = self.read_file(path)
        data[index] = record
        self._write_all(data, path)

    # 5. Удаление записей по списку индексов
    def delete_records(self, indices: list, path=CSV_FILE):
        data = self.read_file(path)
        data = [r for i, r in enumerate(data) if i not in indices]
        self._write_all(data, path)

    # 6. Сортировка по площади
    def sort_by_area(self, path=CSV_FILE):
        data = self.read_file(path)
        data.sort(key=lambda r: float(r["Площадь (тыс. км²)"]))
        self._write_all(data, path)
        return data

    # 7. Итоговые показатели
    def calc_summary(self, path=CSV_FILE):
        data = self.read_file(path)
        if not data:
            return {}
        areas = [float(r["Площадь (тыс. км²)"]) for r in data]
        pops = [float(r["Население (тыс. чел.)"]) for r in data]
        # Задание 1: штат с минимальной площадью
        min_idx = areas.index(min(areas))
        # Задание 2: штаты с населением > 3000
        over3000 = [r["Штат"] for r in data if float(r["Население (тыс. чел.)"]) > 3000]
        # Задание 3: штаты с площадью > 500
        over500 = [r for r in data if float(r["Площадь (тыс. км²)"]) > 500]
        return {
            "total_area": sum(areas),
            "total_pop": sum(pops),
            "avg_area": sum(areas) / len(areas),
            "avg_pop": sum(pops) / len(pops),
            "min_area_state": data[min_idx]["Штат"],
            "min_area_val": areas[min_idx],
            "over3000": over3000,
            "over500": over500,
            "all_data": data,
        }

    def _write_all(self, data: list, path=CSV_FILE):
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(data)


# ─────────────────────── Диалог редактирования ───────────────────────

class RecordDialog(tk.Toplevel):
    def __init__(self, parent, title="Запись", record=None):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.result = None

        defaults = record or {k: "" for k in FIELDNAMES}
        self.entries = {}

        for i, field in enumerate(FIELDNAMES):
            tk.Label(self, text=field + ":", anchor="w").grid(
                row=i, column=0, sticky="w", padx=12, pady=4)
            e = tk.Entry(self, width=30)
            e.insert(0, defaults.get(field, ""))
            e.grid(row=i, column=1, padx=12, pady=4)
            self.entries[field] = e

        btn_frame = tk.Frame(self)
        btn_frame.grid(row=len(FIELDNAMES), column=0, columnspan=2, pady=8)
        tk.Button(btn_frame, text="OK", width=10, command=self._ok).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Отмена", width=10, command=self.destroy).pack(side="left", padx=6)

        self.grab_set()
        self.wait_window()

    def _ok(self):
        # Валидация числовых полей
        for field in ["Площадь (тыс. км²)", "Население (тыс. чел.)"]:
            try:
                float(self.entries[field].get())
            except ValueError:
                messagebox.showerror("Ошибка", f"Поле «{field}» должно быть числом.", parent=self)
                return
        self.result = {f: self.entries[f].get() for f in FIELDNAMES}
        self.destroy()


# ─────────────────────── Главное окно ───────────────────────

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Данные по штатам Австралии — Вариант 16")
        self.geometry("860x540")
        self.minsize(760, 440)
        self.db = AustraliaDB()
        self._build_ui()
        self._refresh_table()

    # ── Построение интерфейса ──

    def _build_ui(self):
        # Меню
        menubar = tk.Menu(self)
        self.config(menu=menubar)

        m_file = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=m_file)
        m_file.add_command(label="1. Создать файл (данные по умолчанию)", command=self.cmd_create)
        m_file.add_command(label="2. Печать исходного файла", command=self.cmd_print_source)
        m_file.add_separator()
        m_file.add_command(label="Выход", command=self.quit)

        m_edit = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Редактирование", menu=m_edit)
        m_edit.add_command(label="3. Добавить запись", command=self.cmd_add)
        m_edit.add_command(label="4. Корректировать запись", command=self.cmd_update)
        m_edit.add_command(label="5. Удалить записи", command=self.cmd_delete)
        m_edit.add_command(label="6. Сортировать по площади", command=self.cmd_sort)

        m_calc = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Расчёты", menu=m_calc)
        m_calc.add_command(label="7. Итоговые показатели", command=self.cmd_summary)
        m_calc.add_command(label="8. Печать результирующего файла", command=self.cmd_print_result)
        m_calc.add_command(label="9. График (сводная информация)", command=self.cmd_chart)

        # Таблица
        frame = tk.Frame(self)
        frame.pack(fill="both", expand=True, padx=10, pady=(6, 0))

        cols = FIELDNAMES
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="extended")
        widths = [100, 200, 140, 160]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Статусная строка
        self.status_var = tk.StringVar(value="Готово")
        tk.Label(self, textvariable=self.status_var, anchor="w",
                 relief="sunken", bd=1).pack(fill="x", padx=10, pady=4)

        # Кнопки быстрого доступа
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill="x", padx=10, pady=(0, 6))
        buttons = [
            ("Создать", self.cmd_create),
            ("Добавить", self.cmd_add),
            ("Изменить", self.cmd_update),
            ("Удалить", self.cmd_delete),
            ("Сортировать", self.cmd_sort),
            ("Итоги", self.cmd_summary),
            ("График", self.cmd_chart),
        ]
        for label, cmd in buttons:
            tk.Button(btn_frame, text=label, width=10, command=cmd).pack(side="left", padx=3)

    # ── Обновление таблицы ──

    def _refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        data = self.db.read_file()
        for r in data:
            self.tree.insert("", "end", values=[r[f] for f in FIELDNAMES])
        self.status_var.set(f"Записей в файле: {len(data)}")

    def _selected_indices(self):
        selected = self.tree.selection()
        all_items = self.tree.get_children()
        return [all_items.index(item) for item in selected]

    # ── Команды меню ──

    # 1. Создание файла
    def cmd_create(self):
        if os.path.exists(CSV_FILE):
            if not messagebox.askyesno("Подтверждение",
                                       f"Файл '{CSV_FILE}' уже существует. Перезаписать?"):
                return
        self.db.create_file()
        self._refresh_table()
        self.status_var.set(f"Файл '{CSV_FILE}' создан с данными по умолчанию.")

    # 2. Печать исходного файла
    def cmd_print_source(self):
        data = self.db.read_file()
        if not data:
            messagebox.showinfo("Пусто", "Файл пуст или не существует.")
            return
        self._show_text_window("Исходный файл", self._format_table(data))

    # 3. Добавление записи
    def cmd_add(self):
        dlg = RecordDialog(self, "Добавить запись")
        if dlg.result:
            self.db.add_record(dlg.result)
            self._refresh_table()
            self.status_var.set("Запись добавлена.")

    # 4. Корректировка записи
    def cmd_update(self):
        indices = self._selected_indices()
        if len(indices) != 1:
            messagebox.showinfo("Выбор", "Выберите ровно одну запись для редактирования.")
            return
        data = self.db.read_file()
        dlg = RecordDialog(self, "Редактировать запись", data[indices[0]])
        if dlg.result:
            self.db.update_record(indices[0], dlg.result)
            self._refresh_table()
            self.status_var.set("Запись обновлена.")

    # 5. Удаление записей
    def cmd_delete(self):
        indices = self._selected_indices()
        if not indices:
            messagebox.showinfo("Выбор", "Выберите одну или несколько записей для удаления.")
            return
        if messagebox.askyesno("Удаление", f"Удалить {len(indices)} запись(ей)?"):
            self.db.delete_records(indices)
            self._refresh_table()
            self.status_var.set(f"Удалено записей: {len(indices)}.")

    # 6. Сортировка по площади
    def cmd_sort(self):
        self.db.sort_by_area()
        self._refresh_table()
        self.status_var.set("Записи отсортированы по площади (по возрастанию).")

    # 7. Итоговые показатели
    def cmd_summary(self):
        s = self.db.calc_summary()
        if not s:
            messagebox.showinfo("Пусто", "Нет данных для расчёта.")
            return
        lines = [
            "═══ ИТОГОВЫЕ ПОКАЗАТЕЛИ ═══\n",
            f"Суммарная площадь:       {s['total_area']:.1f} тыс. км²",
            f"Суммарное население:     {s['total_pop']:.1f} тыс. чел.",
            f"Средняя площадь штата:   {s['avg_area']:.1f} тыс. км²",
            f"Среднее население штата: {s['avg_pop']:.1f} тыс. чел.",
            "",
            "═══ ЗАДАНИЕ 1 ═══",
            f"Штат с минимальной площадью: {s['min_area_state']} ({s['min_area_val']:.1f} тыс. км²)",
            "",
            "═══ ЗАДАНИЕ 2 ═══",
            "Штаты с населением > 3000 тыс. чел.:",
        ]
        if s["over3000"]:
            for name in s["over3000"]:
                lines.append(f"  • {name}")
        else:
            lines.append("  (нет таких штатов)")
        lines += [
            "",
            "═══ ЗАДАНИЕ 3 ═══",
            "Штаты с площадью > 500 тыс. км²:",
        ]
        if s["over500"]:
            for r in s["over500"]:
                lines.append(f"  • {r['Штат']} — {r['Площадь (тыс. км²)']} тыс. км²")
        else:
            lines.append("  (нет таких штатов)")

        self._show_text_window("Итоговые показатели", "\n".join(lines))

    # 8. Печать результирующего файла
    def cmd_print_result(self):
        s = self.db.calc_summary()
        if not s:
            messagebox.showinfo("Пусто", "Нет данных.")
            return
        lines = [self._format_table(s["all_data"]), ""]
        lines.append(f"Итого площадь:      {s['total_area']:.1f} тыс. км²")
        lines.append(f"Итого население:    {s['total_pop']:.1f} тыс. чел.")
        lines.append(f"Средняя площадь:    {s['avg_area']:.1f} тыс. км²")
        lines.append(f"Среднее население:  {s['avg_pop']:.1f} тыс. чел.")
        lines.append(f"\nЗадание 1 — Минимальная площадь: {s['min_area_state']} ({s['min_area_val']:.1f} тыс. км²)")
        lines.append(f"Задание 2 — Население > 3000: {', '.join(s['over3000']) or 'нет'}")
        over500_names = ", ".join(r['Штат'] for r in s['over500'])
        lines.append(f"Задание 3 — Площадь > 500: {over500_names or 'нет'}")
        self._show_text_window("Результирующий файл", "\n".join(lines))

    # 9. График
    def cmd_chart(self):
        s = self.db.calc_summary()
        if not s:
            messagebox.showinfo("Пусто", "Нет данных для графика.")
            return
        data = s["all_data"]
        names = [r["Штат"] for r in data]
        areas = [float(r["Площадь (тыс. км²)"]) for r in data]
        pops = [float(r["Население (тыс. чел.)"]) for r in data]

        win = tk.Toplevel(self)
        win.title("Сводный график — Штаты Австралии")
        win.geometry("1100x620")
        win.protocol("WM_DELETE_WINDOW", lambda: (plt.close(fig), win.destroy()))

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.5))
        fig.suptitle("Сводная информация: штаты Австралии", fontsize=13, fontweight="bold")

        # Диаграмма 1: Площадь (горизонтальные столбцы)
        colors_area = ["#e07b54" if a == min(areas) else "#4a90d9" for a in areas]
        bars = ax1.barh(names, areas, color=colors_area)
        ax1.set_xlabel("Площадь, тыс. км²")
        ax1.set_title("Площадь штатов")
        ax1.axvline(500, color="red", linestyle="--", linewidth=0.9, label="> 500 тыс. км²")
        ax1.legend(fontsize=8)
        for bar, val in zip(bars, areas):
            ax1.text(bar.get_width() + 20, bar.get_y() + bar.get_height() / 2,
                     f"{val:.1f}", va="center", fontsize=8)

        # Диаграмма 2: Население (вертикальные столбцы)
        colors_pop = ["#e85d75" if p > 3000 else "#6dbb8a" for p in pops]
        bars2 = ax2.bar(names, pops, color=colors_pop)
        ax2.set_ylabel("Население, тыс. чел.")
        ax2.set_title("Население штатов")
        ax2.axhline(3000, color="red", linestyle="--", linewidth=0.9, label="> 3000 тыс. чел.")
        ax2.legend(fontsize=8)
        ax2.tick_params(axis="x", rotation=40, labelsize=8)
        for bar, val in zip(bars2, pops):
            ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 40,
                     f"{val:.1f}", ha="center", fontsize=7.5)

        fig.tight_layout()
        fig.subplots_adjust(bottom=0.22)

        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)

        tk.Button(win, text="Сохранить как PNG", width=18,
                  command=lambda: self._save_chart(fig)).pack(pady=(0, 8))

    def _save_chart(self, fig):
        path = filedialog.asksaveasfilename(defaultextension=".png",
                                            filetypes=[("PNG", "*.png"), ("All files", "*.*")])
        if path:
            fig.savefig(path, dpi=150, bbox_inches="tight")
            messagebox.showinfo("Сохранено", f"График сохранён:\n{path}")

    # ── Вспомогательные методы ──

    def _format_table(self, data):
        col_w = [12, 22, 20, 20]
        header = "  ".join(f.ljust(w) for f, w in zip(FIELDNAMES, col_w))
        sep = "─" * len(header)
        rows = [header, sep]
        for r in data:
            row_str = "  ".join(str(r[f]).ljust(w) for f, w in zip(FIELDNAMES, col_w))
            rows.append(row_str)
        return "\n".join(rows)

    def _show_text_window(self, title, text):
        win = tk.Toplevel(self)
        win.title(title)
        win.geometry("700x400")
        txt = tk.Text(win, font=("Courier New", 10), wrap="none")
        txt.insert("end", text)
        txt.configure(state="disabled")
        vsb = ttk.Scrollbar(win, command=txt.yview)
        hsb = ttk.Scrollbar(win, orient="horizontal", command=txt.xview)
        txt.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        txt.pack(fill="both", expand=True, padx=4, pady=4)
        tk.Button(win, text="Закрыть", command=win.destroy).pack(pady=4)


# ─────────────────────── Запуск ───────────────────────

if __name__ == "__main__":
    app = App()
    app.mainloop()
