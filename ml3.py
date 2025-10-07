from sklearn.preprocessing import PolynomialFeatures
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error
import pickle
import pandas as pd
import numpy as np

def processAcid(data, acidName: str):
    acidName = 'Масляная'

    pf = PolynomialFeatures(degree=3)
    pfNew = pf.fit_transform(data)

    with open('modelsNew/' + acidName+'.model', 'rb') as file:
        loaded_model = pickle.load(file)

    loaded_model = loaded_model
    Y_pred = loaded_model.predict(pfNew)

    return Y_pred