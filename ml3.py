from sklearn.preprocessing import PolynomialFeatures
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error
import pickle
import pandas as pd
import numpy as np
import os

def processAcid(data, acidName: str):

    print(data)
    data = data[['CHO C uNDF', 'Ca', 'Cl', 'K', 'Mg', 'Na', 'P', 'S', 'aNDFom', 'aNDFom фуража', 'peNDF', 'Зола', 'КДК', 'Концентрат', 'Крахмал', 'НВУ', 'НСУ', 'ОЖК', 'ОЭ', 'ПНР 3x Уровень 1', 'Растворимая', 'Растворимая клетчатка', 'СЖ', 'СП', 'Сахар (ВРУ)', 'Сол. КП', 'Фураж']]
    

    # Абсолютный путь к каталогу моделей
    base_dir = os.path.dirname(__file__)
    name_variants = list({
        acidName,
        acidName.replace(':', '_'),
        acidName.replace('_', ':'),
        acidName.replace(':', ''),
    })
    exts = ['.model']
    dirs = [
        os.path.join(base_dir, 'modelsNew'),
        os.path.join(base_dir, 'models'),
        base_dir,
    ]
    candidates = []
    for d in dirs:
        for n in name_variants:
            for ext in exts:
                candidates.append(os.path.join(d, f'{n}{ext}'))
    model_path = next((p for p in candidates if os.path.isfile(p)), None)
    if model_path is None:
        raise FileNotFoundError(f'Model not found for {acidName}. Tried: ' + '; '.join(candidates[:6]) + (' ...' if len(candidates) > 6 else ''))
    with open(model_path, 'rb') as file:
        loaded_model = pickle.load(file)

    base_dir = os.path.dirname(__file__)
    name_variants = list({
        acidName,
        acidName.replace(':', '_'),
        acidName.replace('_', ':'),
        acidName.replace(':', ''),
    })
    exts = ['.pf']
    dirs = [
        os.path.join(base_dir, 'modelsNew'),
        os.path.join(base_dir, 'models'),
        base_dir,
    ]
    candidates = []
    for d in dirs:
        for n in name_variants:
            for ext in exts:
                candidates.append(os.path.join(d, f'{n}{ext}'))
    model_path = next((p for p in candidates if os.path.isfile(p)), None)
    if model_path is None:
        raise FileNotFoundError(f'Model not found for {acidName}. Tried: ' + '; '.join(candidates[:6]) + (' ...' if len(candidates) > 6 else ''))
    with open(model_path, 'rb') as file:
        pf = pickle.load(file)


    #pf = PolynomialFeatures(degree=3)
    pfNew = pf.transform(data)

    Y_pred = loaded_model.predict(pfNew)

    print(Y_pred)
    return Y_pred