
import camelot
import xlsxwriter
import os
import pandas as pd

import re

def foodParse(code):
    pattern = r'.*\d{4}\.\d{2}.(\d{2})\.(\d{2})\.\d{1,2}\.\d{2}.*'
    #code = "3637.07.05.02.1.24"

    match = re.search(pattern, code)
    if match:
        culture = match.group(1)  # третья пара: 05
        feedType = match.group(2)  # четвертая пара: 02

        feedTypeDecoded = str()
        if(feedType == '01'):
            feedTypeDecoded = 'Сенаж'
        elif(feedType == '02'):
            feedTypeDecoded = 'Силос'
        elif(feedTypeDecoded == '07'):
            feedTypeDecoded = 'Корнаж'
        else:
            feedTypeDecoded = 'ПрочийКорм'


        return feedTypeDecoded + '_Культура' + culture
    else:
        return code


def processTable(table : pd.DataFrame):

    isFoodTable_s1 = False
    isParamsTable_s1 = False
    isNotFullTable_s1 = False
    isOtherTable_s1 = False

    isFoodTable_s2 = False
    isParamsTable_s2 = False
    isCNCPSTable_s2 = False

    name = str(table.iloc[0,0])

    #print(name)
    if(table.iloc[0,1] != ''):
        isNotFullTable_s1 = True
    else:
        if('Рецепт' in name):
            isFoodTable_s1 = True
        elif('Сводный анализ' in name):
            isParamsTable_s1 = True
        else:
            isOtherTable_s1 = True

    #print('------------------------')
    if(isOtherTable_s1 == True):
        return {'type': 'other', 'table': table}

    if(isNotFullTable_s1 == False):
        table = table.drop(index=0)

    name_unique = str(table.iloc[0,0])
    if('Нутриент' in name_unique):
        isParamsTable_s2 = True
    elif('CNCPS' in name_unique):
        isCNCPSTable_s2 = True
    elif('Ингредиенты' in name_unique):
        isFoodTable_s2 = True

    
    table_headers = table.iloc[0]
    table_new = pd.DataFrame(table.values[1:], columns=table_headers)
    table_new = table_new.loc[:,~table_new.columns.duplicated()].copy()


    if(isFoodTable_s1 or isFoodTable_s2):
        return {'type': 'food', 'table': table_new}
    elif(isParamsTable_s1 or isParamsTable_s2):
        return {'type': 'params', 'table': table_new}
    elif(isCNCPSTable_s2):
        return {'type': 'CNCPS', 'table': table_new}
        
def parseFile(path: str, foodMasterArray: pd.DataFrame, paramsMasterArray: pd.DataFrame, CNCPSMasterArray: pd.DataFrame):
    tables = camelot.read_pdf(path, pages='all')
    print(path)
    for j in tables:
        h = dict()
        d = pd.DataFrame()
        try:
            h = processTable(j.df)
            d = h['table']
        except Exception:
           continue
        if(h['type'] == 'food'):
            tableDan = d.iloc[:,[0,4]] #%ГП
            #tableDan = d.iloc[:,[0,3]] #СВ_КГ

            #print(tableDan.iloc[:,[0]])

            tableDan.iloc[:,0] = tableDan.iloc[:,0].map(foodParse)
            #print(tableDan.iloc[:,[0]])
            #print('--------------------------------------------------')
            tableDan = tableDan.transpose()
            food_headers = tableDan.iloc[0]
            food = pd.DataFrame(tableDan.values[1:], columns=food_headers)
            food.insert(0, 'name', path)
            food = food.loc[:,~food.columns.duplicated()].copy()
            #print(food.head())
            foodMasterArray = pd.concat([foodMasterArray, food], join='outer', ignore_index=False, sort=True )

        elif(h['type'] == 'params'):
            tableDan = d.iloc[:,[0,2]]
            tableDan = tableDan.transpose()
            params_headers = tableDan.iloc[0]
            params = pd.DataFrame(tableDan.values[1:], columns=params_headers)
            params.insert(0, 'name', path)
            params = params.loc[:,~params.columns.duplicated()].copy()
            #print(params.head())
            paramsMasterArray = pd.concat([paramsMasterArray, params], join='outer', ignore_index=False, sort=True )

        elif(h['type'] == 'CNCPS'):
            tableDan = d.iloc[:,[0,2]]
            tableDan = tableDan.transpose()
            params_headers = tableDan.iloc[0]
            params = pd.DataFrame(tableDan.values[1:], columns=params_headers)
            params.insert(0, 'name', path)
            params = params.loc[:,~params.columns.duplicated()].copy()
            #print(params.head())
            CNCPSMasterArray = pd.concat([CNCPSMasterArray, params], join='outer', ignore_index=False, sort=True )
