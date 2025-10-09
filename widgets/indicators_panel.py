"""
Indicators Panel widget for the application.
"""

from PySide6 import QtWidgets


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
