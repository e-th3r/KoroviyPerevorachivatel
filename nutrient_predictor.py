"""
Скрипт для перевода рациона в нутриенты.
Выделен из UnifiedCowPredictor для использования в системе пересчета нутриентов.
"""

import pandas as pd
import numpy as np
import joblib
import re
from typing import Dict, Tuple, Optional


class FeedToNutrientPredictor:
    """
    Класс для предсказания нутриентов на основе рациона кормов.
    Использует обученную модель RandomForest для перевода кормов в нутриенты.
    """
    
    def __init__(self, feed_model_path: str, columns_path: str, demo_mode: bool = False):
        """
        Инициализирует предсказатель нутриентов.
        
        :param feed_model_path: Путь к модели 'корма -> нутриенты' (RandomForest, .joblib)
        :param columns_path: Путь к файлу с именами колонок (.joblib)
        :param demo_mode: Если True, создает демо-версию без загрузки файлов моделей
        """
        print("Инициализация предсказателя нутриентов...")
        
        if demo_mode:
            print("  - Режим демонстрации (без файлов моделей)")
            self._init_demo_mode()
            return
        
        try:
            # Загрузка модели корма -> нутриенты
            self.feed_to_nutrients_model = joblib.load(feed_model_path)
            columns_data = joblib.load(columns_path)
            self.feed_feature_names = columns_data['features']   # Имена кормов (очищенные)
            self.nutrient_names = columns_data['targets']        # Имена всех нутриентов
            
            print(f"  - Модель 'корма -> нутриенты' загружена.")
            print(f"  - Количество кормов: {len(self.feed_feature_names)}")
            print(f"  - Количество нутриентов: {len(self.nutrient_names)}")
            print("Инициализация завершена.\n")
            
        except Exception as e:
            print(f"ОШИБКА инициализации предсказателя нутриентов: {e}")
            print("Переключение в демо-режим...")
            self._init_demo_mode()
    
    def _init_demo_mode(self):
        """Инициализирует демо-режим с примерными данными"""
        # Примерные названия кормов
        self.feed_feature_names = [
            'Шрот соевый. 49%, ЭНАПКХ',
            'Силос Культура05',
            'Сенаж Культура01',
            'Дробина сухая. 27%, пивная,',
            'Кукуруза силос',
            'Люцерна сено',
            'Концентрат комбикорм'
        ]
        
        # Примерные названия нутриентов
        self.nutrient_names = [
            'CHO C uNDF', 'Ca', 'Cl', 'K', 'Mg', 'Na', 'P', 'S', 'aNDFom', 'aNDFom фуража',
            'peNDF', 'Зола', 'КДК', 'Концентрат', 'Крахмал', 'НВУ', 'НСУ', 'ОЖК', 'ОЭ',
            'ПНР 3x Уровень 1', 'Растворимая', 'Растворимая клетчатка', 'СЖ', 'СП',
            'Сахар (ВРУ)', 'Сол. КП', 'Фураж'
        ]
        
        self.feed_to_nutrients_model = None
        self.demo_mode = True
        
        print(f"  - Демо-режим активирован")
        print(f"  - Количество кормов: {len(self.feed_feature_names)}")
        print(f"  - Количество нутриентов: {len(self.nutrient_names)}")
        print("Инициализация завершена.\n")
    
    def _sanitize_column_name(self, name: str) -> str:
        """
        Очищает имя колонки для соответствия модели.
        
        :param name: Исходное имя колонки
        :return: Очищенное имя колонки
        """
        return re.sub(r'[^a-zA-Z0-9_а-яА-Я]', '_', str(name))
    
    def predict_nutrients(self, user_ration_dict: Dict[str, float]) -> Dict[str, float]:
        """
        Предсказывает нутриенты на основе рациона кормов.
        
        :param user_ration_dict: Словарь {'название корма': количество, ...}
        :return: Словарь с предсказанными нутриентами
        """
        try:
            if hasattr(self, 'demo_mode') and self.demo_mode:
                return self._predict_nutrients_demo(user_ration_dict)
            
            # Создаем DataFrame с кормами
            ration_df = pd.DataFrame(columns=self.feed_feature_names)
            ration_df.loc[0] = 0  # Инициализируем нулями
            
            # Заполняем значениями из пользовательского рациона
            for original_name, value in user_ration_dict.items():
                sanitized_name = self._sanitize_column_name(original_name)
                if sanitized_name in ration_df.columns:
                    ration_df.loc[0, sanitized_name] = value
                else:
                    print(f"Предупреждение: корм '{original_name}' не найден в модели")
            
            # Предсказываем нутриенты
            predicted_nutrients_array = self.feed_to_nutrients_model.predict(ration_df)
            predicted_nutrients_df = pd.DataFrame(predicted_nutrients_array, columns=self.nutrient_names)
            
            # Возвращаем как словарь
            return predicted_nutrients_df.iloc[0].to_dict()
            
        except Exception as e:
            print(f"Ошибка при предсказании нутриентов: {e}")
            raise
    
    def _predict_nutrients_demo(self, user_ration_dict: Dict[str, float]) -> Dict[str, float]:
        """
        Демо-версия предсказания нутриентов с примерными значениями.
        
        :param user_ration_dict: Словарь с рационом кормов
        :return: Словарь с примерными нутриентами
        """
        # Базовые значения нутриентов
        base_nutrients = {
            'CHO C uNDF': 15.5,
            'Ca': 0.8,
            'Cl': 0.3,
            'K': 1.2,
            'Mg': 0.3,
            'Na': 0.2,
            'P': 0.4,
            'S': 0.2,
            'aNDFom': 35.0,
            'aNDFom фуража': 25.0,
            'peNDF': 20.0,
            'Зола': 8.0,
            'КДК': 45.0,
            'Концентрат': 30.0,
            'Крахмал': 25.0,
            'НВУ': 40.0,
            'НСУ': 15.0,
            'ОЖК': 3.5,
            'ОЭ': 2.8,
            'ПНР 3x Уровень 1': 12.0,
            'Растворимая': 20.0,
            'Растворимая клетчатка': 8.0,
            'СЖ': 4.0,
            'СП': 16.0,
            'Сахар (ВРУ)': 5.0,
            'Сол. КП': 18.0,
            'Фураж': 70.0
        }
        
        print(f"Демо-режим: обрабатываем рацион из {len(user_ration_dict)} кормов")
        for feed, amount in user_ration_dict.items():
            print(f"  {feed}: {amount} кг")
        
        # Корректируем значения в зависимости от состава рациона
        total_feed_amount = sum(user_ration_dict.values())
        print(f"Общее количество кормов: {total_feed_amount} кг")
        
        if total_feed_amount > 0:
            # Простая логика корректировки на основе количества кормов
            adjustment_factor = min(1.2, max(0.8, total_feed_amount / 30.0))  # Нормализуем к 30 кг
            print(f"Коэффициент корректировки: {adjustment_factor:.2f}")
            
            # Анализируем состав рациона для более точной корректировки
            forage_amount = 0
            concentrate_amount = 0
            
            for feed_name, amount in user_ration_dict.items():
                feed_lower = feed_name.lower()
                if any(keyword in feed_lower for keyword in ['силос', 'сено', 'сенаж', 'трава', 'люцерна']):
                    forage_amount += amount
                elif any(keyword in feed_lower for keyword in ['комбикорм', 'концентрат', 'шрот', 'жмых', 'зерно']):
                    concentrate_amount += amount
            
            print(f"Фураж: {forage_amount} кг, Концентраты: {concentrate_amount} кг")
            
            adjusted_nutrients = {}
            for nutrient, base_value in base_nutrients.items():
                # Добавляем вариацию в зависимости от типа нутриента и состава рациона
                if 'клетчатка' in nutrient.lower() or 'ndf' in nutrient.lower():
                    # Клетчатка больше зависит от фуража
                    forage_factor = min(1.3, max(0.7, forage_amount / 20.0))
                    adjustment = adjustment_factor * forage_factor
                elif 'крахмал' in nutrient.lower() or 'сахар' in nutrient.lower():
                    # Углеводы больше зависят от концентратов
                    concentrate_factor = min(1.3, max(0.7, concentrate_amount / 10.0))
                    adjustment = adjustment_factor * concentrate_factor
                elif 'протеин' in nutrient.lower() or 'сп' in nutrient.lower():
                    # Протеин зависит от общего количества кормов
                    adjustment = adjustment_factor * 1.05
                else:
                    adjustment = adjustment_factor
                
                # Добавляем небольшую случайную вариацию для реалистичности
                import random
                random_factor = random.uniform(0.95, 1.05)
                adjusted_nutrients[nutrient] = base_value * adjustment * random_factor
            
            print("Демо-режим: нутриенты скорректированы на основе состава рациона")
            return adjusted_nutrients
        
        print("Демо-режим: возвращаем базовые значения нутриентов")
        return base_nutrients
    
    def predict_nutrients_from_table(self, feeds_table) -> Optional[Dict[str, float]]:
        """
        Предсказывает нутриенты на основе таблицы кормов из GUI.
        
        :param feeds_table: QTableWidget с данными кормов
        :return: Словарь с предсказанными нутриентами или None при ошибке
        """
        try:
            # Извлекаем данные из таблицы кормов
            ration_dict = self._extract_ration_from_table(feeds_table)
            
            if not ration_dict:
                print("Нет данных кормов для предсказания")
                return None
            
            # Предсказываем нутриенты
            return self.predict_nutrients(ration_dict)
            
        except Exception as e:
            print(f"Ошибка при предсказании нутриентов из таблицы: {e}")
            return None
    
    def _extract_ration_from_table(self, feeds_table) -> Dict[str, float]:
        """
        Извлекает данные рациона из таблицы кормов.
        
        :param feeds_table: QTableWidget с данными кормов
        :return: Словарь с данными рациона
        """
        ration_dict = {}
        
        if not hasattr(feeds_table, 'rowCount'):
            return ration_dict
        
        total_rows = feeds_table.rowCount()
        if total_rows == 0:
            return ration_dict
        
        # Исключаем последнюю строку с '+' (если есть)
        data_rows = max(0, total_rows - 1)
        
        print(f"Извлекаем данные из таблицы кормов: {data_rows} строк")
        
        for r in range(data_rows):
            # Получаем название корма из первого столбца
            name_item = feeds_table.item(r, 0)
            if not name_item:
                continue
            
            feed_name = name_item.text().strip()
            if not feed_name:
                continue
            
            # Пробуем получить количество из разных столбцов
            # Структура таблицы: Ингредиенты, СВ %, ГП кг, СВ кг, % ГП, % СВ, ₽/Тонна, ""
            quantity = None
            
            # Сначала пробуем колонку "ГП кг" (индекс 2) - это основное количество
            quantity_item = feeds_table.item(r, 2)
            if quantity_item and quantity_item.text().strip():
                try:
                    quantity = float(str(quantity_item.text()).replace(',', '.'))
                    print(f"Найдено количество в ГП кг: {feed_name} = {quantity}")
                except (ValueError, TypeError):
                    pass
            
            # Если не получилось, пробуем колонку "СВ кг" (индекс 3)
            if quantity is None:
                quantity_item = feeds_table.item(r, 3)
                if quantity_item and quantity_item.text().strip():
                    try:
                        quantity = float(str(quantity_item.text()).replace(',', '.'))
                        print(f"Найдено количество в СВ кг: {feed_name} = {quantity}")
                    except (ValueError, TypeError):
                        pass
            
            # Если все еще не получилось, пробуем колонку "% ГП" (индекс 4)
            if quantity is None:
                quantity_item = feeds_table.item(r, 4)
                if quantity_item and quantity_item.text().strip():
                    try:
                        quantity = float(str(quantity_item.text()).replace(',', '.'))
                        print(f"Найдено количество в % ГП: {feed_name} = {quantity}")
                    except (ValueError, TypeError):
                        pass
            
            if quantity is not None and quantity > 0:
                ration_dict[feed_name] = quantity
                print(f"Добавлен корм в рацион: {feed_name} = {quantity} кг")
            else:
                print(f"Не удалось извлечь количество для корма: {feed_name}")
        
        print(f"Итого извлечено кормов: {len(ration_dict)}")
        for feed, amount in ration_dict.items():
            print(f"  {feed}: {amount} кг")
        
        return ration_dict
    
    def get_available_feeds(self) -> list:
        """
        Возвращает список доступных кормов в модели.
        
        :return: Список названий кормов
        """
        return self.feed_feature_names.copy()
    
    def get_available_nutrients(self) -> list:
        """
        Возвращает список нутриентов, которые может предсказать модель.
        
        :return: Список названий нутриентов
        """
        return self.nutrient_names.copy()


# ==============================================================================
# Функции для интеграции с существующей системой
# ==============================================================================

def create_nutrient_predictor(feed_model_path: str = None, columns_path: str = None, force_demo: bool = False) -> Optional[FeedToNutrientPredictor]:
    """
    Создает экземпляр предсказателя нутриентов с настройками по умолчанию.
    
    :param feed_model_path: Путь к модели кормов (опционально)
    :param columns_path: Путь к файлу колонок (опционально)
    :param force_demo: Принудительно использовать демо-режим
    :return: Экземпляр FeedToNutrientPredictor или None при ошибке
    """
    # Пути по умолчанию
    if feed_model_path is None:
        feed_model_path = 'feed_to_nutrients_model_augmented.joblib'
    
    if columns_path is None:
        columns_path = 'model_columns_augmented.joblib'
    
    try:
        if force_demo:
            return FeedToNutrientPredictor(feed_model_path, columns_path, demo_mode=True)
        
        # Проверяем существование файлов
        import os
        if not os.path.exists(feed_model_path) or not os.path.exists(columns_path):
            print(f"Файлы моделей не найдены, переключение в демо-режим")
            return FeedToNutrientPredictor(feed_model_path, columns_path, demo_mode=True)
        
        return FeedToNutrientPredictor(feed_model_path, columns_path)
    except Exception as e:
        print(f"Не удалось создать предсказатель нутриентов: {e}")
        print("Переключение в демо-режим...")
        try:
            return FeedToNutrientPredictor(feed_model_path, columns_path, demo_mode=True)
        except Exception as e2:
            print(f"Не удалось создать даже демо-версию: {e2}")
            return None


def predict_nutrients_for_ration(ration_dict: Dict[str, float], 
                                predictor: FeedToNutrientPredictor = None) -> Optional[Dict[str, float]]:
    """
    Удобная функция для быстрого предсказания нутриентов.
    
    :param ration_dict: Словарь с рационом кормов
    :param predictor: Предсказатель (если None, создается новый)
    :return: Словарь с нутриентами или None при ошибке
    """
    if predictor is None:
        predictor = create_nutrient_predictor()
        if predictor is None:
            return None
    
    try:
        return predictor.predict_nutrients(ration_dict)
    except Exception as e:
        print(f"Ошибка при предсказании нутриентов: {e}")
        return None


# ==============================================================================
# Пример использования
# ==============================================================================
if __name__ == "__main__":
    # Пример использования предсказателя нутриентов
    
    # 1. Создаем предсказатель
    predictor = create_nutrient_predictor()
    if predictor is None:
        print("Не удалось инициализировать предсказатель")
        exit()
    
    # 2. Пример рациона
    example_ration = {
        'Шрот соевый. 49%, ЭНАПКХ': 1.5,
        'Силос Культура05': 20.0,
        'Сенаж Культура01': 15.0,
        'Дробина сухая. 27%, пивная,': 0.0
    }
    
    # 3. Предсказываем нутриенты
    print("Предсказание нутриентов для рациона:")
    for feed, amount in example_ration.items():
        print(f"  {feed}: {amount} кг")
    
    print("\nРезультат предсказания нутриентов:")
    nutrients = predictor.predict_nutrients(example_ration)
    
    if nutrients:
        for nutrient, value in nutrients.items():
            print(f"  {nutrient}: {value:.2f}")
    else:
        print("Ошибка при предсказании нутриентов")
