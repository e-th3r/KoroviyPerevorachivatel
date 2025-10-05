"""
Main application file for Предикт молока.
This is the entry point of the application.
"""

from __future__ import annotations
from PySide6 import QtWidgets, QtCore, QtGui
import sys
import random

from params import *
from themes import ThemeManager
from widgets import SummaryPanel, FeedsGroup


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
        self.load_ration_btn.clicked.connect(self._on_load_ration)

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

    def _on_load_ration(self):
        dlg = QtWidgets.QFileDialog(self, "Выберите файл Excel", "", "Excel Files (*.xlsx *.xls)")
        dlg.setFileMode(QtWidgets.QFileDialog.ExistingFile)
        if dlg.exec() == QtWidgets.QDialog.Accepted:
            paths = dlg.selectedFiles()
            if paths:
                self.feeds.load_from_excel(paths[0])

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
        ThemeManager.apply_theme(self, theme_name)

    def calculate_parameters(self):
        numbers = [random.random() * 100 for _ in range(17)]
        # Update placeholders for new sections
        self.summary.populate_demo()


def main():
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
