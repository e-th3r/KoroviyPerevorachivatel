from sklearn.preprocessing import PolynomialFeatures
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import pickle



Y = pd.read_excel('Сводная информация по ЖКС_с рационами.xlsx', '1')
X = pd.read_excel('parseMainRedacted.xlsx', 'Нутриенты')
#X = pd.read_excel('parseMain.xlsx', 'Еда_СВКГ')


Z = pd.merge(X, Y, on='name', how='outer')
Z = Z.dropna()
#print(Z.dropna().head())

#Z = pd.concat(, join='outer', ignore_index=True, sort=True)
#Z = Z.drop(columns='name')

acidName = 'Масляная'

B = Z[acidName]
A = Z[['CHO C uNDF', 'Ca', 'Cl', 'K', 'Mg', 'Na', 'P', 'S', 'aNDFom', 'aNDFom фуража', 'peNDF', 'Зола', 'КДК', 'Концентрат', 'Крахмал', 'НВУ', 'НСУ', 'ОЖК', 'ОЭ', 'ПНР 3x Уровень 1', 'Растворимая', 'Растворимая клетчатка', 'СЖ', 'СП', 'Сахар (ВРУ)', 'Сол. КП', 'Фураж']]
#print(A.head())

pf = PolynomialFeatures(degree=3)
X_train, X_test, Y_train, Y_test = train_test_split(A.to_numpy(), B.to_numpy(), test_size=0.2, random_state=300)
X_train_pf = pf.fit_transform(X_train)
X_test_pf = pf.transform(X_test)


with open('models/' + acidName+'.model', 'rb') as file:
    loaded_model = pickle.load(file)

loaded_model = loaded_model
Y_pred = loaded_model.predict(X_test_pf)
    
a = mean_squared_error(Y_test, Y_pred)
g = mean_absolute_error(Y_test, Y_pred)
    
print(a**0.5)