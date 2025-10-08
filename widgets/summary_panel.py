"""
Summary Panel widget for the application.
"""

from PySide6 import QtWidgets


class SummaryPanel(QtWidgets.QGroupBox):
    def __init__(self, parent=None):
        super().__init__("Расчётные показатели", parent)
        root_layout = QtWidgets.QVBoxLayout(self)
        self.setStyleSheet("")
        # Make the block a bit bigger by default
        self.setMinimumHeight(360)

        # Optional sections toggles
        toggles_row = QtWidgets.QHBoxLayout()
        self.chk_cncps = QtWidgets.QCheckBox("Показать «Сводка CNCPS»")
        self.chk_econ = QtWidgets.QCheckBox("Показать «Экономический отчет»")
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
        content_layout = QtWidgets.QVBoxLayout(content)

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

        content_layout.addStretch(1)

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

    def populate_with_nutrients(self, nutrients_dict: dict):
        """Заполняет таблицу расчетных показателей значениями нутриентов"""
        # Основные нутриенты для отображения
        key_nutrients = [
            ("СП", "%", "г"),
            ("НРП", "% СП", "—"),
            ("Сол. КП", "%", "г"),
            ("aNDFom", "%", "г"),
            ("peNDF", "%", "г"),
            ("Крахмал", "%", "г"),
            ("Сахар (ВРУ)", "%", "г"),
            ("ОЖК", "%", "г"),
            ("ОЭ", "МДж/кг", "МДж"),
            ("НВУ", "%", "г"),
            ("НСУ", "%", "г"),
            ("СЖ", "%", "г"),
            ("Зола", "%", "г"),
            ("Ca", "%", "г"),
            ("P", "%", "г"),
            ("Mg", "%", "г"),
            ("K", "%", "г"),
            ("Na", "%", "г"),
            ("Cl", "%", "г"),
            ("S", "%", "г"),
        ]
        
        # Фильтруем только те нутриенты, которые есть в словаре
        available_nutrients = []
        for nutrient, unit, display_unit in key_nutrients:
            if nutrient in nutrients_dict:
                value = nutrients_dict[nutrient]
                available_nutrients.append((nutrient, unit, f"{value:.2f}", f"{value:.2f}", display_unit))
        
        self.table_summary.setRowCount(len(available_nutrients))
        for r, (nutrient, unit, sv_value, content_value, display_unit) in enumerate(available_nutrients):
            self.table_summary.setItem(r, 0, QtWidgets.QTableWidgetItem(nutrient))
            self.table_summary.setItem(r, 1, QtWidgets.QTableWidgetItem(unit))
            self.table_summary.setItem(r, 2, QtWidgets.QTableWidgetItem(sv_value))
            self.table_summary.setItem(r, 3, QtWidgets.QTableWidgetItem(content_value))
            self.table_summary.setItem(r, 4, QtWidgets.QTableWidgetItem(display_unit))

    def update_nutrients(self, nutrients_dict: dict):
        """Обновляет значения нутриентов в таблице"""
        for r in range(self.table_summary.rowCount()):
            nutrient_item = self.table_summary.item(r, 0)
            if nutrient_item is None:
                continue
            
            nutrient_name = nutrient_item.text()
            if nutrient_name in nutrients_dict:
                value = nutrients_dict[nutrient_name]
                # Обновляем значения в колонках СВ и Содержание
                self.table_summary.setItem(r, 2, QtWidgets.QTableWidgetItem(f"{value:.2f}"))
                self.table_summary.setItem(r, 3, QtWidgets.QTableWidgetItem(f"{value:.2f}"))

    def ensure_populated(self):
        """Убеждается, что таблица заполнена (демо-данными, если пустая)"""
        if self.table_summary.rowCount() == 0:
            self.populate_demo()