import pandas as pd
import numpy as np
import joblib
import pickle
import re
from sklearn.preprocessing import PolynomialFeatures

# ==============================================================================
# Класс-обертка для всей системы предсказания
# ==============================================================================
class UnifiedCowPredictor:
    def __init__(self, feed_model_path, columns_path, acid_models_config):
        """
        Инициализирует предсказатель, загружая все необходимые модели и компоненты.

        :param feed_model_path: Путь к модели 'корма -> нутриенты' (RandomForest, .joblib)
        :param columns_path: Путь к файлу с именами колонок (.joblib)
        :param acid_models_config: Словарь конфигурации для моделей кислот.
                                   Пример: {'Олеиновая': 'path/to/model.model', ...}
        """
        print("Инициализация единого предсказателя...")

        # --- 1. Загрузка нашей модели (корма -> нутриенты) ---
        self.feed_to_nutrients_model = joblib.load(feed_model_path)
        columns_data = joblib.load(columns_path)
        self.feed_feature_names = columns_data['features']   # Имена кормов (очищенные)
        self.nutrient_names = columns_data['targets']     # Имена всех нутриентов
        print("  - Модель 'корма -> нутриенты' загружена.")

        # --- 2. Настройка второй ступени (нутриенты -> кислоты) ---

        # Точный список нутриентов, которые ожидает модель коллеги
        self.acid_model_input_features = [
            'CHO C uNDF', 'Ca', 'Cl', 'K', 'Mg', 'Na', 'P', 'S', 'aNDFom', 'aNDFom фуража',
            'peNDF', 'Зола', 'КДК', 'Концентрат', 'Крахмал', 'НВУ', 'НСУ', 'ОЖК', 'ОЭ',
            'ПНР 3x Уровень 1', 'Растворимая', 'Растворимая клетчатка', 'СЖ', 'СП',
            'Сахар (ВРУ)', 'Сол. КП', 'Фураж'
        ]

        # Инициализация трансформатора, который должен быть применен перед предсказанием кислот
        self.poly_transformer = PolynomialFeatures(degree=3)
        print("  - Полиномиальный трансформатор создан.")

        # Загрузка моделей для кислот с помощью pickle
        self.acid_models = {}
        for acid_name, path in acid_models_config.items():
            try:
                with open(path, 'rb') as f:
                    self.acid_models[acid_name] = pickle.load(f)
                print(f"  - Модель для '{acid_name}' успешно загружена.")
            except Exception as e:
                print(f"  - ОШИБКА загрузки модели для '{acid_name}' из файла {path}: {e}")

        print("Инициализация завершена.\n")

    def _sanitize_column_name(self, name):
        """Очищает одно имя колонки для соответствия модели."""
        return re.sub(r'[^a-zA-Z0-9_а-яА-Я]', '_', str(name))

    def predict(self, user_ration_dict):
        """
        Выполняет полное предсказание от рациона до жирных кислот.

        :param user_ration_dict: Словарь {'название корма': количество, ...}
        :return: Tuple (словарь с нутриентами, словарь с кислотами)
        """
        # --- ЭТАП 1: Предсказание нутриентов по рациону ---
        ration_df = pd.DataFrame(columns=self.feed_feature_names)
        ration_df.loc[0] = 0

        for original_name, value in user_ration_dict.items():
            sanitized_name = self._sanitize_column_name(original_name)
            if sanitized_name in ration_df.columns:
                ration_df.loc[0, sanitized_name] = value

        predicted_nutrients_array = self.feed_to_nutrients_model.predict(ration_df)
        predicted_nutrients_df = pd.DataFrame(predicted_nutrients_array, columns=self.nutrient_names)

        # --- ЭТАП 2: Предсказание жирных кислот по нутриентам ---
        # 2.1. Выбираем только те 27 нутриентов, на которых обучалась вторая модель
        # Убедимся, что все нужные колонки есть
        missing_cols = set(self.acid_model_input_features) - set(predicted_nutrients_df.columns)
        if missing_cols:
            print(f"ВНИМАНИЕ: Не удалось предсказать следующие нутриенты, необходимые для моделей кислот: {missing_cols}")
            # Заполняем недостающие нули, чтобы избежать ошибки
            for col in missing_cols:
                predicted_nutrients_df[col] = 0

        nutrients_for_acid_model = predicted_nutrients_df[self.acid_model_input_features]

        # 2.2. Применяем ТОЧНО ТАКУЮ ЖЕ полиномиальную трансформацию
        poly_features = self.poly_transformer.fit_transform(nutrients_for_acid_model)

        # 2.3. Предсказываем значение для каждой кислоты
        final_acid_predictions = {}
        for acid_name, model in self.acid_models.items():
            acid_value = model.predict(poly_features)[0]
            final_acid_predictions[acid_name] = acid_value

        return predicted_nutrients_df.iloc[0].to_dict(), final_acid_predictions

    def get_recommendations(self, base_ration_dict, feed_to_adjust, amounts_to_try):
        """
        Генерирует рекомендации путем симуляции изменений в рационе.

        :param base_ration_dict: Исходный рацион пользователя.
        :param feed_to_adjust: Название корма, который будем менять.
        :param amounts_to_try: Список количеств для этого корма (например, [1, 1.5, 2]).
        :return: DataFrame с результатами симуляций.
        """
        results = []

        print(f"\n--- Генерация рекомендаций для '{feed_to_adjust}' ---")

        for amount in amounts_to_try:
            # Создаем копию рациона и изменяем ее
            modified_ration = base_ration_dict.copy()
            modified_ration[feed_to_adjust] = amount

            # Получаем предсказание для измененного рациона
            _, acids = self.predict(modified_ration)

            # Сохраняем результат
            result_row = {'Изменение': f"{feed_to_adjust}: {amount} кг"}
            result_row.update(acids)
            results.append(result_row)

        return pd.DataFrame(results)


# ==============================================================================
# Функция для совместимости с существующим кодом
# ==============================================================================
def processAcid(data, acidName: str):
    """
    Функция-обертка для совместимости с существующим кодом.
    Принимает данные в том же формате, что и старая функция ml3.processAcid.
    """
    # Создаем экземпляр предсказателя с конфигурацией по умолчанию
    try:
        # Конфигурация путей к моделям
        FEED_MODEL_PATH = 'feed_to_nutrients_model.joblib'
        COLUMNS_PATH = 'model_columns.joblib'
        
        ACID_MODELS_CONFIG = {
            'Масляная': 'modelsNew/Масляная.model',
            'Каприновая': 'modelsNew/Каприновая.model',
            'Каприловая': 'modelsNew/Каприловая.model',
            'Деценовая': 'modelsNew/Деценовая.model',
            'Лауриновая': 'modelsNew/Лауриновая.model',
            'Миристолеиновая': 'modelsNew/Миристолеиновая.model',
            'Пальмитиновая': 'modelsNew/Пальмитиновая.model',
            'Пальмитолеиновая': 'modelsNew/Пальмитолеиновая.model',
            'Стеариновая': 'modelsNew/Стеариновая.model',
            'Олеиновая': 'modelsNew/Олеиновая.model',
            'Линолевая': 'modelsNew/Линолевая.model',
            'Линоленовая': 'modelsNew/Линоленовая.model',
            'Арахиновая': 'modelsNew/Арахиновая.model',
            'Миристиновая': 'modelsNew/Миристиновая.model',
        }
        
        # Создаем глобальный экземпляр предсказателя (кэшируем для производительности)
        if not hasattr(processAcid, '_predictor'):
            processAcid._predictor = UnifiedCowPredictor(FEED_MODEL_PATH, COLUMNS_PATH, ACID_MODELS_CONFIG)
        
        predictor = processAcid._predictor
        
        # Преобразуем данные в формат, ожидаемый новым предсказателем
        # data должен быть DataFrame с 27 признаками
        if isinstance(data, pd.DataFrame):
            # Если это уже DataFrame, используем его как есть
            ration_dict = {}
            for i, col in enumerate(data.columns):
                ration_dict[col] = data.iloc[0, i] if len(data) > 0 else 0
        else:
            # Если это массив, создаем словарь с именами признаков
            ration_dict = {}
            for i, value in enumerate(data.ravel() if hasattr(data, 'ravel') else data):
                ration_dict[f'f{i}'] = value
        
        # Получаем предсказание
        _, acids = predictor.predict(ration_dict)
        
        # Возвращаем предсказание для запрошенной кислоты
        if acidName in acids:
            return np.array([acids[acidName]])
        else:
            # Если кислота не найдена, возвращаем 0
            print(f"ВНИМАНИЕ: Кислота '{acidName}' не найдена в предсказаниях")
            return np.array([0.0])
            
    except Exception as e:
        print(f"ОШИБКА в processAcid: {e}")
        # Возвращаем нулевое значение в случае ошибки
        return np.array([0.0])
