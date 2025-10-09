import os
import pandas as pd

def _resolve_path(rel_path: str) -> str:
    """Возвращает путь к файлу сначала относительно текущей рабочей директории,
    затем относительно расположения этого модуля."""
    # 1) cwd
    cwd_path = os.path.join(os.getcwd(), rel_path)
    if os.path.isfile(cwd_path):
        return cwd_path
    # 2) рядом с модулем
    module_dir = os.path.dirname(__file__)
    mod_path = os.path.join(module_dir, rel_path)
    if os.path.isfile(mod_path):
        return mod_path
    # Вернём исходный относительный путь — дальнейший код выбросит понятную ошибку
    return rel_path


def findCorrelationNutAcids(acidName: str, numOfOutputs: int = 3):
    y_path = _resolve_path(os.path.join('dataAcids', 'acids.xlsx'))
    x_path = _resolve_path(os.path.join('dataAcids', 'parseMainRedacted.xlsx'))
    Y = pd.read_excel(y_path, '1')
    X = pd.read_excel(x_path, 'Нутриенты')
    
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

def findCorrelationNutRedFood(nutName: str, numOfOutputs: int = 3):
    xls_path = _resolve_path(os.path.join('dataAcids', 'parseMainRedacted.xlsx'))
    Y = pd.read_excel(xls_path, 'ЕдаРедуцированная')
    X = pd.read_excel(xls_path, 'Нутриенты')
    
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

def findCorrelationNutFood(nutName: str, numOfOutputs: int = 3):
    xls_path = _resolve_path(os.path.join('dataAcids', 'parseMainRedacted.xlsx'))
    Y = pd.read_excel(xls_path, 'Еда_СВКГ')
    X = pd.read_excel(xls_path, 'Нутриенты')
    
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
#print(findCorrelationNutFood('Ca', 3))