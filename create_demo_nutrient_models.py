#!/usr/bin/env python3
"""
Скрипт для создания демонстрационных моделей нутриентов
"""

import os
import pickle
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import PolynomialFeatures
from sklearn.model_selection import train_test_split

def create_demo_nutrient_models():
    """Создаёт демонстрационные модели для нутриентов"""
    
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
        "Белок": (15.0, 25.0),      # 15-25% сырого протеина
        "Жир": (3.0, 6.0),          # 3-6% сырого жира
        "Клетчатка": (18.0, 35.0),  # 18-35% сырой клетчатки
        "Крахмал": (20.0, 40.0),    # 20-40% крахмала
        "Сахар": (2.0, 8.0),        # 2-8% сахара
        "Кальций": (0.6, 1.2),      # 0.6-1.2% кальция
        "Фосфор": (0.3, 0.6),       # 0.3-0.6% фосфора
        "Магний": (0.2, 0.4),       # 0.2-0.4% магния
        "Калий": (1.0, 2.5),        # 1.0-2.5% калия
        "Натрий": (0.1, 0.3),       # 0.1-0.3% натрия
    }
    
    print("Создание демонстрационных моделей нутриентов...")
    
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
    
    print(f"\nВсего создано {len(nutrients)} демонстрационных моделей в папке '{models_dir}'")
    print("Эти модели используют синтетические данные и предназначены только для демонстрации функциональности.")

if __name__ == "__main__":
    create_demo_nutrient_models()
