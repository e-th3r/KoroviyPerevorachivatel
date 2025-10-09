
import camelot
import xlsxwriter
import os
import pandas as pd
import subprocess
import tempfile
import sys
from pathlib import Path

import re

def convert_pdf_to_excel(pdf_path: str) -> str:
    """
    Конвертирует PDF файл в Excel формат и возвращает путь к созданному Excel файлу.
    
    Args:
        pdf_path: Путь к PDF файлу
        
    Returns:
        str: Путь к созданному Excel файлу
        
    Raises:
        Exception: Если конвертация не удалась
    """
    try:
        # Создаем временную директорию для Excel файла
        temp_dir = tempfile.mkdtemp()
        pdf_file = Path(pdf_path)
        excel_path = os.path.join(temp_dir, f"{pdf_file.stem}_converted.xlsx")
        
        # Читаем таблицы из PDF
        tables = camelot.read_pdf(pdf_path, pages='all')
        
        if not tables:
            raise Exception("Не удалось извлечь таблицы из PDF файла")
        
        # Создаем Excel файл с несколькими листами
        with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
            for i, table in enumerate(tables):
                # Определяем тип таблицы
                table_info = processTable(table.df)
                sheet_name = f"Лист_{i+1}_{table_info['type']}"
                
                # Записываем таблицу в Excel
                table_info['table'].to_excel(writer, sheet_name=sheet_name, index=False)
        
        return excel_path
        
    except Exception as e:
        raise Exception(f"Ошибка конвертации PDF в Excel: {str(e)}")

def open_excel_file(excel_path: str):
    """
    Открывает Excel файл в системном приложении по умолчанию.
    
    Args:
        excel_path: Путь к Excel файлу
    """
    try:
        if os.name == 'nt':  # Windows
            os.startfile(excel_path)
        elif os.name == 'posix':  # macOS и Linux
            subprocess.run(['open', excel_path] if sys.platform == 'darwin' else ['xdg-open', excel_path])
    except Exception as e:
        print(f"Не удалось открыть Excel файл: {e}")

'''Преобразует коды кормов Эконивы в читаемый человеком вид'''
def foodParse(code):
    pattern = r'.*\d{4}\.\d{2}.(\d{2})\.(\d{2})\.\d{1,2}\.\d{2}.*'
    #code = "3637.07.05.02.1.24"

    '''Парсинг с помощью регулярных выражений'''
    match = re.search(pattern, code)
    if match:
        '''Выносим данные культуры и типа корма с кодировки'''
        culture = match.group(1)  # третья пара: 05
        feedType = match.group(2)  # четвертая пара: 02

        '''Коды из файла с расшифровкой кормов'''
        feedTypeDecoded = str()
        if(feedType == '01'):
            feedTypeDecoded = 'Сенаж'
        elif(feedType == '02'):
            feedTypeDecoded = 'Силос'
        elif(feedTypeDecoded == '07'):
            feedTypeDecoded = 'Корнаж'
        else:
            feedTypeDecoded = 'ПрочийКорм'

        '''Вывод обработанного значения'''
        return feedTypeDecoded + '_Культура' + culture
    else:
        '''Если код не найден, вернём обычный код'''
        return code


def processTable(table : pd.DataFrame):

    '''Первый шаг в анализе типа таблицы'''
    isFoodTable_s1 = False
    isParamsTable_s1 = False
    isNotFullTable_s1 = False
    isOtherTable_s1 = False

    '''Второй шаг в анализе типа таблицы'''
    isFoodTable_s2 = False
    isParamsTable_s2 = False
    isCNCPSTable_s2 = False

    name = str(table.iloc[0,0])

    '''Парсим данные из таблицы'''
    if(table.iloc[0,1] != ''):
        isNotFullTable_s1 = True
    else:
        if('Рецепт' in name):
            isFoodTable_s1 = True
        elif('Сводный анализ' in name):
            isParamsTable_s1 = True
        else:
            isOtherTable_s1 = True

    '''Вывод таблицы, если она не кормовая/CNCPS/Сводного анализа'''
    if(isOtherTable_s1 == True):
        return {'type': 'other', 'table': table}

    if(isNotFullTable_s1 == False):
        table = table.drop(index=0)

    '''Шаг 2 анализа таблиц'''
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

    '''Вывод таблиц по типам'''
    if(isFoodTable_s1 or isFoodTable_s2):
        return {'type': 'food', 'table': table_new}
    elif(isParamsTable_s1 or isParamsTable_s2):
        return {'type': 'params', 'table': table_new}
    elif(isCNCPSTable_s2):
        return {'type': 'CNCPS', 'table': table_new}
        
'''Парсит файлы со сводным анализом, кормамии и CNCPS(если есть)'''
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

def analyze_pdf_structure(path: str) -> dict:
    """
    Анализирует структуру PDF файла и возвращает информацию о таблицах и их колонках.
    
    Args:
        path: Путь к PDF файлу
        
    Returns:
        dict: Словарь с информацией о структуре таблиц
    """
    try:
        tables = camelot.read_pdf(path, pages='all')
        structure = {
            'food_tables': [],
            'params_tables': [],
            'cncps_tables': [],
            'other_tables': []
        }
        
        for i, table in enumerate(tables):
            try:
                table_info = processTable(table.df)
                table_data = {
                    'index': i,
                    'page': table.page,
                    'type': table_info['type'],
                    'headers': list(table_info['table'].columns) if not table_info['table'].empty else [],
                    'shape': table_info['table'].shape,
                    'sample_data': table_info['table'].head(3).to_dict('records') if not table_info['table'].empty else []
                }
                
                if table_info['type'] == 'food':
                    structure['food_tables'].append(table_data)
                elif table_info['type'] == 'params':
                    structure['params_tables'].append(table_data)
                elif table_info['type'] == 'CNCPS':
                    structure['cncps_tables'].append(table_data)
                else:
                    structure['other_tables'].append(table_data)
                    
            except Exception as e:
                print(f"Ошибка при анализе таблицы {i}: {e}")
                continue
                
        return structure
        
    except Exception as e:
        print(f"Ошибка при анализе структуры PDF: {e}")
        return {'error': str(e)}

def parseFileWithExcelConversion(path: str, foodMasterArray: pd.DataFrame, paramsMasterArray: pd.DataFrame, CNCPSMasterArray: pd.DataFrame):
    """
    Парсит PDF файл с автоматической конвертацией в Excel и возвращает путь к Excel файлу.
    
    Args:
        path: Путь к PDF файлу
        foodMasterArray: DataFrame для кормовых данных
        paramsMasterArray: DataFrame для параметров
        CNCPSMasterArray: DataFrame для CNCPS данных
        
    Returns:
        tuple: (foodMasterArray, paramsMasterArray, CNCPSMasterArray, excel_path)
    """
    try:
        # Сначала конвертируем PDF в Excel
        excel_path = convert_pdf_to_excel(path)
        print(f"PDF успешно конвертирован в Excel: {excel_path}")
        
        # Затем парсим данные из PDF (как раньше)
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
        
        return foodMasterArray, paramsMasterArray, CNCPSMasterArray, excel_path
        
    except Exception as e:
        print(f"Ошибка при парсинге с конвертацией: {e}")
        # Возвращаем исходные данные и None для excel_path
        return foodMasterArray, paramsMasterArray, CNCPSMasterArray, None

def parseFileWithOriginalStructure(path: str) -> dict:
    """
    Парсит PDF файл с сохранением оригинальной структуры колонок.
    
    Args:
        path: Путь к PDF файлу
        
    Returns:
        dict: Словарь с данными таблиц и их структурой
    """
    try:
        # Анализируем структуру PDF
        structure = analyze_pdf_structure(path)
        
        # Читаем таблицы
        tables = camelot.read_pdf(path, pages='all')
        
        result = {
            'food_data': None,
            'params_data': None,
            'cncps_data': None,
            'structure': structure,
            'excel_path': None
        }
        
        # Конвертируем в Excel
        try:
            excel_path = convert_pdf_to_excel(path)
            result['excel_path'] = excel_path
            print(f"PDF успешно конвертирован в Excel: {excel_path}")
        except Exception as e:
            print(f"Ошибка конвертации в Excel: {e}")
        
        # Парсим данные с сохранением оригинальной структуры
        for i, table in enumerate(tables):
            try:
                table_info = processTable(table.df)
                table_data = table_info['table']
                
                if table_info['type'] == 'food' and result['food_data'] is None:
                    # Сохраняем оригинальные колонки для кормов
                    result['food_data'] = {
                        'headers': list(table_data.columns),
                        'data': table_data.to_dict('records'),
                        'table_index': i,
                        'page': table.page
                    }
                    
                elif table_info['type'] == 'params' and result['params_data'] is None:
                    # Сохраняем оригинальные колонки для сводного анализа
                    result['params_data'] = {
                        'headers': list(table_data.columns),
                        'data': table_data.to_dict('records'),
                        'table_index': i,
                        'page': table.page
                    }
                    
                elif table_info['type'] == 'CNCPS' and result['cncps_data'] is None:
                    # Сохраняем оригинальные колонки для CNCPS
                    result['cncps_data'] = {
                        'headers': list(table_data.columns),
                        'data': table_data.to_dict('records'),
                        'table_index': i,
                        'page': table.page
                    }
                    
            except Exception as e:
                print(f"Ошибка при обработке таблицы {i}: {e}")
                continue
                
        return result
        
    except Exception as e:
        print(f"Ошибка при парсинге с оригинальной структурой: {e}")
        return {'error': str(e)}