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

        
        self.table = QtWidgets.QTableWidget(0, 8)
        self.table.setStyleSheet("")
        self._set_default_headers()
        vbox.addWidget(self.table)

        
        self.remove_all_btn.clicked.connect(lambda: self._create_excel_report(silent=False, open_after=True))

        
        self._report_debounce_timer = QtCore.QTimer(self)
        self._report_debounce_timer.setSingleShot(True)
        self._report_debounce_timer.setInterval(1000)
        self._report_debounce_timer.timeout.connect(lambda: self._create_excel_report(silent=True, open_after=False))
        self.table.itemChanged.connect(self._schedule_auto_report)

        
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
        
        try:
            hh.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
            self.table.setColumnWidth(0, 260)
        except Exception:
            pass

    def _insert_data_row(self, values: list[str]):
        r = self.table.rowCount()
        self.table.insertRow(r)
        
        last_action_col = max(0, self.table.columnCount() - 1)
        for c, val in enumerate(values[:last_action_col]):
            self.table.setItem(r, c, QtWidgets.QTableWidgetItem(val))
        
        del_btn = QtWidgets.QToolButton()
        del_btn.setText("-")
        del_btn.setToolTip("Удалить строку")
        del_btn.setFixedSize(28, 24)
        del_btn.clicked.connect(self._delete_row_by_button)
        self.table.setCellWidget(r, last_action_col, del_btn)

    def _add_demo_rows(self):
        self.table.setRowCount(0)
        
    def _ensure_adder_row(self):
        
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
        
        for c in range(last_action_col):
            item = QtWidgets.QTableWidgetItem("")
        item.setFlags(QtCore.Qt.ItemIsEnabled)
            self.table.setItem(adder_row, c, item)

    def _normalize_action_buttons(self):
        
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
        
        last_action_col = max(0, self.table.columnCount() - 1)
        for r in range(self.table.rowCount()):
            if self.table.cellWidget(r, last_action_col) is sender:
                self.table.removeRow(r)
                break
        
        if self.table.rowCount() == 0 or self.table.cellWidget(self.table.rowCount() - 1, last_action_col) is None or getattr(self.table.cellWidget(self.table.rowCount() - 1, last_action_col), 'text', lambda: '')() != '+':
            self._ensure_adder_row()
        else:
            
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
            
            if hdrs and (hdrs[0].lower().startswith("наз") or hdrs[0].lower().startswith("ингр")):
                try:
                    hh.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
                    self.table.setColumnWidth(0, 300)
                except Exception:
                    pass
        
        self.table.setRowCount(0)
        for rdata in rows:
            
            need = self.table.columnCount() - 1
            cells = [str(x) if x is not None else "" for x in rdata[:need]]
            while len(cells) < need:
                cells.append("")
            self._insert_data_row(cells)
        self._ensure_adder_row()
        
        if isinstance(source_name, str):
            self.file_label.setText(source_name)

    def _on_add_clicked(self):
        
        insert_at = max(0, self.table.rowCount() - 1)
        self.table.insertRow(insert_at)
        last_action_col = max(0, self.table.columnCount() - 1)
        defaults = [f"Корм {insert_at + 1}"] + [""] * (last_action_col - 1)
        for c, val in enumerate(defaults):
            self.table.setItem(insert_at, c, QtWidgets.QTableWidgetItem(val))
        
        name = self._prompt_select_ingredient()
        if name is None:
            
            self.table.removeRow(insert_at)
            return
        self.table.setItem(insert_at, 0, QtWidgets.QTableWidgetItem(name))
        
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

    def _schedule_auto_report(self):
        try:
            
            if self.table.rowCount() <= 1:
                return
            self._report_debounce_timer.start()
        except Exception:
            pass

    def _create_excel_report(self, silent: bool = True, open_after: bool = False):
        """Создает полный Excel отчет с данными кормов и нутриентов."""
        try:
            # Собираем данные из таблицы кормов
            feeds_data = []
            feeds_headers = []
            
            
            for col in range(self.table.columnCount() - 1):  # исключаем последний столбец с кнопками
                header_item = self.table.horizontalHeaderItem(col)
                feeds_headers.append(header_item.text() if header_item else f"Колонка {col}")
            
            
            for row in range(self.table.rowCount() - 1):
                row_data = []
                for col in range(self.table.columnCount() - 1):
                    item = self.table.item(row, col)
                    row_data.append(item.text() if item else "")
                feeds_data.append(row_data)
            
            if not feeds_data:
                QtWidgets.QMessageBox.information(self, "Информация", "Нет данных кормов для создания отчета.")
                return
            
            
            temp_dir = tempfile.gettempdir()
            excel_path = os.path.join(temp_dir, f"{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}_полный_отчет_рациона.xlsx")
            
            
            with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
                
                feeds_df = pd.DataFrame(feeds_data, columns=feeds_headers)
                feeds_df.to_excel(writer, sheet_name='Корма', index=False)
                
                
                try:
                    
                    main_window = self.parent()
                    while main_window and not hasattr(main_window, 'summary'):
                        main_window = main_window.parent()
                    
                    if main_window and hasattr(main_window, 'summary') and hasattr(main_window.summary, 'table_summary'):
                        summary_table = main_window.summary.table_summary
                        
                        
                        summary_data = []
                        summary_headers = []
                        
                        
                        for col in range(summary_table.columnCount()):
                            header_item = summary_table.horizontalHeaderItem(col)
                            summary_headers.append(header_item.text() if header_item else f"Колонка {col}")
                        
                        
                        for row in range(summary_table.rowCount()):
                            row_data = []
                            for col in range(summary_table.columnCount()):
                                item = summary_table.item(row, col)
                                row_data.append(item.text() if item else "")
                            summary_data.append(row_data)
                        
                        if summary_data:
                            summary_df = pd.DataFrame(summary_data, columns=summary_headers)
                            
                            summary_df.to_excel(writer, sheet_name='Расчётные показатели', index=False)
                            print("Добавлен лист 'Расчётные показатели' в Excel отчет")
                        
                        
                        if hasattr(main_window.summary, 'table_cncps'):
                            cncps_table = main_window.summary.table_cncps
                            
                            cncps_data = []
                            cncps_headers = []
                            
                            
                            for col in range(cncps_table.columnCount()):
                                header_item = cncps_table.horizontalHeaderItem(col)
                                cncps_headers.append(header_item.text() if header_item else f"Колонка {col}")
                            
                            
                            for row in range(cncps_table.rowCount()):
                                row_data = []
                                for col in range(cncps_table.columnCount()):
                                    item = cncps_table.item(row, col)
                                    row_data.append(item.text() if item else "")
                                cncps_data.append(row_data)
                            
                            if cncps_data:
                                cncps_df = pd.DataFrame(cncps_data, columns=cncps_headers)
                                cncps_df.to_excel(writer, sheet_name='CNCPS', index=False)
                                print("Добавлен лист 'CNCPS' в Excel отчет")
                    
                except Exception as e:
                    print(f"Не удалось добавить данные сводного анализа: {e}")
                
                
                self._create_ration_summary_sheet(writer, feeds_df)
            
            if not silent:
                
                msg = QtWidgets.QMessageBox(self)
                msg.setWindowTitle("Отчет создан")
                msg.setText("Полный Excel отчет успешно создан.")
                msg.setInformativeText(f"Файл сохранен по пути:\n{excel_path}\n\nОтчет включает:\n• Корма\n• Расчётные показатели\n• CNCPS (если доступен)\n• Сводка по рациону")
                
                
                open_btn = msg.addButton("Открыть отчет", QtWidgets.QMessageBox.ActionRole)
                msg.addButton(QtWidgets.QMessageBox.Ok)
                msg.exec()
                if open_after and msg.clickedButton() == open_btn:
                    try:
                        if os.name == 'nt':
                            os.startfile(excel_path)
                        else:
                            import subprocess
                            subprocess.run(['open', excel_path] if os.name == 'posix' and sys.platform == 'darwin' else ['xdg-open', excel_path])
                    except Exception as e:
                        QtWidgets.QMessageBox.information(self, "Информация", 
                            f"Excel файл сохранен по пути:\n{excel_path}\n\nОткройте его вручную.\nОшибка: {e}")
                        
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Ошибка", f"Не удалось создать Excel отчет:\n{e}")
    
    def _create_ration_summary_sheet(self, writer, feeds_df):
        """Создает лист со сводкой по рациону"""
        try:
            
            summary_data = []
            
            
            if hasattr(self, 'file_label') and self.file_label.text():
                summary_data.append(["Источник данных:", self.file_label.text()])
            else:
                summary_data.append(["Источник данных:", "Ручной ввод"])
            
            summary_data.append(["Дата создания отчета:", pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")])
            summary_data.append(["", ""])  # Пустая строка
            
            
            total_feeds = len(feeds_df)
            summary_data.append(["Общее количество кормов:", total_feeds])
            
            
            try:
                
                quantity_col = None
                for col in feeds_df.columns:
                    if 'ГП кг' in str(col) or 'СВ кг' in str(col):
                        quantity_col = col
                        break
                
                if quantity_col is not None:
                    total_amount = 0
                    for value in feeds_df[quantity_col]:
                        try:
                            total_amount += float(str(value).replace(',', '.'))
                        except (ValueError, TypeError):
                            pass
                    summary_data.append([f"Общее количество ({quantity_col}):", f"{total_amount:.2f}"])
            except Exception:
                pass
            
            summary_data.append(["", ""])  # Пустая строка
            
            
            summary_data.append(["Список кормов:", ""])
            for _, row in feeds_df.iterrows():
                feed_name = str(row.iloc[0]) if len(row) > 0 else "Неизвестный корм"
                summary_data.append([f"• {feed_name}", ""])
            
            
            summary_df = pd.DataFrame(summary_data, columns=["Параметр", "Значение"])
            summary_df.to_excel(writer, sheet_name='Сводка по рациону', index=False)
            
        except Exception as e:
            print(f"Ошибка при создании сводки по рациону: {e}")
