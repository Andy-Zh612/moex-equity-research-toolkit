import requests
from bs4 import BeautifulSoup
import re
import pandas as pd
import difflib

# Открываем файл в режиме чтения с кодировкой UTF-8
with open("company-ticker.txt", 'r', encoding='utf-8') as file:
    # Читаем всё содержимое файла в переменную content
    content = file.read()

list = re.split(r':|\n', content)  # Разбиваем по : и \n 

# Удаляем пустые элементы: Начало
list = [x for x in list if x != '']
# Удаляем пустые элементы: Конец

# Исправляем ошибки при делении файла по ":" и \n: Начало
tickers = []
i = 0
while i < len(list):
    if list[i] == 'Русагро (old' and i + 1 < len(list):
        tickers.append(list[i] + list[i+1])
        i += 2  # Пропускаем следующий элемент, так как он уже объединён
    else:
        tickers.append(list[i].strip())
        i += 1
# Исправляем ошибки при делении файла по ":" и \n: Конец

# Создаём отдельный список для компаний: Начало
company = []
for i in range(0, len(tickers), 2): company.append(tickers[i])
# Создаём отдельный список для компаний: Конец

# Удаляем из списка tickers названия компаний из списка company, тем самым получая список с тикерами: Начало
for x in tickers:
    if x in company: tickers.remove(x)
# Удаляем из списка tickers названия компаний из списка company, тем самым получая список с тикерами: Конец

# Создаём словарь с парами компания-тикер: Начало
comtic = {}
for i in range(len(company)): # len(company) == len(tickers)
    comtic[company[i]] = tickers[i]
# Создаём словарь с парами компания-тикер: Конец

# Запрашиваем у пользователя название или тикер компании для поиска: Начало
title = input("Введите название или тикер компании: ").strip()
# Запрашиваем у пользователя название или тикер компании для поиска: Конец

# Находим наиболее подходящее совпадение в двух списках: Начало
# Заводим флаг, чтобы отследить, что было обнаружено: название или тикер
fl = False # Нашли по названию
# Ищем совпадения по названиям
matches = difflib.get_close_matches(title, company, n=4, cutoff=0.45) # cutoff=0.45 - минимальный порог схожести (45%)
# Если совпадений не найдено, ищем по тикерам
if not matches: 
    fl = True # Нашли по тикеру
    title = title.upper() # "Повышаем" регистр, так как все тикеры пишутся заглавными буквами
    matches = difflib.get_close_matches(title, tickers, n=4, cutoff=0.75) # cutoff=0.75 - минимальный порог схожести (75%)
# Если совпадений не найдено, выводим ошибку
if not matches: 
    print(f"К сожалению, запрашиваемая компания не обнаружена")
    fl = None # Ничего не нашли
else: 
    # Проверяем, нужную ли компанию нашла программа: Начало
    print(f"Возможно, Вы имели ввиду {matches[0]}")
    print("Найдена нужная компания?")
    print("0 - да; 1 - нет")
    answer = input("Введите ответ: ")
    if answer == "0": 
        data = matches[0]
        print("Отлично! Получаю информацию о компании...")
    elif answer == "1": 
        print(f"Возможно, Вы имели ввиду {matches[1]}")
        print("Найдена нужная компания?")
        print("0 - да; 1 - нет")
        answer = input("Введите ответ: ")
        if answer == "0": 
            data = matches[1]
            print("Отлично! Получаю информацию о компании...")
        elif answer == "1": 
            print(f"Возможно, Вы имели ввиду {matches[2]}")
            print("Найдена нужная компания?")
            print("0 - да; 1 - нет")
            answer = input("Введите ответ: ")
            if answer == "0": 
                data = matches[2]
                print("Отлично! Получаю информацию о компании...")
            elif answer == "1": 
                print(f"Возможно, Вы имели ввиду {matches[3]}")
                print("Найдена нужная компания?")
                print("0 - да; 1 - нет")
                answer = input("Введите ответ: ")
                if answer == "0": 
                    data = matches[3]
                    print("Отлично! Получаю информацию о компании...")
                elif answer == "1": 
                    fl = None # Ничего не нашли
                    print(f"К сожалению, запрашиваемая компания не обнаружена")
                    print(f"Попробуйте поиск по тикеру")
    # Проверяем, нужную ли компанию нашла программа: Конец
# Находим наиболее подходящее совпадение в двух списках: Конец

# Сбор данных: Начало
# Проверяем флаг и получаем тикер: Начало
if fl == False:
    ticker = comtic[data]
elif fl == True:
    ticker = data
else:
    ticker = None
# Проверяем флаг и получаем тикер: Конец

# Парсим данные с сайта: Начало
if ticker is not None:
    # URL страницы с таблицей
    url = f'https://smart-lab.ru/q/{ticker}/f/y/'

    # Заголовки для имитации браузера
    headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    # Получаем HTML-страницу
    response = requests.get(url, headers=headers, timeout=20)
    response.encoding = 'utf-8'  # Устанавливаем правильную кодировку
    
    # Парсим HTML с помощью BeautifulSoup
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Находим таблицу 
    table = soup.find('table', {'class': 'simple-little-table'}) 
    
    # Если таблица найдена, преобразуем её в DataFrame и сохраняем в Excel
    if table:
        # Читаем таблицу в DataFrame
        df = pd.read_html(str(table))[0]

        # Убираем неровности
        df = df.replace('\?', '', regex=True)
        df = df.apply(lambda x: x.str.replace(r'(?i)smart-lab.ru', '', regex=True))
        df = df.replace('Годовые, руб. Год, изм% Квартальные, руб. Кв, изм% МСФО РСБУ US GAAP', '', regex=True)
        df = df.apply(lambda x: x.str.replace(r'(?i)структура и состав акционеров', '', regex=True))
        df = df.drop([0, 1])
        df = df.drop([3, 4, 5, 6, 7])
        df = df.drop(df.columns[[8, 10]], axis=1)
        df = df.drop(df.columns[-1], axis=1)  # удалит последний столбец
        
        # Сохраняем в Excel файл
        excel_filename = f'{ticker}.xlsx'
        df.to_excel(excel_filename, index=False, engine='openpyxl')
        
        print(f"Таблица успешно сохранена в файл '{excel_filename}'")
    else:
        print("Не удалось найти таблицу на странице")
# Парсим данные с сайта: Конец
# Сбор данных: Конец
