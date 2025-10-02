"""
Hints Panel widget for the application.
"""

from PySide6 import QtWidgets


class HintsPanel(QtWidgets.QGroupBox):
    def __init__(self, parent=None):
        super().__init__("", parent)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addStretch(1)
