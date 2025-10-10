"""
Summary Panel widget for the application.
"""

from PySide6 import QtWidgets


class SummaryPanel(QtWidgets.QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Расчётные показатели", parent)
        root_layout = QtWidgets.QVBoxLayout(self)
        self.setStyleSheet("")
        # Make the block a bit bigger by default and allow resizing
        self.setMinimumHeight(360)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Expanding)

        # Кнопка "Рассчитать" и опциональные секции
        controls_row = QtWidgets.QHBoxLayout()
        
        # Optional sections toggles (слева)
        self.chk_cncps = QtWidgets.QCheckBox("Показать «Сводка CNCPS»")
        self.chk_econ = QtWidgets.QCheckBox("Показать «Экономический отчет»")
        controls_row.addWidget(self.chk_cncps)
        controls_row.addWidget(self.chk_econ)
        
        # Разделитель
        controls_row.addStretch(1)
        
        # Кнопка "Рассчитать" (справа)
        self.calculate_nutrients_btn = QtWidgets.QPushButton("Рассчитать")
        self.calculate_nutrients_btn.setMinimumHeight(36)
        self.calculate_nutrients_btn.setStyleSheet(
            """
            QPushButton { 
                background-color: #1976d2; 
                color: white; 
                border: 0px; 
                padding: 8px 16px; 
                border-radius: 6px; 
                font-weight: 600; 
                font-size: 14px; 
            }
            QPushButton:hover { 
                background-color: #1565c0; 
            }
            QPushButton:pressed { 
                background-color: #0d47a1; 
            }
            QPushButton:disabled { 
                background-color: #cccccc; 
                color: #666666; 
            }
            """
        )
        # Кнопка изначально неактивна
        self.calculate_nutrients_btn.setEnabled(False)
        controls_row.addWidget(self.calculate_nutrients_btn)
        
        root_layout.addLayout(controls_row)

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
        # Запрещаем редактирование таблицы
        self.table_summary.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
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
        # Запрещаем редактирование таблицы
        self.table_cncps.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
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
        # Запрещаем редактирование таблицы
        self.table_econ.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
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
