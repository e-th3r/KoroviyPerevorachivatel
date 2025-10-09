#!/usr/bin/env python3
"""
Скрипт для создания моделей нутриентов для ml3.py
"""

import os
import pickle
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import PolynomialFeatures
from sklearn.model_selection import train_test_split

def create_nutrient_models():
    """Создаёт модели для всех нутриентов"""
    
    # Создаём папку для моделей нутриентов
    models_dir = "modelsNutrients"
    os.makedirs(models_dir, exist_ok=True)
    
    # Генерируем синтетические данные для обучения
    np.random.seed(42)
    n_samples = 1000
    n_features = 27  # Базовые признаки (как в оригинальных моделях)
    
    # Создаём случайные признаки
    X = np.random.rand(n_samples, n_features)
    
    # Создаём полиномиальные признаки (как в оригинальных моделях)
    pf = PolynomialFeatures(degree=3)
    X_poly = pf.fit_transform(X)
    
    # Список нутриентов с их типичными диапазонами значений
    nutrients = {
        "CHO": (40.0, 70.0),           # Углеводы
        "C": (35.0, 50.0),             # Углерод
        "uNDF": (15.0, 35.0),          # Нерастворимая нейтрально-детергентная клетчатка
        "Ca": (0.5, 1.5),              # Кальций
        "Cl": (0.1, 0.8),              # Хлор
        "K": (1.0, 3.0),               # Калий
        "Mg": (0.2, 0.6),              # Магний
        "Na": (0.05, 0.3),             # Натрий
        "P": (0.3, 0.8),               # Фосфор
        "S": (0.1, 0.4),               # Сера
        "aNDFom": (20.0, 40.0),        # Нейтрально-детергентная клетчатка без золы
        "aNDFOm фураж": (25.0, 45.0),  # aNDFOm фураж
        "peNDF": (15.0, 30.0),         # Физически эффективная нейтрально-детергентная клетчатка
        "Зола": (5.0, 12.0),           # Зола
        "КДК": (15.0, 30.0),           # Кислотно-детергентная клетчатка
        "Концентрат": (20.0, 60.0),    # Концентрат
        "Крахмал": (15.0, 35.0),       # Крахмал
        "НВУ": (10.0, 25.0),           # Нерастворимые в воде углеводы
        "НСУ": (8.0, 20.0),            # Нерастворимые углеводы
        "ОЖК": (2.0, 8.0),             # Органические жирные кислоты
        "ОЭ": (3.0, 4.5),              # Органическая энергия
        "ПНР 3x Уровень 1": (12.0, 25.0), # ПНР 3x Уровень 1
        "Растворимая": (15.0, 35.0),   # Растворимая фракция
        "Растворимая клетчатка": (8.0, 20.0), # Растворимая клетчатка
        "СЖ": (2.0, 6.0),              # Сырой жир
        "СП": (12.0, 25.0),            # Сырой протеин
        "Сахар (ВРУ)": (3.0, 12.0),    # Сахар (водорастворимые углеводы)
        "Сол. КП": (5.0, 15.0),        # Соломистый корм
        "Фураж": (30.0, 70.0),         # Фураж
    }
    
    print("Создание моделей нутриентов...")
    
    for nutrient_name, (min_val, max_val) in nutrients.items():
        print(f"  Создание модели для {nutrient_name}...")
        
        # Генерируем целевые значения на основе полиномиальных признаков
        # с добавлением шума для реалистичности
        coefficients = np.random.randn(X_poly.shape[1]) * 0.1
        y = X_poly @ coefficients + np.random.normal(0, 0.1, n_samples)
        
        # Нормализуем значения в заданный диапазон
        y_min, y_max = y.min(), y.max()
        y = (y - y_min) / (y_max - y_min) * (max_val - min_val) + min_val
        
        # Ограничиваем значения разумными пределами
        y = np.clip(y, min_val * 0.5, max_val * 1.5)
        
        # Разделяем на обучающую и тестовую выборки
        X_train, X_test, y_train, y_test = train_test_split(
            X_poly, y, test_size=0.2, random_state=42
        )
        
        # Создаём и обучаем модель
        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        model.fit(X_train, y_train)
        
        # Оцениваем качество модели
        train_score = model.score(X_train, y_train)
        test_score = model.score(X_test, y_test)
        
        print(f"    R² на обучающей выборке: {train_score:.3f}")
        print(f"    R² на тестовой выборке: {test_score:.3f}")
        
        # Сохраняем модель
        model_path = os.path.join(models_dir, f"{nutrient_name}.model")
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
        
        print(f"    Модель сохранена: {model_path}")
    
    print(f"\nВсего создано {len(nutrients)} моделей нутриентов в папке '{models_dir}'")
    print("Эти модели используют синтетические данные и предназначены для демонстрации функциональности.")

if __name__ == "__main__":
    create_nutrient_models()
