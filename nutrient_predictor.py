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
    
    def __init__(self, feed_model_path: str, columns_path: str):
        """
        Инициализирует предсказатель нутриентов.
        
        :param feed_model_path: Путь к модели 'корма -> нутриенты' (RandomForest, .joblib)
        :param columns_path: Путь к файлу с именами колонок (.joblib)
        :param demo_mode: Если True, создает демо-версию без загрузки файлов моделей
        """
        print("Инициализация предсказателя нутриентов...")
        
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
            raise
    
    
    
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

    def predict_nutrients_from_excel_report(self, excel_path: str) -> Optional[Dict[str, float]]:
        """
        Извлекает данные нутриентов из сгенерированного Excel отчета.

        :param excel_path: Путь к Excel файлу с отчетом
        :return: Словарь с нутриентами или None при ошибке
        """
        try:
            import pandas as pd
            
            print(f"Чтение нутриентов из Excel отчета: {excel_path}")
            
            # Пытаемся прочитать листы с расчётными показателями/сводным анализом
            sheet_candidates = ['Расчётные показатели', 'Сводный анализ']
            for sheet_name in sheet_candidates:
                try:
                    summary_df = pd.read_excel(excel_path, sheet_name=sheet_name)
                    print(f"✓ Найден лист '{sheet_name}': {summary_df.shape}")
                    return self._extract_nutrients_from_summary_df(summary_df)
                except Exception as e:
                    print(f"Не удалось прочитать лист '{sheet_name}': {e}")
            
            # Пытаемся прочитать лист "Корма" и предсказать нутриенты
            try:
                feeds_df = pd.read_excel(excel_path, sheet_name='Корма')
                print(f"✓ Найден лист 'Корма': {feeds_df.shape}")
                ration_dict = self._extract_ration_from_dataframe(feeds_df)
                if ration_dict:
                    return self.predict_nutrients(ration_dict)
            except Exception as e:
                print(f"Не удалось прочитать лист 'Корма': {e}")
            
            # Если не удалось извлечь данные, возвращаем None
            print("Не удалось извлечь данные нутриентов из Excel отчета")
            return None
            
        except Exception as e:
            print(f"Ошибка при чтении нутриентов из Excel отчета: {e}")
            return None

    def _extract_nutrients_from_summary_df(self, summary_df: pd.DataFrame) -> Dict[str, float]:
        """
        Извлекает значения нутриентов из DataFrame сводного анализа.
        Обеспечивает полное извлечение всех 27 нутриентов, требуемых ml3.py.

        :param summary_df: DataFrame с данными сводного анализа
        :return: Словарь с нутриентами
        """
        nutrients = {}
        
        try:
            # Определяем индексы колонок
            nutrient_col_idx = None
            value_col_idx = None
            
            for col_idx, col_name in enumerate(summary_df.columns):
                col_lower = str(col_name).lower()
                if 'нутриент' in col_lower or 'показатель' in col_lower:
                    nutrient_col_idx = col_idx
                elif 'содержание' in col_lower or 'значение' in col_lower:
                    value_col_idx = col_idx
            
            if nutrient_col_idx is None or value_col_idx is None:
                print("Не удалось определить колонки с нутриентами и значениями")
                return nutrients
            
            print(f"Колонка нутриентов: {nutrient_col_idx}, колонка значений: {value_col_idx}")
            
            # Словарь для маппинга названий нутриентов
            nutrient_mapping = {
                'CHO C uNDF': ['cho c undf', 'undf', 'углеводы undf', 'углеводы c undf', 'cho undf'],
                'Ca': ['ca', 'кальций', 'calcium'],
                'Cl': ['cl', 'хлор', 'chloride'],
                'K': ['k', 'калий', 'potassium'],
                'Mg': ['mg', 'магний', 'magnesium'],
                'Na': ['na', 'натрий', 'sodium'],
                'P': ['p', 'фосфор', 'phosphorus'],
                'S': ['s', 'сера', 'sulfur'],
                'aNDFom': ['andfom', 'ндф', 'нейтрально-детергентная клетчатка', 'ndf', 'нейтрально детергентная клетчатка'],
                'aNDFom фуража': ['andfom фуража', 'ндф фуража', 'forage ndf', 'фураж ndf', 'andfom forage'],
                'peNDF': ['pendf', 'физически эффективная клетчатка', 'pe ndf', 'физически эффективная ndf'],
                'Зола': ['зола', 'ash'],
                'КДК': ['кдк', 'кислотно-детергентная клетчатка', 'adf', 'acid detergent fiber'],
                'Концентрат': ['концентрат', 'concentrate'],
                'Крахмал': ['крахмал', 'starch'],
                'НВУ': ['нву', 'неструктурные углеводы', 'nsc', 'non structural carbohydrates'],
                'НСУ': ['нсу', 'нейтрально-растворимые углеводы', 'neutral soluble carbohydrates'],
                'ОЖК': ['ожк', 'органические кислоты', 'organic acids'],
                'ОЭ': ['оэ', 'обменная энергия', 'energy', 'net energy'],
                'ПНР 3x Уровень 1': ['пнр', 'протеин нерасщепляемый в рубце', 'undegradable protein', 'пнр 3x уровень 1'],
                'Растворимая': ['растворимая', 'soluble'],
                'Растворимая клетчатка': ['растворимая клетчатка', 'soluble fiber'],
                'СЖ': ['сж', 'сырой жир', 'жир', 'crude fat', 'липиды'],
                'СП': ['сп', 'сырой протеин', 'белок', 'crude protein', 'протеин'],
                'Сахар (ВРУ)': ['сахар', 'вру', 'сахар вру', 'sugar', 'сахар вру'],
                'Сол. КП': ['сол. кп', 'растворимый протеин', 'soluble protein'],
                'Фураж': ['фураж', 'forage']
            }
            
            # Извлекаем данные из таблицы
            extracted_nutrients = {}
            for _, row in summary_df.iterrows():
                try:
                    nutrient_name = str(row.iloc[nutrient_col_idx]).strip()
                    value_text = str(row.iloc[value_col_idx]).strip()
                    
                    # Пропускаем пустые значения и прочерки
                    if not nutrient_name or not value_text or value_text in ['—', '-', '']:
                        continue
                    
                    # Преобразуем значение в число
                    try:
                        value = float(str(value_text).replace(',', '.'))
                        extracted_nutrients[nutrient_name] = value
                        print(f"Извлечен нутриент: {nutrient_name} = {value}")
                    except ValueError:
                        continue
                        
                except Exception as e:
                    print(f"Ошибка при обработке строки: {e}")
                    continue
            
            # Сопоставляем извлеченные нутриенты с требуемыми ml3.py
            for ml3_nutrient, possible_names in nutrient_mapping.items():
                found = False
                
                # Прямое совпадение
                if ml3_nutrient in extracted_nutrients:
                    nutrients[ml3_nutrient] = extracted_nutrients[ml3_nutrient]
                    found = True
                    print(f"✓ Прямое совпадение: {ml3_nutrient} = {extracted_nutrients[ml3_nutrient]}")
                    continue
                
                # Поиск по возможным названиям
                for extracted_name, extracted_value in extracted_nutrients.items():
                    extracted_lower = extracted_name.lower()
                    
                    # Проверяем все возможные варианты названий
                    for possible_name in possible_names:
                        if possible_name in extracted_lower:
                            nutrients[ml3_nutrient] = extracted_value
                            found = True
                            print(f"✓ Сопоставлено: {ml3_nutrient} ← {extracted_name} = {extracted_value}")
                            break
                    if found:
                        break
                
                if not found:
                    print(f"⚠ Не найден нутриент: {ml3_nutrient}")
                    # Устанавливаем значение по умолчанию для отсутствующих нутриентов
                    nutrients[ml3_nutrient] = 0.0
            
            print(f"Извлечено {len(nutrients)} нутриентов из сводного анализа")
            print(f"Из них {len([v for v in nutrients.values() if v > 0])} имеют ненулевые значения")
            
        except Exception as e:
            print(f"Ошибка при извлечении нутриентов из DataFrame: {e}")
            import traceback
            traceback.print_exc()
        
        return nutrients

    def _extract_ration_from_dataframe(self, feeds_df: pd.DataFrame) -> Dict[str, float]:
        """
        Извлекает данные рациона из DataFrame кормов.

        :param feeds_df: DataFrame с данными кормов
        :return: Словарь с данными рациона
        """
        ration_dict = {}
        
        try:
            # Определяем колонки с названиями кормов и количествами
            name_col_idx = None
            quantity_col_idx = None
            
            for col_idx, col_name in enumerate(feeds_df.columns):
                col_lower = str(col_name).lower()
                if 'ингредиент' in col_lower or 'название' in col_lower:
                    name_col_idx = col_idx
                elif 'гп кг' in col_lower or 'св кг' in col_lower or '% гп' in col_lower:
                    quantity_col_idx = col_idx
            
            if name_col_idx is None or quantity_col_idx is None:
                print("Не удалось определить колонки с названиями и количествами кормов")
                return ration_dict
            
            print(f"Колонка названий: {name_col_idx}, колонка количеств: {quantity_col_idx}")
            
            # Извлекаем данные
            for _, row in feeds_df.iterrows():
                try:
                    feed_name = str(row.iloc[name_col_idx]).strip()
                    quantity_text = str(row.iloc[quantity_col_idx]).strip()
                    
                    if not feed_name or not quantity_text or quantity_text in ['—', '-', '']:
                        continue
                    
                    try:
                        quantity = float(str(quantity_text).replace(',', '.'))
                        if quantity > 0:
                            ration_dict[feed_name] = quantity
                            print(f"Извлечен корм: {feed_name} = {quantity}")
                    except ValueError:
                        continue
                        
                except Exception as e:
                    print(f"Ошибка при обработке строки корма: {e}")
                    continue
            
            print(f"Извлечено {len(ration_dict)} кормов из DataFrame")
            
        except Exception as e:
            print(f"Ошибка при извлечении рациона из DataFrame: {e}")
        
        return ration_dict
    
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

def create_nutrient_predictor(feed_model_path: str = None, columns_path: str = None) -> Optional[FeedToNutrientPredictor]:
    """
    Создает экземпляр предсказателя нутриентов с настройками по умолчанию.
    
    :param feed_model_path: Путь к модели кормов (опционально)
    :param columns_path: Путь к файлу колонок (опционально)
    :return: Экземпляр FeedToNutrientPredictor или None при ошибке
    """
    # Пути по умолчанию
    if feed_model_path is None:
        feed_model_path = 'feed_to_nutrients_model_augmented.joblib'
    
    if columns_path is None:
        columns_path = 'model_columns_augmented.joblib'
    
    try:
        # Проверяем существование файлов
        import os
        if not os.path.exists(feed_model_path) or not os.path.exists(columns_path):
            raise FileNotFoundError("Отсутствуют файлы модели или колонок для предсказателя нутриентов")
        
        return FeedToNutrientPredictor(feed_model_path, columns_path)
    except Exception as e:
        print(f"Не удалось создать предсказатель нутриентов: {e}")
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
