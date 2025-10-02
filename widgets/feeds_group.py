"""
Feeds Group widget for the application.
"""

from PySide6 import QtWidgets, QtCore


class FeedsGroup(QtWidgets.QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Корма", parent)
        vbox = QtWidgets.QVBoxLayout(self)
        # default styling for group box
        self.setStyleSheet("")

        controls = QtWidgets.QHBoxLayout()
        self.remove_all_btn = QtWidgets.QPushButton("Удалить все корма")
        self.remove_all_btn.setIcon(self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_TrashIcon))
        self.remove_all_btn.setToolTip("Очистить таблицу кормов")
        self.remove_all_btn.setStyleSheet(
            """
            QPushButton { background-color: #d32f2f; color: white; border: 0px; padding: 6px 10px; border-radius: 4px; }
            QPushButton:hover { background-color: #c62828; }
            QPushButton:pressed { background-color: #b71c1c; }
            """
        )
        controls.addStretch(1)
        controls.addWidget(self.remove_all_btn)
        vbox.addLayout(controls)

        # Add an extra column for row actions (+/-)
        self.table = QtWidgets.QTableWidget(0, 8)
        self.table.setStyleSheet("")
        self.table.setHorizontalHeaderLabels([
            "Название",
            "кг/день (в СВ)",
            "кг/день (в ОВ)",
            "Сумма на голову",
            "Мин. лимит, кг СВ",
            "Макс. лимит, кг СВ",
            "Стоимость 1 т",
            "",
        ])
        # Make action column fit its content
        self.table.horizontalHeader().setSectionResizeMode(7, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        vbox.addWidget(self.table)

        # Wire actions
        self.remove_all_btn.clicked.connect(self.table.clearContents)
        self.remove_all_btn.clicked.connect(lambda: self.table.setRowCount(0))

        # Populate with demo rows
        self._add_demo_rows()
        self._ensure_adder_row()

    def _insert_data_row(self, values: list[str]):
        r = self.table.rowCount()
        self.table.insertRow(r)
        # Fill data columns (0..6)
        for c, val in enumerate(values[:7]):
            self.table.setItem(r, c, QtWidgets.QTableWidgetItem(val))
        # Add delete button in actions column (7)
        del_btn = QtWidgets.QToolButton()
        del_btn.setText("-")
        del_btn.setToolTip("Удалить строку")
        del_btn.setFixedSize(28, 24)
        del_btn.clicked.connect(self._delete_row_by_button)
        self.table.setCellWidget(r, 7, del_btn)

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
        self.table.setCellWidget(adder_row, 7, plus_btn)
        # Make adder row read-only/empty in data columns
        for c in range(7):
            item = QtWidgets.QTableWidgetItem("")
            item.setFlags(QtCore.Qt.ItemIsEnabled)  # not editable/selectable
            self.table.setItem(adder_row, c, item)

    def _normalize_action_buttons(self):
        # Rebuild delete buttons for all data rows (exclude last adder row)
        total = self.table.rowCount()
        for r in range(total - 1):
            btn = QtWidgets.QToolButton()
            btn.setText("-")
            btn.setToolTip("Удалить строку")
            btn.setFixedSize(28, 24)
            btn.clicked.connect(self._delete_row_by_button)
            self.table.setCellWidget(r, 7, btn)

    def _delete_row_by_button(self):
        sender = self.sender()
        # Find the row containing this button
        for r in range(self.table.rowCount()):
            if self.table.cellWidget(r, 7) is sender:
                self.table.removeRow(r)
                break
        # Ensure adder row exists at the bottom
        if self.table.rowCount() == 0 or self.table.cellWidget(self.table.rowCount() - 1, 7) is None or getattr(self.table.cellWidget(self.table.rowCount() - 1, 7), 'text', lambda: '')() != '+':
            self._ensure_adder_row()
        else:
            # When a row is deleted, rebuild buttons to ensure they still work
            self._normalize_action_buttons()

    def _on_add_clicked(self):
        # Insert new data row before the last (adder) row
        insert_at = max(0, self.table.rowCount() - 1)
        self.table.insertRow(insert_at)
        defaults = [f"Корм {insert_at + 1}", "", "", "", "", "", ""]
        for c, val in enumerate(defaults):
            self.table.setItem(insert_at, c, QtWidgets.QTableWidgetItem(val))
        # Move the plus row to remain the last row (already last); just rebuild delete buttons
        self._normalize_action_buttons()
