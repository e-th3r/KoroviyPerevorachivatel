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

def findCorrelationNutAcids(acidName: str, numOfOutputs: int=3):
    Y = pd.read_excel('data//acids.xlsx', '1')
    X = pd.read_excel('data//parseMainRedacted.xlsx', 'Нутриенты')
    
    Z = pd.merge(X, Y, on='name', how='outer')
    Z = Z.dropna()
    
    Z = Z.drop(columns=['name'])

    acidNames = Y.columns.to_list()
    acidNames.remove('name')
    
    h = Z.corr()
    res = h[acidName].drop(acidNames)

    resSorted = res.sort_values(ascending=False)
    resTreshPos = resSorted.head(numOfOutputs)
    resSorted = res.sort_values(ascending=True)
    resTreshNeg = resSorted.head(numOfOutputs)

    return {'posCorr': resTreshPos, 'negCorr': resTreshNeg}
    #print(resTreshNeg)
    
#print(findCorrelationNutAcids('Масляная', 5))

def findCorrelationNutRedFood(nutName: str, numOfOutputs: int=3):
    Y = pd.read_excel('data//parseMainRedacted.xlsx', 'ЕдаРедуцированная')
    X = pd.read_excel('data//parseMainRedacted.xlsx', 'Нутриенты')
    
    Z = pd.merge(X, Y, on='name', how='outer')
    Z = Z.drop(columns=['name'])
    print(Z)
    
    acidNames = X.columns.to_list()
    acidNames.remove('name')
    
    h = Z.corr()

    
    res = h[nutName].drop(acidNames)

    resSorted = res.sort_values(ascending=False)
    resTreshPos = resSorted.head(numOfOutputs)
    resSorted = res.sort_values(ascending=True)
    resTreshNeg = resSorted.head(numOfOutputs)

    return {'posCorr': resTreshPos, 'negCorr': resTreshNeg}
    #print(resTreshNeg)

def findCorrelationNutFood(nutName: str, numOfOutputs: int=3):
    Y = pd.read_excel('data//parseMainRedacted.xlsx', 'Еда_СВКГ')
    X = pd.read_excel('data//parseMainRedacted.xlsx', 'Нутриенты')
    
    Z = pd.merge(X, Y, on='name', how='outer')
    Z = Z.drop(columns=['name'])
    print(Z)
    
    acidNames = X.columns.to_list()
    acidNames.remove('name')
    
    h = Z.corr()

    
    res = h[nutName].drop(acidNames)

    resSorted = res.sort_values(ascending=False)
    resTreshPos = resSorted.head(numOfOutputs)
    resSorted = res.sort_values(ascending=True)
    resTreshNeg = resSorted.head(numOfOutputs)

    return {'posCorr': resTreshPos, 'negCorr': resTreshNeg}
    #print(resTreshNeg)
    
#print(findCorrelationNutAcids('Олеиновая', 5))
print(findCorrelationNutFood('Ca', 3))