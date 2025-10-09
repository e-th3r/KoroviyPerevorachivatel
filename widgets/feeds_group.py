"""
Feeds Group widget for the application.
"""

from PySide6 import QtWidgets, QtCore
import os
import sys
import pandas as pd
import xlsxwriter
import tempfile


class FeedsGroup(QtWidgets.QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Корма", parent)
        vbox = QtWidgets.QVBoxLayout(self)
        # default styling for group box
        self.setStyleSheet("")
        self._all_ingredients: list[str] = []
        self._load_all_ingredients()

        controls = QtWidgets.QHBoxLayout()
        self.file_label = QtWidgets.QLabel("")
        self.file_label.setStyleSheet("color:#222; font-weight: bold; font-size: 18px; margin: 4px 0px;")
        controls.addWidget(self.file_label, 1)
        self.remove_all_btn = QtWidgets.QPushButton("Отчет в Excel")
        self.remove_all_btn.setIcon(self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_FileDialogDetailedView))
        self.remove_all_btn.setToolTip("Создать отчет в Excel")
        self.remove_all_btn.setStyleSheet(
            """
            QPushButton { background-color: #2e7d32; color: white; border: 0px; padding: 6px 10px; border-radius: 4px; }
            QPushButton:hover { background-color: #1b5e20; }
            QPushButton:pressed { background-color: #145a17; }
            """
        )
        controls.addWidget(self.remove_all_btn)
        vbox.addLayout(controls)

        # Add an extra column for row actions (+/-)
        self.table = QtWidgets.QTableWidget(0, 8)
        self.table.setStyleSheet("")
        self._set_default_headers()
        vbox.addWidget(self.table)

        # Wire actions
        self.remove_all_btn.clicked.connect(self._create_excel_report)

        # Populate with demo rows
        self._add_demo_rows()
        self._ensure_adder_row()

    def _set_default_headers(self):
        # Столбцы по умолчанию согласованы с парсером PDF
        headers = [
            "Ингредиенты",
            "СВ %",
            "ГП кг",
            "СВ кг",
            "% ГП",
            "% СВ",
            "₽/Тонна",
            "",
        ]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(len(headers) - 1, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        hh.setStretchLastSection(True)
        hh.setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        # Сделать «Название» шире
        try:
            hh.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
            self.table.setColumnWidth(0, 260)
        except Exception:
            pass

    def _insert_data_row(self, values: list[str]):
        r = self.table.rowCount()
        self.table.insertRow(r)
        # Fill data columns up to last action column
        last_action_col = max(0, self.table.columnCount() - 1)
        for c, val in enumerate(values[:last_action_col]):
            self.table.setItem(r, c, QtWidgets.QTableWidgetItem(val))
        # Add delete button in actions column (last)
        del_btn = QtWidgets.QToolButton()
        del_btn.setText("-")
        del_btn.setToolTip("Удалить строку")
        del_btn.setFixedSize(28, 24)
        del_btn.clicked.connect(self._delete_row_by_button)
        self.table.setCellWidget(r, last_action_col, del_btn)

    def _add_demo_rows(self):
        demo_rows = [
            ("Силос кукурузный", "8.0", "20.0", "120.0", "0.0", "12.0", "12000"),
            ("Сено люцерны", "3.0", "3.5", "75.0", "0.0", "5.0", "25000"),
            ("Комбикорм", "4.0", "4.5", "140.0", "0.0", "6.0", "22000"),
        ]
        self.table.setRowCount(0)
        for row in demo_rows:
            self._insert_data_row(list(row))
        
    def _ensure_adder_row(self):
        # Remove existing adder row if present (identified by empty cells and a '+')
        # Ensure the last row is the adder row with a plus button.
        r = self.table.rowCount()
        adder_row = r
        self.table.insertRow(adder_row)
        plus_btn = QtWidgets.QToolButton()
        plus_btn.setText("+")
        plus_btn.setToolTip("Добавить строку")
        plus_btn.setFixedSize(28, 24)
        plus_btn.clicked.connect(self._on_add_clicked)
        last_action_col = max(0, self.table.columnCount() - 1)
        self.table.setCellWidget(adder_row, last_action_col, plus_btn)
        # Make adder row read-only/empty in data columns
        for c in range(last_action_col):
            item = QtWidgets.QTableWidgetItem("")
            item.setFlags(QtCore.Qt.ItemIsEnabled)  # not editable/selectable
            self.table.setItem(adder_row, c, item)

    def _normalize_action_buttons(self):
        # Rebuild delete buttons for all data rows (exclude last adder row)
        total = self.table.rowCount()
        last_action_col = max(0, self.table.columnCount() - 1)
        for r in range(total - 1):
            btn = QtWidgets.QToolButton()
            btn.setText("-")
            btn.setToolTip("Удалить строку")
            btn.setFixedSize(28, 24)
            btn.clicked.connect(self._delete_row_by_button)
            self.table.setCellWidget(r, last_action_col, btn)

    def _delete_row_by_button(self):
        sender = self.sender()
        # Find the row containing this button
        last_action_col = max(0, self.table.columnCount() - 1)
        for r in range(self.table.rowCount()):
            if self.table.cellWidget(r, last_action_col) is sender:
                self.table.removeRow(r)
                break
        # Ensure adder row exists at the bottom
        if self.table.rowCount() == 0 or self.table.cellWidget(self.table.rowCount() - 1, last_action_col) is None or getattr(self.table.cellWidget(self.table.rowCount() - 1, last_action_col), 'text', lambda: '')() != '+':
            self._ensure_adder_row()
        else:
            # When a row is deleted, rebuild buttons to ensure they still work
            self._normalize_action_buttons()

    # Полная замена данных в таблице
    def load_from_rows(self, rows: list[list[str]]):
        self.table.clearContents()
        self.table.setRowCount(0)
        for row in rows:
            self._insert_data_row([str(x) if x is not None else "" for x in row])
        self._ensure_adder_row()

    # Загрузка с динамическими заголовками
    def load_dynamic(self, *, headers: list[str], rows: list[list[str]], source_name: str | None = None):
        # Готовим таблицу: добавим служебный столбец действий в конец
        hdrs = [str(h) for h in headers]
        if len(hdrs) == 0:
            self._set_default_headers()
        else:
            hdrs_with_actions = hdrs + [""]
            self.table.clear()
            self.table.setColumnCount(len(hdrs_with_actions))
            self.table.setHorizontalHeaderLabels(hdrs_with_actions)
            hh = self.table.horizontalHeader()
            hh.setSectionResizeMode(len(hdrs_with_actions) - 1, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
            hh.setStretchLastSection(True)
            # «Название» шире, если он есть
            if hdrs and (hdrs[0].lower().startswith("наз") or hdrs[0].lower().startswith("ингр")):
                try:
                    hh.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
                    self.table.setColumnWidth(0, 300)
                except Exception:
                    pass
        # Заполнение
        self.table.setRowCount(0)
        for rdata in rows:
            # подрежем/дополняем до числа колонок-1 (без actions)
            need = self.table.columnCount() - 1
            cells = [str(x) if x is not None else "" for x in rdata[:need]]
            while len(cells) < need:
                cells.append("")
            self._insert_data_row(cells)
        self._ensure_adder_row()
        # Показать имя файла над таблицей
        if isinstance(source_name, str):
            self.file_label.setText(source_name)

    def _on_add_clicked(self):
        # Insert new data row before the last (adder) row
        insert_at = max(0, self.table.rowCount() - 1)
        self.table.insertRow(insert_at)
        last_action_col = max(0, self.table.columnCount() - 1)
        defaults = [f"Корм {insert_at + 1}"] + [""] * (last_action_col - 1)
        for c, val in enumerate(defaults):
            self.table.setItem(insert_at, c, QtWidgets.QTableWidgetItem(val))
        # Запросим ингредиент через диалог и установим в первую ячейку
        name = self._prompt_select_ingredient()
        if name is None:
            # Отменено — убираем строку, восстанавливаем состояние
            self.table.removeRow(insert_at)
            return
        self.table.setItem(insert_at, 0, QtWidgets.QTableWidgetItem(name))
        # Move the plus row to remain the last row (already last); just rebuild delete buttons
        self._normalize_action_buttons()

    def _load_all_ingredients(self) -> None:
        """Читает all_food.xlsx и сохраняет список возможных названий ингредиентов."""
        try:
            # Ищем файл рядом с проектом (текущая рабочая директория запуска)
            candidates = [
                os.path.join(os.getcwd(), 'all_food.xlsx'),
                os.path.join(os.path.dirname(os.path.dirname(__file__)), 'all_food.xlsx'),
            ]
            path = next((p for p in candidates if os.path.isfile(p)), None)
            if not path:
                self._all_ingredients = []
                return
            df = pd.read_excel(path, header=None)
            names: list[str] = []
            for col in df.columns:
                series = df[col].dropna().astype(str).map(lambda x: x.strip()).tolist()
                names.extend(series)
            # Уникальные и отсортированные
            self._all_ingredients = sorted({n for n in names if n})
        except Exception:
            self._all_ingredients = []

    def _prompt_select_ingredient(self) -> str | None:
        """Диалог выбора ингредиента из all_food.xlsx. Возвращает выбранное имя или None при отмене."""
        if not self._all_ingredients:
            text, ok = QtWidgets.QInputDialog.getText(self, "Ингредиент", "Введите название ингредиента:")
            return text if ok and text.strip() else None
        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle("Выбор ингредиента")
        layout = QtWidgets.QVBoxLayout(dlg)
        combo = QtWidgets.QComboBox()
        combo.setEditable(True)
        combo.addItems(self._all_ingredients)
        completer = QtWidgets.QCompleter(self._all_ingredients)
        completer.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
        completer.setFilterMode(QtCore.Qt.MatchContains)
        combo.setCompleter(completer)
        layout.addWidget(combo)
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        layout.addWidget(buttons)
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        if dlg.exec() == QtWidgets.QDialog.Accepted:
            name = combo.currentText().strip()
            return name or None
        return None

    def _create_excel_report(self):
        """Создает Excel отчет с данными из таблицы кормов"""
        try:
            # Собираем данные из таблицы
            data = []
            headers = []
            
            # Получаем заголовки
            for col in range(self.table.columnCount() - 1):  # исключаем последний столбец с кнопками
                header_item = self.table.horizontalHeaderItem(col)
                headers.append(header_item.text() if header_item else f"Колонка {col}")
            
            # Получаем данные (исключаем последнюю строку с кнопкой "+")
            for row in range(self.table.rowCount() - 1):
                row_data = []
                for col in range(self.table.columnCount() - 1):
                    item = self.table.item(row, col)
                    row_data.append(item.text() if item else "")
                data.append(row_data)
            
            if not data:
                QtWidgets.QMessageBox.information(self, "Информация", "Нет данных для создания отчета.")
                return
            
            # Создаем временный файл
            temp_dir = tempfile.mkdtemp()
            excel_path = os.path.join(temp_dir, "отчет_корма.xlsx")
            
            # Создаем Excel файл
            with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
                df = pd.DataFrame(data, columns=headers)
                df.to_excel(writer, sheet_name='Корма', index=False)
            
            # Показываем диалог с результатом
            msg = QtWidgets.QMessageBox(self)
            msg.setWindowTitle("Отчет создан")
            msg.setText("Excel отчет успешно создан.")
            msg.setInformativeText(f"Файл сохранен по пути:\n{excel_path}")
            
            # Добавляем кнопку "Открыть отчет"
            open_btn = msg.addButton("Открыть отчет", QtWidgets.QMessageBox.ActionRole)
            msg.addButton(QtWidgets.QMessageBox.Ok)
            
            # Показываем диалог
            msg.exec()
            
            # Обрабатываем нажатие кнопки
            if msg.clickedButton() == open_btn:
                try:
                    if os.name == 'nt':  # Windows
                        os.startfile(excel_path)
                    else:  # macOS и Linux
                        import subprocess
                        subprocess.run(['open', excel_path] if os.name == 'posix' and sys.platform == 'darwin' else ['xdg-open', excel_path])
                except Exception as e:
                    QtWidgets.QMessageBox.information(self, "Информация", 
                        f"Excel файл сохранен по пути:\n{excel_path}\n\nОткройте его вручную.\nОшибка: {e}")
                        
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Ошибка", f"Не удалось создать Excel отчет:\n{e}")
