import requests
from bs4 import BeautifulSoup
import numpy as np
from datetime import datetime

global comtic
comtic = {} # Словарь для хранения пар компания-тикер для проведения детального анализа конкретной компании в других алгоритмах

def get_sector_data(i):
    url = f"https://smart-lab.ru/q/shares_fundamental/?sector_id%5B%5D={i}"
    
    try:
        # Загружаем страницу
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        
        # Парсим HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Находим таблицу с данными
        table = soup.find('table', {'class': 'simple-little-table'})
        if not table:
            return None
        
        # Находим заголовки таблицы
        headers = [th.text.strip() for th in table.find('tr').find_all('th')]
        
        # Определяем индексы нужных столбцов
        try:
            company_index = headers.index('Компания') if 'Компания' in headers else 0
            pe_index = headers.index('P/E')
            pb_index = headers.index('P/B')
            ps_index = headers.index('P/S')
        except ValueError:
            return None
        
        # Собираем данные по компаниям
        companies = []
        for row in table.find_all('tr')[1:]:  # пропускаем заголовок
            cols = row.find_all('td')
            if len(cols) > max(company_index, pe_index, pb_index, ps_index):
                company = cols[company_index+1].get_text(strip=True)
                ticker = cols[company_index+2].get_text(strip=True)
                comtic[company] = ticker
                
                try:
                    pe = float(cols[pe_index].text.strip().replace(',', '.').replace(' ', '')) if cols[pe_index].text.strip() else None
                except ValueError:
                    pe = None
                
                try:
                    pb = float(cols[pb_index].text.strip().replace(',', '.').replace(' ', '')) if cols[pb_index].text.strip() else None
                except ValueError:
                    pb = None
                
                ps = float(cols[ps_index].text.replace(',', '.').replace(' ', '')) if (ps_index is not None and 
                                                                len(cols) > ps_index and 
                                                                cols[ps_index].text.strip()) else None
                
                if pe is not None or pb is not None or ps is not None:
                    companies.append({
                        'company': company,
                        'ticker': ticker,
                        'pe': pe,
                        'pb': pb,
                        'ps': ps
                    })
        
        if not companies:
            return None
        
        # Вычисляем среднее P/E
        pe_values = [c['pe'] for c in companies if c['pe'] is not None]
        average_pe = np.mean(pe_values) if pe_values else None

        # Вычисляем среднее P/B
        pb_values = [c['pb'] for c in companies if c['pb'] is not None]
        average_pb = np.mean(pb_values) if pb_values else None
        
        # Сортируем компании по показателям, исключая убыточные компании
        pe_sorted = sorted([c for c in companies if c['pe'] is not None and c['pe'] > 0], key=lambda x: x['pe'])[:5]
        pb_sorted = sorted([c for c in companies if c['pb'] is not None and c['pe'] is not None and c['pe'] > 0 and c['pb'] > 0], key=lambda x: x['pb'])[:5]
        ps_sorted = sorted([c for c in companies if c['ps'] is not None and c['pe'] is not None and c['pe'] > 0 and c['ps'] > 0], key=lambda x: x['ps'])[:5]
        
        return {
            'average_pe': average_pe,
            'average_pb': average_pb,
            'top_pe': pe_sorted,
            'top_pb': pb_sorted,
            'top_ps': ps_sorted
        }
    
    except Exception as e:
        print(f"Произошла ошибка при обработке сектора {i}: {e}")
        return None
    
def bank(): # Отдельная функция для банков, так как у них нет P/S 
    url = f"https://smart-lab.ru/q/shares_fundamental/?sector_id%5B%5D=2"
    
    try:
        # Загружаем страницу
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        
        # Парсим HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Находим таблицу с данными
        table = soup.find('table', {'class': 'simple-little-table'})
        if not table:
            return None
        
        # Находим заголовки таблицы
        headers = [th.text.strip() for th in table.find('tr').find_all('th')]
        
        # Определяем индексы нужных столбцов
        try:
            company_index = headers.index('Компания') if 'Компания' in headers else 0
            pe_index = headers.index('P/E')
            pb_index = headers.index('P/B')
        except ValueError:
            return None
        
        # Собираем данные по компаниям
        companies = []
        for row in table.find_all('tr')[1:]:  # пропускаем заголовок
            cols = row.find_all('td')
            if len(cols) > max(company_index, pe_index, pb_index):
                company = cols[company_index+1].get_text(strip=True)
                ticker = cols[company_index+2].get_text(strip=True)
                comtic[company] = ticker
                
                try:
                    pe = float(cols[pe_index].text.strip().replace(',', '.').replace(' ', '')) if cols[pe_index].text.strip() else None
                except ValueError:
                    pe = None
                
                try:
                    pb = float(cols[pb_index].text.strip().replace(',', '.').replace(' ', '')) if cols[pb_index].text.strip() else None
                except ValueError:
                    pb = None
                
                if pe is not None or pb is not None:
                    companies.append({
                        'company': company,
                        'ticker': ticker,
                        'pe': pe,
                        'pb': pb
                    })
        
        if not companies:
            return None
        
        # Вычисляем среднее P/E
        pe_values = [c['pe'] for c in companies if c['pe'] is not None]
        average_pe = np.mean(pe_values) if pe_values else None

        # Вычисляем среднее P/B
        pb_values = [c['pb'] for c in companies if c['pb'] is not None]
        average_pb = np.mean(pb_values) if pb_values else None
        
        # Сортируем компании по показателям, исключая убыточные компании
        pe_sorted = sorted([c for c in companies if c['pe'] is not None and c['pe'] > 0], key=lambda x: x['pe'])[:5]
        pb_sorted = sorted([c for c in companies if c['pb'] is not None and c['pe'] is not None and c['pe'] > 0 and c['pb'] > 0], key=lambda x: x['pb'])[:5]
        
        return {
            'average_pe': average_pe,
            'average_pb': average_pb,
            'top_pe': pe_sorted,
            'top_pb': pb_sorted,
        }
    
    except Exception as e:
        print(f"Произошла ошибка при обработке сектора {i}: {e}")
        return None

# Обрабатываем все сектора
# Записываем в файл
now = datetime.now()
date = now.strftime("%d.%m.%Y %H:%M:%S")
sector = ["", "Нефтегаз", "Банки", "Чёрная металлургия", "Э/Генерация", "Ритейл", "Телеком", "Транспорт", "Строители", "Машиностроение",
          "Третий эшелон", "Непубличные", "", "Потреб", "Финансы", "High tech", "Медиа", "Химия/Удобрения", "Горнодобывающие", "Электросети",
          "Энергосбыт", "Цветная металлургия", "", "Драг. металлы", "Химия разное", "Интернет", "Агропром/Пищепром", "Промышленность разное",
          "Производство софта", "Фармацевтика"]

with open("sectors.txt", "w", encoding="utf-8") as file:
    file.write(date + "\n")
    file.write("\n")

    for i in range(1, 30):
        sector_data = get_sector_data(i)
        if sector_data:
            if sector_data['average_pe'] is not None:
                file.write(f"{sector[i]}\n") # Название сектора
                file.write(f"Отраслевой P/E: {sector_data['average_pe']:.2f}\n")
                file.write(f"Отраслевой P/B: {sector_data['average_pb']:.2f}\n")

            file.write("Топ-5 компаний с самым низким пложительным P/E:\n")
            for idx, company in enumerate(sector_data['top_pe'], 1):
                file.write(f"{idx}. {company['company']} ({company['ticker']}) - P/E: {company['pe']:.2f}\n")

            file.write("Топ-5 компаний с самым низким пложительным P/B:\n")
            for idx, company in enumerate(sector_data['top_pb'], 1):
                file.write(f"{idx}. {company['company']} ({company['ticker']}) - P/B: {company['pb']:.2f}\n")

            file.write("Топ-5 компаний с самым низким пложительным P/S:\n")
            for idx, company in enumerate(sector_data['top_ps'], 1):
                file.write(f"{idx}. {company['company']} ({company['ticker']}) - P/S: {company['ps']:.2f}\n")
            file.write("\n")

    # Банки
    bank_ = bank()
    if bank_:
        if bank_['average_pe'] is not None:
            file.write(f"Банки\n")
            file.write(f"Отраслевой P/E: {bank_['average_pe']:.2f}\n")
            file.write(f"Отраслевой P/B: {bank_['average_pb']:.2f}\n")

        file.write("Топ-5 компаний с самым низким пложительным P/E:\n")
        for idx, company in enumerate(bank_['top_pe'], 1):
            file.write(f"{idx}. {company['company']} ({company['ticker']}) - P/E: {company['pe']:.2f}\n")

        file.write("Топ-5 компаний с самым низким пложительным P/B:\n")
        for idx, company in enumerate(bank_['top_pb'], 1):
            file.write(f"{idx}. {company['company']} ({company['ticker']}) - P/B: {company['pb']:.2f}\n")
    file.write("----------------------------------------------------------------\n")

# Записываем пары компания-тикер для дальнешего использования в других алгоритмах
with open("company-ticker.txt", "w", encoding="utf-8") as f:
    for com, tic in comtic.items(): f.write(f"{com}: {tic}\n")
