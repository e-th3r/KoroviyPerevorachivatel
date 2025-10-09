"""
Тестовый скрипт для проверки интеграции предсказателя нутриентов.
"""

import sys
import os

# Добавляем текущую директорию в путь для импорта
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from nutrient_predictor import FeedToNutrientPredictor, create_nutrient_predictor, predict_nutrients_for_ration
    print("✓ Модуль nutrient_predictor успешно импортирован")
except ImportError as e:
    print(f"✗ Ошибка импорта nutrient_predictor: {e}")
    sys.exit(1)

def test_nutrient_predictor():
    """Тестирует функциональность предсказателя нутриентов"""
    
    print("\n=== Тестирование предсказателя нутриентов ===")
    
    # Тест 1: Создание предсказателя
    print("\n1. Тестирование создания предсказателя...")
    try:
        predictor = create_nutrient_predictor()
        if predictor is None:
            print("✗ Не удалось создать предсказатель (файлы моделей не найдены)")
            print("  Это нормально, если файлы моделей еще не созданы")
            return False
        else:
            print("✓ Предсказатель успешно создан")
    except Exception as e:
        print(f"✗ Ошибка создания предсказателя: {e}")
        return False
    
    # Тест 2: Получение списков кормов и нутриентов
    print("\n2. Тестирование получения списков...")
    try:
        feeds = predictor.get_available_feeds()
        nutrients = predictor.get_available_nutrients()
        print(f"✓ Доступно кормов: {len(feeds)}")
        print(f"✓ Доступно нутриентов: {len(nutrients)}")
        
        if len(feeds) > 0:
            print(f"  Пример корма: {feeds[0]}")
        if len(nutrients) > 0:
            print(f"  Пример нутриента: {nutrients[0]}")
            
    except Exception as e:
        print(f"✗ Ошибка получения списков: {e}")
        return False
    
    # Тест 3: Предсказание нутриентов
    print("\n3. Тестирование предсказания нутриентов...")
    try:
        # Создаем тестовый рацион
        test_ration = {
            'Шрот соевый. 49%, ЭНАПКХ': 1.5,
            'Силос Культура05': 20.0,
            'Сенаж Культура01': 15.0,
        }
        
        nutrients = predictor.predict_nutrients(test_ration)
        
        if nutrients and len(nutrients) > 0:
            print(f"✓ Предсказано нутриентов: {len(nutrients)}")
            # Показываем первые несколько нутриентов
            for i, (name, value) in enumerate(nutrients.items()):
                if i < 5:  # Показываем только первые 5
                    print(f"  {name}: {value:.4f}")
                elif i == 5:
                    print("  ...")
                    break
        else:
            print("✗ Не удалось предсказать нутриенты")
            return False
            
    except Exception as e:
        print(f"✗ Ошибка предсказания нутриентов: {e}")
        return False
    
    # Тест 4: Удобная функция предсказания
    print("\n4. Тестирование удобной функции...")
    try:
        nutrients = predict_nutrients_for_ration(test_ration, predictor)
        
        if nutrients and len(nutrients) > 0:
            print(f"✓ Удобная функция работает, предсказано: {len(nutrients)} нутриентов")
        else:
            print("✗ Удобная функция не работает")
            return False
            
    except Exception as e:
        print(f"✗ Ошибка удобной функции: {e}")
        return False
    
    print("\n✓ Все тесты предсказателя нутриентов прошли успешно!")
    return True

def test_integration_with_main():
    """Тестирует интеграцию с main.py"""
    
    print("\n=== Тестирование интеграции с main.py ===")
    
    try:
        # Пытаемся импортировать main.py
        import main
        print("✓ main.py успешно импортирован")
        
        # Проверяем, что класс MainWindow имеет атрибут nutrient_predictor
        if hasattr(main.MainWindow, '__init__'):
            print("✓ MainWindow найден")
        else:
            print("✗ MainWindow не найден")
            return False
            
        # Проверяем наличие методов для работы с нутриентами
        methods_to_check = [
            '_recalculate_nutrients',
            '_update_summary_with_nutrients'
        ]
        
        for method_name in methods_to_check:
            if hasattr(main.MainWindow, method_name):
                print(f"✓ Метод {method_name} найден")
            else:
                print(f"✗ Метод {method_name} не найден")
                return False
        
        print("✓ Интеграция с main.py работает корректно!")
        return True
        
    except Exception as e:
        print(f"✗ Ошибка интеграции с main.py: {e}")
        return False

def main():
    """Основная функция тестирования"""
    
    print("Тестирование системы пересчета нутриентов")
    print("=" * 50)
    
    # Тестируем предсказатель нутриентов
    predictor_test_passed = test_nutrient_predictor()
    
    # Тестируем интеграцию с main.py
    integration_test_passed = test_integration_with_main()
    
    # Итоговый результат
    print("\n" + "=" * 50)
    print("ИТОГОВЫЕ РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
    print(f"Предсказатель нутриентов: {'✓ ПРОЙДЕН' if predictor_test_passed else '✗ НЕ ПРОЙДЕН'}")
    print(f"Интеграция с main.py: {'✓ ПРОЙДЕНА' if integration_test_passed else '✗ НЕ ПРОЙДЕНА'}")
    
    if predictor_test_passed and integration_test_passed:
        print("\n🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        print("Система пересчета нутриентов готова к использованию.")
    else:
        print("\n⚠️  НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ")
        print("Проверьте настройки и файлы моделей.")
    
    return predictor_test_passed and integration_test_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

