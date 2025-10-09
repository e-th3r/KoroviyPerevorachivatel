"""
Environment Group widget for the application.
"""

from PySide6 import QtWidgets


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
