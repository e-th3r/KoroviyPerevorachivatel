"""
Theme management module for the application.
Contains all theme definitions and styling.
"""

class ThemeManager:
    """Manages application themes and styling"""
    
    @staticmethod
    def get_light_theme():
        """Return light theme stylesheet"""
        return """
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
            color: #000000;
        }
        QTableWidget::item {
            color: #000000;
        }
        QHeaderView::section {
            background-color: #e9ecef;
            padding: 4px;
            border: 1px solid #dee2e6;
            font-weight: bold;
            color: #000000;
        }
        QPushButton {
            background-color: #f8f9fa;
            border: 1px solid #ced4da;
            padding: 6px 12px;
            border-radius: 4px;
            color: #000000;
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
            color: #000000;
        }
        QSpinBox, QDoubleSpinBox {
            background-color: #ffffff;
            border: 1px solid #ced4da;
            padding: 4px;
            border-radius: 4px;
            color: #000000;
        }
        QScrollArea {
            background-color: #ffffff;
        }
        QLabel {
            color: #000000;
        }
        QCheckBox {
            color: #000000;
        }
        """

    @staticmethod
    def get_dark_theme():
        """Return dark theme stylesheet"""
        return """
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
        QTableWidget::item {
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

    @staticmethod
    def get_blue_theme():
        """Return blue theme stylesheet"""
        return """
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
            color: #1a202c;
        }
        QTableWidget::item {
            color: #1a202c;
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
            color: #1a202c;
        }
        QSpinBox, QDoubleSpinBox {
            background-color: #ffffff;
            border: 2px solid #3182ce;
            padding: 4px;
            border-radius: 4px;
            color: #1a202c;
        }
        QScrollArea {
            background-color: #f0f4f8;
        }
        QLabel {
            color: #1a202c;
        }
        QCheckBox {
            color: #1a202c;
        }
        """

    @staticmethod
    def apply_theme(widget, theme_name):
        """Apply the specified theme to a widget"""
        if theme_name == "System":
            widget.setStyleSheet("")
        elif theme_name == "Light":
            widget.setStyleSheet(ThemeManager.get_light_theme())
        elif theme_name == "Dark":
            widget.setStyleSheet(ThemeManager.get_dark_theme())
        elif theme_name == "Blue":
            widget.setStyleSheet(ThemeManager.get_blue_theme())
