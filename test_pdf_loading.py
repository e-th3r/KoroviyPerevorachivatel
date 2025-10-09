#!/usr/bin/env python3
"""
Тестовый скрипт для проверки загрузки PDF файла и расчета параметров
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from PySide6 import QtWidgets, QtCore
from main import MainWindow

def test_pdf_loading():
    """Тестирует загрузку PDF файла и расчет параметров"""
    app = QtWidgets.QApplication(sys.argv)
    
    # Создаем главное окно
    window = MainWindow()
    window.show()
    
    print("Приложение запущено. Попробуйте загрузить PDF файл через кнопку 'Загрузить рацион'")
    print("В консоли будут видны отладочные сообщения о процессе загрузки и расчета")
    
    # Показываем приложение
    return app.exec()

if __name__ == "__main__":
    test_pdf_loading()
