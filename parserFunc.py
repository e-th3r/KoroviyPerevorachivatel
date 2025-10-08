"""
Модуль для парсинга PDF файлов с рационами кормов.
"""

import camelot
import pandas as pd
import os
from typing import List, Tuple, Optional


def parse_feeds(file_path: str) -> Tuple[List[str], List[List[str]]]:
    """
    Парсит PDF файл с рационом кормов и возвращает заголовки и данные.
    
    Args:
        file_path: Путь к PDF файлу
        
    Returns:
        Tuple[headers, rows]: Заголовки таблицы и строки данных
    """
    try:
        # Читаем таблицы из PDF
        tables = camelot.read_pdf(file_path, flavor='stream', pages='all')
        
        if not tables:
            raise ValueError("Не найдено таблиц в PDF файле")
        
        # Берем первую таблицу (можно расширить логику для выбора нужной таблицы)
        table = tables[0]
        df = table.df
        
        # Очищаем данные от пустых строк и столбцов
        df = df.dropna(how='all').dropna(axis=1, how='all')
        
        if df.empty:
            raise ValueError("Таблица пуста после очистки")
        
        # Первая строка - заголовки
        headers = df.iloc[0].astype(str).tolist()
        
        # Остальные строки - данные
        rows = []
        for _, row in df.iloc[1:].iterrows():
            row_data = [str(cell) if pd.notna(cell) else "" for cell in row]
            rows.append(row_data)
        
        return headers, rows
        
    except Exception as e:
        raise RuntimeError(f"Ошибка при парсинге PDF файла: {str(e)}")


def parse(file_path: str) -> Tuple[List[str], List[List[str]]]:
    """
    Альтернативное имя функции для совместимости.
    """
    return parse_feeds(file_path)


def load_pdf_tables(file_path: str) -> List[pd.DataFrame]:
    """
    Загружает все таблицы из PDF файла.
    
    Args:
        file_path: Путь к PDF файлу
        
    Returns:
        List[pd.DataFrame]: Список таблиц из PDF
    """
    try:
        tables = camelot.read_pdf(file_path, flavor='stream', pages='all')
        return [table.df for table in tables]
    except Exception as e:
        raise RuntimeError(f"Ошибка при загрузке таблиц из PDF: {str(e)}")


def find_best_table(tables: List[pd.DataFrame]) -> Optional[pd.DataFrame]:
    """
    Находит лучшую таблицу для рациона кормов среди всех таблиц PDF.
    
    Args:
        tables: Список таблиц из PDF
        
    Returns:
        Optional[pd.DataFrame]: Лучшая таблица или None
    """
    if not tables:
        return None
    
    # Ищем таблицу с наибольшим количеством строк и столбцов
    # и содержащую ключевые слова, связанные с кормами
    feed_keywords = ['корм', 'ингредиент', 'название', 'кг', 'тонна', 'сухое вещество', 'св']
    
    best_table = None
    best_score = 0
    
    for table in tables:
        if table.empty:
            continue
            
        # Очищаем таблицу
        clean_table = table.dropna(how='all').dropna(axis=1, how='all')
        
        if clean_table.empty:
            continue
        
        # Подсчитываем очки на основе размера и содержания
        score = len(clean_table) * len(clean_table.columns)
        
        # Добавляем очки за ключевые слова
        table_text = ' '.join(clean_table.astype(str).values.flatten()).lower()
        keyword_score = sum(1 for keyword in feed_keywords if keyword in table_text)
        score += keyword_score * 10
        
        if score > best_score:
            best_score = score
            best_table = clean_table
    
    return best_table
