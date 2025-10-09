from __future__ import annotations
from PySide6 import QtWidgets  # Импорт QtWidgets
from PySide6 import QtCore
from PySide6 import QtGui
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
        root_layout = QtWidgets.QVBoxLayout(self)
        self.setStyleSheet("")
        # Make the block a bit bigger by default
        self.setMinimumHeight(360)

        # Optional sections toggles
        toggles_row = QtWidgets.QHBoxLayout()
        self.chk_cncps = QtWidgets.QCheckBox("Показать \u00abСводка CNCPS\u00bb")
        self.chk_econ = QtWidgets.QCheckBox("Показать \u00abЭкономический отчет\u00bb")
        toggles_row.addWidget(self.chk_cncps)
        toggles_row.addWidget(self.chk_econ)
        toggles_row.addStretch(1)
        root_layout.addLayout(toggles_row)

        # Scrollable content area
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        root_layout.addWidget(scroll)

        content = QtWidgets.QWidget()
        scroll.setWidget(content)
        content_layout = QtWidgets.QHBoxLayout(content)  # Changed to horizontal layout

        # 1) Сводный анализ: Лактирующая корова (always visible)
        self.gb_summary = QtWidgets.QGroupBox("Сводный анализ: Лактирующая корова")
        gb1_layout = QtWidgets.QVBoxLayout(self.gb_summary)
        self.table_summary = QtWidgets.QTableWidget(0, 5)
        self.table_summary.setHorizontalHeaderLabels([
            "Нутриент",
            "Единица",
            "СВ",
            "Содержание",
            "Единица",
        ])
        self.table_summary.horizontalHeader().setStretchLastSection(True)
        self.table_summary.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        gb1_layout.addWidget(self.table_summary)
        content_layout.addWidget(self.gb_summary)

        # 2) Сводка CNCPS (optional)
        self.gb_cncps = QtWidgets.QGroupBox("Сводка CNCPS")
        gb2_layout = QtWidgets.QVBoxLayout(self.gb_cncps)
        self.table_cncps = QtWidgets.QTableWidget(0, 4)
        self.table_cncps.setHorizontalHeaderLabels([
            "Показатель",
            "Ед.",
            "Значение",
            "Комментарий",
        ])
        self.table_cncps.horizontalHeader().setStretchLastSection(True)
        self.table_cncps.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        gb2_layout.addWidget(self.table_cncps)
        content_layout.addWidget(self.gb_cncps)
        self.gb_cncps.setVisible(False)

        # 3) Экономический отчет (optional)
        self.gb_econ = QtWidgets.QGroupBox("Экономический отчет")
        gb3_layout = QtWidgets.QVBoxLayout(self.gb_econ)
        self.table_econ = QtWidgets.QTableWidget(0, 4)
        self.table_econ.setHorizontalHeaderLabels([
            "Статья",
            "Ед.",
            "Значение",
            "Примечание",
        ])
        self.table_econ.horizontalHeader().setStretchLastSection(True)
        self.table_econ.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        gb3_layout.addWidget(self.table_econ)
        content_layout.addWidget(self.gb_econ)
        self.gb_econ.setVisible(False)

        # Wire toggles
        self.chk_cncps.toggled.connect(self.gb_cncps.setVisible)
        self.chk_econ.toggled.connect(self.gb_econ.setVisible)

    def populate_demo(self):
        # Summary
        demo_summary = [
            ("СП", "%", "16.86", "42.21", "г"),
            ("НРП", "% СП", "35.96", "—", "—"),
            ("Сол. КП", "%", "7.31", "18.28", "г"),
            ("aNDFom", "%", "26.56", "66.53", "г"),
        ]
        self.table_summary.setRowCount(len(demo_summary))
        for r, row in enumerate(demo_summary):
            for c, val in enumerate(row):
                self.table_summary.setItem(r, c, QtWidgets.QTableWidgetItem(str(val)))

        # CNCPS (only fill when visible or for demo)
        demo_cncps = [
            ("uNDF240", "% СВ", "8.2", "Цель 6-9"),
            ("peNDF", "% СВ", "19.5", "В норме"),
            ("RNB", "г/сут", "-12", "Лёгкий дефицит"),
        ]
        self.table_cncps.setRowCount(len(demo_cncps))
        for r, row in enumerate(demo_cncps):
            for c, val in enumerate(row):
                self.table_cncps.setItem(r, c, QtWidgets.QTableWidgetItem(str(val)))

        # Economic report (demo)
        demo_econ = [
            ("Стоимость рациона", "руб/гол/сут", "335.4", ""),
            ("Выручка от молока", "руб/гол/сут", "540.0", "Цена 36 руб/л"),
            ("Валовая маржа", "руб/гол/сут", "204.6", ""),
        ]
        self.table_econ.setRowCount(len(demo_econ))
        for r, row in enumerate(demo_econ):
            for c, val in enumerate(row):
                self.table_econ.setItem(r, c, QtWidgets.QTableWidgetItem(str(val)))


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
        
        # Create menu bar
        self._create_menu_bar()
        
        # Initialize theme
        self.current_theme = "System"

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
        left_layout.setStretch(1, 3)

        # Right side (indicators)
        right_panel = QtWidgets.QWidget()
        right_layout = QtWidgets.QVBoxLayout(right_panel)
        # Header label for right column
        header_label = QtWidgets.QLabel("Прогнозные значения ЖК")
        header_label.setStyleSheet("font-size: 20px; font-weight: 700;")
        right_layout.addWidget(header_label)

        # Middle content: metrics table
        middle_row = QtWidgets.QHBoxLayout()
        self.metrics_table = QtWidgets.QTableWidget(0, 4)
        # Remove hardcoded styling to allow theme inheritance
        self.metrics_table.setStyleSheet("")
        self.metrics_table.setHorizontalHeaderLabels(["Названия ЖК", "ЦП", "ПЗ", ""])
        self.metrics_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        # Make the last column (info) fit its content
        self.metrics_table.horizontalHeader().setSectionResizeMode(3, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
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
            self.metrics_table.setItem(r, 1, QtWidgets.QTableWidgetItem(cp))
            self.metrics_table.setItem(r, 2, QtWidgets.QTableWidgetItem(pz))
            info_item = QtWidgets.QTableWidgetItem("")
            info_item.setIcon(info_icon)
            # Keep the icon cell non-editable
            info_item.setFlags(QtCore.Qt.ItemIsEnabled)
            self.metrics_table.setItem(r, 3, info_item)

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

    def _create_menu_bar(self):
        """Create the menu bar with View menu for theme selection"""
        menubar = self.menuBar()
        
        # View menu
        view_menu = menubar.addMenu("View")
        
        # Theme submenu
        theme_menu = view_menu.addMenu("Theme")
        
        # Theme actions
        self.theme_group = QtGui.QActionGroup(self)
        
        system_action = QtGui.QAction("System", self)
        system_action.setCheckable(True)
        system_action.setChecked(True)
        system_action.triggered.connect(lambda: self._apply_theme("System"))
        self.theme_group.addAction(system_action)
        theme_menu.addAction(system_action)
        
        light_action = QtGui.QAction("Light", self)
        light_action.setCheckable(True)
        light_action.triggered.connect(lambda: self._apply_theme("Light"))
        self.theme_group.addAction(light_action)
        theme_menu.addAction(light_action)
        
        dark_action = QtGui.QAction("Dark", self)
        dark_action.setCheckable(True)
        dark_action.triggered.connect(lambda: self._apply_theme("Dark"))
        self.theme_group.addAction(dark_action)
        theme_menu.addAction(dark_action)
        
        blue_action = QtGui.QAction("Blue", self)
        blue_action.setCheckable(True)
        blue_action.triggered.connect(lambda: self._apply_theme("Blue"))
        self.theme_group.addAction(blue_action)
        theme_menu.addAction(blue_action)

    def _apply_theme(self, theme_name):
        """Apply the selected theme to the application"""
        self.current_theme = theme_name
        
        if theme_name == "System":
            # Reset to system default
            self.setStyleSheet("")
        elif theme_name == "Light":
            self._apply_light_theme()
        elif theme_name == "Dark":
            self._apply_dark_theme()
        elif theme_name == "Blue":
            self._apply_blue_theme()

    def _apply_light_theme(self):
        """Apply light theme styling"""
        light_style = """
        QMainWindow {
            background-color: #ffffff;
            color: #000000;
        }
        QWidget {
            background-color: #ffffff;
            color: #000000;
        }
        QGroupBox {
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 4px;
            margin-top: 10px;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
            color: #495057;
            font-weight: bold;
        }
        QTableWidget {
            background-color: #ffffff;
            alternate-background-color: #f8f9fa;
            gridline-color: #dee2e6;
            selection-background-color: #007bff;
        }
        QHeaderView::section {
            background-color: #e9ecef;
            padding: 4px;
            border: 1px solid #dee2e6;
            font-weight: bold;
        }
        QPushButton {
            background-color: #f8f9fa;
            border: 1px solid #ced4da;
            padding: 6px 12px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #e9ecef;
        }
        QPushButton:pressed {
            background-color: #dee2e6;
        }
        QComboBox {
            background-color: #ffffff;
            border: 1px solid #ced4da;
            padding: 4px;
            border-radius: 4px;
        }
        QSpinBox, QDoubleSpinBox {
            background-color: #ffffff;
            border: 1px solid #ced4da;
            padding: 4px;
            border-radius: 4px;
        }
        QScrollArea {
            background-color: #ffffff;
        }
        """
        self.setStyleSheet(light_style)

    def _apply_dark_theme(self):
        """Apply dark theme styling"""
        dark_style = """
        QMainWindow {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        QWidget {
            background-color: #2b2b2b;
            color: #ffffff;
        }
        QGroupBox {
            background-color: #3c3c3c;
            border: 1px solid #555555;
            border-radius: 4px;
            margin-top: 10px;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
            color: #ffffff;
            font-weight: bold;
        }
        QTableWidget {
            background-color: #3c3c3c;
            alternate-background-color: #4a4a4a;
            gridline-color: #555555;
            selection-background-color: #0078d4;
            color: #ffffff;
        }
        QHeaderView::section {
            background-color: #4a4a4a;
            padding: 4px;
            border: 1px solid #555555;
            font-weight: bold;
            color: #ffffff;
        }
        QPushButton {
            background-color: #4a4a4a;
            border: 1px solid #666666;
            padding: 6px 12px;
            border-radius: 4px;
            color: #ffffff;
        }
        QPushButton:hover {
            background-color: #5a5a5a;
        }
        QPushButton:pressed {
            background-color: #666666;
        }
        QComboBox {
            background-color: #4a4a4a;
            border: 1px solid #666666;
            padding: 4px;
            border-radius: 4px;
            color: #ffffff;
        }
        QComboBox::drop-down {
            border: none;
        }
        QComboBox::down-arrow {
            image: none;
            border-left: 4px solid transparent;
            border-right: 4px solid transparent;
            border-top: 4px solid #ffffff;
        }
        QSpinBox, QDoubleSpinBox {
            background-color: #4a4a4a;
            border: 1px solid #666666;
            padding: 4px;
            border-radius: 4px;
            color: #ffffff;
        }
        QScrollArea {
            background-color: #2b2b2b;
        }
        QLabel {
            color: #ffffff;
        }
        QCheckBox {
            color: #ffffff;
        }
        QMenuBar {
            background-color: #3c3c3c;
            color: #ffffff;
        }
        QMenuBar::item:selected {
            background-color: #0078d4;
        }
        QMenu {
            background-color: #3c3c3c;
            color: #ffffff;
            border: 1px solid #555555;
        }
        QMenu::item:selected {
            background-color: #0078d4;
        }
        """
        self.setStyleSheet(dark_style)

    def _apply_blue_theme(self):
        """Apply blue theme styling"""
        blue_style = """
        QMainWindow {
            background-color: #f0f4f8;
            color: #1a202c;
        }
        QWidget {
            background-color: #f0f4f8;
            color: #1a202c;
        }
        QGroupBox {
            background-color: #ffffff;
            border: 2px solid #3182ce;
            border-radius: 6px;
            margin-top: 10px;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
            color: #3182ce;
            font-weight: bold;
        }
        QTableWidget {
            background-color: #ffffff;
            alternate-background-color: #edf2f7;
            gridline-color: #cbd5e0;
            selection-background-color: #3182ce;
        }
        QHeaderView::section {
            background-color: #bee3f8;
            padding: 4px;
            border: 1px solid #90cdf4;
            font-weight: bold;
            color: #1a365d;
        }
        QPushButton {
            background-color: #ffffff;
            border: 2px solid #3182ce;
            padding: 6px 12px;
            border-radius: 6px;
            color: #3182ce;
            font-weight: 600;
        }
        QPushButton:hover {
            background-color: #3182ce;
            color: #ffffff;
        }
        QPushButton:pressed {
            background-color: #2c5282;
        }
        QComboBox {
            background-color: #ffffff;
            border: 2px solid #3182ce;
            padding: 4px;
            border-radius: 4px;
        }
        QSpinBox, QDoubleSpinBox {
            background-color: #ffffff;
            border: 2px solid #3182ce;
            padding: 4px;
            border-radius: 4px;
        }
        QScrollArea {
            background-color: #f0f4f8;
        }
        """
        self.setStyleSheet(blue_style)

    def calculate_parameters(self):
        numbers = [random.random() * 100 for _ in range(17)]
    #    output = Main_Output_Params(numbers)
    #    self._draw_output_params_table(self.output_table, output)
        # Update placeholders for new sections
        self.summary.populate_demo()
    #    self.final_label.setText("Прогноз: «демо» рассчитан")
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


