#!/usr/bin/env python3
"""
Тестовый скрипт для проверки расчета параметров с демо-данными
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from PySide6 import QtWidgets
from widgets import SummaryPanel, FeedsGroup

def test_calculation_with_demo():
    """Тестирует расчет с демо-данными кормов"""
    app = QtWidgets.QApplication(sys.argv)
    
    # Создаем панель сводки и группу кормов
    summary = SummaryPanel()
    feeds = FeedsGroup()
    
    # Показываем оба виджета
    feeds.show()
    summary.show()
    
    print("Демо-данные кормов:")
    print("Силос кукурузный: 8.0, 20.0, 120.0, 0.0, 12.0, 12000")
    print("Сено люцерны: 3.0, 3.5, 75.0, 0.0, 5.0, 25000")
    print("Комбикорм: 4.0, 4.5, 140.0, 0.0, 6.0, 22000")
    
    # Симулируем расчет нутриентов на основе демо-данных
    demo_nutrients = {
        "СП": 15.0,  # Среднее значение из демо-данных
        "НРП": 8.5,
        "Сол. КП": 12.3,
        "aNDFom": 22.1,
        "peNDF": 15.5,
        "Крахмал": 18.7,
        "Сахар (ВРУ)": 2.8,
        "ОЖК": 3.2,
        "ОЭ": 5.9,
        "НВУ": 9.0,
        "НСУ": 6.0,
        "СЖ": 2.9,
        "Зола": 1.2,
        "Ca": 0.12,
        "P": 0.08,
        "Mg": 0.03,
        "K": 0.23,
        "Na": 0.02,
        "Cl": 0.02,
        "S": 0.03,
    }
    
    print("\nРассчитанные нутриенты:")
    for nutrient, value in demo_nutrients.items():
        print(f"{nutrient}: {value}")
    
    print("\nЗаполняем панель сводки...")
    summary.populate_with_nutrients(demo_nutrients)
    print("Панель сводки заполнена!")
    
    # Показываем приложение на 5 секунд
    QtCore.QTimer.singleShot(5000, app.quit)
    
    return app.exec()

if __name__ == "__main__":
    from PySide6 import QtCore
    test_calculation_with_demo()


