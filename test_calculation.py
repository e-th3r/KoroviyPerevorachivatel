#!/usr/bin/env python3
"""
Тестовый скрипт для проверки расчета параметров
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from PySide6 import QtWidgets
from widgets import SummaryPanel

def test_summary_panel():
    """Тестирует SummaryPanel с реальными данными"""
    app = QtWidgets.QApplication(sys.argv)
    
    # Создаем панель сводки
    summary = SummaryPanel()
    summary.show()
    
    # Тестовые данные нутриентов
    test_nutrients = {
        "СП": 85.5,
        "НРП": 12.3,
        "Сол. КП": 16.8,
        "aNDFom": 28.4,
        "peNDF": 19.9,
        "Крахмал": 25.2,
        "Сахар (ВРУ)": 3.1,
        "ОЖК": 4.2,
        "ОЭ": 6.8,
        "НВУ": 51.3,
        "НСУ": 34.2,
        "СЖ": 3.8,
        "Зола": 6.8,
        "Ca": 0.68,
        "P": 0.42,
        "Mg": 0.17,
        "K": 1.28,
        "Na": 0.09,
        "Cl": 0.09,
        "S": 0.17,
    }
    
    print("Тестируем заполнение панели сводки...")
    summary.populate_with_nutrients(test_nutrients)
    print("Панель сводки заполнена тестовыми данными")
    
    # Показываем приложение на 3 секунды
    QtCore.QTimer.singleShot(3000, app.quit)
    
    return app.exec()

if __name__ == "__main__":
    from PySide6 import QtCore
    test_summary_panel()


