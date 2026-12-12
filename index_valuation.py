"""
Расчёт P/E индекса Московской биржи (IMOEX)
• Берём состав индекса и веса компонентов со Smart-Lab
  https://smart-lab.ru/q/index_stocks/imoex/
• Берём таблицу P/E всех российских компаний
  https://smart-lab.ru/q/shares_fundamental/?field=p_e
• Объединяем по названиям (без учёта регистра/пробелов/символов)
• Считаем индексный P/E как гармоническое среднее с весами
  ( P/E_index = 1 / Σ( w_i / P/E_i ) )
"""

import re
import difflib
import pandas as pd
import requests
from bs4 import BeautifulSoup
from io import StringIO

HEADERS = {'User-Agent': 'Mozilla/5.0'}

# 1. Загрузка таблицы с сайта
def get_table(url: str) -> pd.DataFrame:
    """Загружает первую таблицу с указанного URL."""
    response = requests.get(url.strip(), headers=HEADERS, timeout=20)
    response.raise_for_status()
    html_content = StringIO(response.text)  # Оборачиваем в StringIO
    return pd.read_html(html_content, header=0)[0]

# 2. Очистка названий компаний
def clean_name(name: str) -> str:
    """Приводит название к единому формату: только буквы/цифры, верхний регистр."""
    return re.sub(r'[^А-ЯA-Z0-9]', '', name.upper())

# 3. Обработка данных индекса
def process_index_data(df: pd.DataFrame) -> pd.DataFrame:
    """Извлекает и обрабатывает данные индекса."""
    df = df.iloc[:, [1, 2]]  # Берем названия и веса
    df.columns = ['Название', 'Вес']
    df['Вес'] = df['Вес'].str.replace('%', '').astype(float)
    df['key'] = df['Название'].apply(clean_name)
    return df

# 4. Обработка данных P/E
def process_pe_data(df: pd.DataFrame) -> pd.DataFrame:
    """Извлекает и обрабатывает данные P/E."""
    df = df[['Название', 'P/E']]
    df['P/E'] = pd.to_numeric(
        df['P/E'].str.replace(',', '.').str.replace('−', '-', regex=False),
        errors='coerce'
    )
    df['key'] = df['Название'].apply(clean_name)
    return df

# 5. Сопоставление данных с fuzzy-поиском
def match_companies(idx_df: pd.DataFrame, pe_df: pd.DataFrame) -> pd.DataFrame:
    """Сопоставляет компании с возможностью fuzzy-поиска."""
    merged = idx_df.merge(pe_df[['key', 'P/E']], on='key', how='left')
    
    # Fuzzy-сопоставление
    pe_key_map = dict(zip(pe_df['key'], pe_df['P/E']))
    for i, row in merged[merged['P/E'].isna()].iterrows():
        match = difflib.get_close_matches(row['key'], pe_key_map.keys(), n=1, cutoff=0.3)
        if match:
            merged.at[i, 'P/E'] = pe_key_map[match[0]]
    
    return merged

# Основной процесс
def main():
    # Загрузка данных
    index_url = 'https://smart-lab.ru/q/index_stocks/imoex/ '
    pe_url = 'https://smart-lab.ru/q/shares_fundamental/?field=p_e'
    
    idx_df = process_index_data(get_table(index_url))
    pe_df = process_pe_data(get_table(pe_url))
    
    # Сопоставление
    merged = match_companies(idx_df, pe_df)

    # Визуализация несопоставленных компаний
    unmatched = merged[merged['P/E'].isna()]
    print("Несопоставленные компании:")
    print(unmatched[['Название', 'key']])
    
    # Фильтрация и расчет
    valid = merged[merged['P/E'] > 0].copy()  # Учитываем только положительные P/E
    valid['w_norm'] = valid['Вес'] / valid['Вес'].sum()
    
    pe_index = 1 / (valid['w_norm'] / valid['P/E']).sum()
    
    # Вывод результатов
    print(f"\nРассчитанный P/E индекса IMOEX: {pe_index:.2f}")
    print(f"Использовано компаний с валидным P/E: {len(valid)} из {len(idx_df)}")
    print(merged)

if __name__ == "__main__":
    main()
