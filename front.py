from __future__ import annotations
from PySide6 import QtWidgets  # Импорт QtWidgets
from PySide6 import QtCore
import sys
from params import *
import random


class IndicatorsPanel(QtWidgets.QScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        container = QtWidgets.QWidget()
        self.setWidget(container)
        self.layout = QtWidgets.QGridLayout(container)
        self.layout.setColumnStretch(3, 1)
        self._add_header()
        self._populate_rows()

    def _add_header(self):
        header_font = self.font()
        header_font.setBold(True)
        labels = ["", "Показатель", "Текущее", "Целевое"]
        for c, text in enumerate(labels):
            lbl = QtWidgets.QLabel(text)
            lbl.setFont(header_font)
            self.layout.addWidget(lbl, 0, c)

    def _add_row(self, row_index: int, name: str, cur: float = 0.0, target: float = 0.0):
        chk = QtWidgets.QCheckBox()
        lbl = QtWidgets.QLabel(name)
        cur_spin = QtWidgets.QDoubleSpinBox()
        cur_spin.setRange(-999999, 999999)
        cur_spin.setDecimals(3)
        cur_spin.setValue(cur)
        tgt_spin = QtWidgets.QDoubleSpinBox()
        tgt_spin.setRange(-999999, 999999)
        tgt_spin.setDecimals(3)
        tgt_spin.setValue(target)
        self.layout.addWidget(chk, row_index, 0)
        self.layout.addWidget(lbl, row_index, 1)
        self.layout.addWidget(cur_spin, row_index, 2)
        self.layout.addWidget(tgt_spin, row_index, 3)

    def _populate_rows(self):
        names = [
            "Потребление СВ, кг",
            "Прогноз потребления по корму, кг СВ",
            "Прогноз потребления по животному, кг СВ",
            "Конверсия корма, надой/потребление",
            "СВ кормосмеси, %",
            "Потребность в воде, кг",
            "Молоко по лизину, кг",
            "Молоко по метионину, кг",
            "Молоко по протеину, кг",
            "Молоко по энергии, кг",
            "ЧЭЛ / NEL, МДж/кг СВ",
            "Обменная энергия, МДж/кг СВ",
            "Обменный протеин (MP), г",
            "nXP, г",
            "RNB, г/сутки",
            "Индекс обеспеченности микробов азотом, %",
        ]
        for idx, name in enumerate(names, start=1):
            self._add_row(idx, name)


class SummaryPanel(QtWidgets.QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Расчётные показатели", parent)
        vbox = QtWidgets.QVBoxLayout(self)
        self.setStyleSheet("")
        self.table = QtWidgets.QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            "Нутриент",
            "Единица",
            "СВ",
            "Содержание",
            "Единица",
        ])
        self.table.setStyleSheet("")
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        vbox.addWidget(self.table)

    def populate_demo(self):
        demo = [
            ("СП", "%", "16.86", "42.21", "г"),
            ("НРП", "% СП", "35.96", "—", "—"),
            ("Сол. КП", "%", "7.31", "18.28", "г"),
            ("aNDFom", "%", "26.56", "66.53", "г"),
        ]
        self.table.setRowCount(len(demo))
        for r, row in enumerate(demo):
            for c, val in enumerate(row):
                self.table.setItem(r, c, QtWidgets.QTableWidgetItem(str(val)))


class EnvGroup(QtWidgets.QGroupBox):
    def __init__(self, title: str, rows: list[tuple[str, float]], parent=None):
        super().__init__(title, parent)
        layout = QtWidgets.QGridLayout(self)
        for i, (label, value) in enumerate(rows):
            layout.addWidget(QtWidgets.QLabel(label), i, 0)
            spin = QtWidgets.QDoubleSpinBox()
            spin.setRange(-999999, 999999)
            spin.setDecimals(3)
            spin.setValue(value)
            spin.setMaximumWidth(120)
            layout.addWidget(spin, i, 1)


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
        del_btn.clicked.connect(lambda checked=False, row=r: self._delete_row_by_button())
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
            btn.clicked.connect(lambda checked=False, row=r: self._delete_row_by_button())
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


class HintsPanel(QtWidgets.QGroupBox):
    def __init__(self, parent=None):
        super().__init__("", parent)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addStretch(1)


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Предикт молока")
        self.resize(1280, 800)

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)

        main_layout = QtWidgets.QVBoxLayout(central)

        # Top bar with load and optimization controls and highlighted captions
        top_bar = QtWidgets.QHBoxLayout()
        self.load_ration_btn = QtWidgets.QPushButton("Загрузить рацион")
        self.load_ration_btn.setIcon(self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_DialogOpenButton))
        # Make the load button larger and more prominent
        self.load_ration_btn.setMinimumHeight(44)
        self.load_ration_btn.setIconSize(QtCore.QSize(22, 22))
        self.load_ration_btn.setStyleSheet(
            """
            QPushButton { padding: 8px 16px; font-size: 14px; font-weight: 600; }
            """
        )
        top_bar.addWidget(self.load_ration_btn)

        # Emphasized caption: Current values
        self.current_values_btn = QtWidgets.QPushButton("Текущие значения")
        self.current_values_btn.setMinimumHeight(44)
        self.current_values_btn.setStyleSheet(
            """
            QPushButton { background-color: #eeeeee; border: 1px solid #cccccc; padding: 6px 12px; font-weight: 600; }
            QPushButton:hover { background-color: #e6e6e6; }
            """
        )
        top_bar.addSpacing(8)
        top_bar.addWidget(self.current_values_btn)
        top_bar.addStretch(1)
        caption_opt = QtWidgets.QLabel("Оптимизировать по")
        caption_opt.setStyleSheet("font-weight: 600;")
        top_bar.addWidget(caption_opt)
        self.optimize_combo = QtWidgets.QComboBox()
        self.optimize_combo.addItems(["ЧЭЛ (NEL)", "Белку", "Энергии", "Прибыли"])
        self.optimize_combo.setMinimumWidth(180)
        top_bar.addWidget(self.optimize_combo)
        # Green optimize action button
        self.optimize_btn = QtWidgets.QPushButton("Оптимизировать")
        self.optimize_btn.setMinimumHeight(40)
        self.optimize_btn.setStyleSheet(
            """
            QPushButton { background-color: #2e7d32; color: white; border: 0px; padding: 8px 16px; border-radius: 8px; font-weight: 700; }
            QPushButton:hover { background-color: #1b5e20; }
            QPushButton:pressed { background-color: #145a17; }
            """
        )
        top_bar.addWidget(self.optimize_btn)
        main_layout.addLayout(top_bar)

        splitter = QtWidgets.QSplitter()
        splitter.setOrientation(QtCore.Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        # Left side
        left_panel = QtWidgets.QWidget()
        left_layout = QtWidgets.QVBoxLayout(left_panel)
        self.feeds = FeedsGroup()
        # Make feeds group expand
        self.feeds.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Expanding)
        left_layout.addWidget(self.feeds)
        # Summary block under feeds
        self.summary = SummaryPanel()
        self.summary.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Preferred)
        left_layout.addWidget(self.summary)
        # Stretch factors so both reach the bottom area elegantly
        left_layout.setStretch(0, 5)
        left_layout.setStretch(1, 2)

        # Right side (indicators)
        right_panel = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_panel)
        # Header label for right column
        header_label = QtWidgets.QLabel("Прогнозные значения ЖК")
        header_label.setStyleSheet("font-size: 20px; font-weight: 700;")
        right_layout.addWidget(header_label)

        # Middle content: metrics table
        middle_row = QtWidgets.QHBoxLayout()
        self.metrics_table = QtWidgets.QTableWidget(0, 3)
        self.metrics_table.setStyleSheet("QTableWidget { background-color: rgba(255,255,255,210); } QHeaderView::section { background-color: rgba(255,255,255,230); }")
        self.metrics_table.setHorizontalHeaderLabels(["Названия ЖК", "ЦП", "ПЗ"])
        self.metrics_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        # demo rows
        demo_rows = [
            ("Масляная", "16.0", "18.0"),
            ("Капроновая", "1.2", "1.4"),
            ("Каприловая", "0.8", "1.0"),
            ("Каприновая", "2.1", "2.2"),
            ("Лауриновая", "3.5", "3.6"),
        ]
        self.metrics_table.setRowCount(len(demo_rows))
        info_icon = self.style().standardIcon(QtWidgets.QStyle.StandardPixmap.SP_MessageBoxInformation)
        for r, (name, cp, pz) in enumerate(demo_rows):
            self.metrics_table.setItem(r, 0, QtWidgets.QTableWidgetItem(name))
            item_cp = QtWidgets.QTableWidgetItem(cp)
            item_cp.setIcon(info_icon)
            self.metrics_table.setItem(r, 1, item_cp)
            item_pz = QtWidgets.QTableWidgetItem(pz)
            item_pz.setIcon(info_icon)
            self.metrics_table.setItem(r, 2, item_pz)

        middle_row.addWidget(self.metrics_table, stretch=1)
        right_layout.addLayout(middle_row)

        # Remove final forecast box as requested
        right_layout.setStretch(0, 0)
        right_layout.setStretch(1, 1)

        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([800, 480])
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)

        # Place consensus button inside right panel
        self.calculate_btn = QtWidgets.QPushButton("Консенсус прогноз")
        self.calculate_btn.setMinimumHeight(48)
        self.calculate_btn.setStyleSheet(
            """
            QPushButton { background-color: #f57c00; color: white; border: 0px; padding: 10px 20px; border-radius: 8px; font-weight: 700; font-size: 16px; }
            QPushButton:hover { background-color: #ef6c00; }
            QPushButton:pressed { background-color: #e65100; }
            """
        )
        right_layout.addWidget(self.calculate_btn, alignment=QtCore.Qt.AlignHCenter)

        # Technical output table hidden (demo)
        self.output_table = QtWidgets.QTableWidget()
        self.output_table.setVisible(False)
        main_layout.addWidget(self.output_table)
        self.calculate_btn.clicked.connect(self.calculate_parameters)

    def calculate_parameters(self):
        numbers = [random.random() * 100 for _ in range(17)]
    #    output = Main_Output_Params(numbers)
        self._draw_output_params_table(self.output_table, output)
        # Update placeholders for new sections
        self.summary.populate_demo()
        self.final_label.setText("Прогноз: «демо» рассчитан")
'''
    def _draw_output_params_table(self, table: QtWidgets.QTableWidget, params: Main_Output_Params):
        table.clear()
        table.setColumnCount(6)
        table.setRowCount(len(params.returnArray()))
        table.setHorizontalHeaderLabels([
            "Кислота",
            "Значение",
            "Ед. измерения",
            "Допустимый минимум, %",
            "Допустимый максимум, %",
            "Находится в пределах нормы",
        ])
        for row_index, hr in enumerate(params.returnArrayHuman()):
            row_items = hr.toQTableRow()
            for col_index, item in enumerate(row_items):
                table.setItem(row_index, col_index, item)
'''

def main():
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()





#Нутриент
#СП
#Крахмал
#aNDFom
#ОЭ
#НРП
#ПНР 3x Уровень 1
#Сол. КП
#peNDF
#aNDFom фуража
#ЧЭЛ 3x NRC
#CHO C uNDF
#Сахар (ВРУ)
#Растворимая клетчатка
#СК
#НВУ
#СЖ
#ОЖК
#Зола
#Ca
#P
#Mg
#K
#НСУ


