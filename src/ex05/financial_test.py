#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
from sys import argv, exit
from os import makedirs
import pytest # type: ignore
from typing import Tuple

#----------------------------------------------------------------------------------------------------#
class Parser_BS:
    """Класс для парсинга финансового сайта Yahoo по тикеру и столбцу"""  
    
    def __init__(self, tikers: str, name_tables: str) -> None:
        '''Инициализация объектов класса: тикер и строки'''     
        self.tikers = tikers.upper()
        self.name_tables = name_tables
        
    def parserim(self) -> Tuple[str, ...]:
        url = f'https://finance.yahoo.com/quote/{self.tikers}/financials?p={self.tikers}'
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml',
                'Accept-Language': 'en-US,en;q=0.9',
            }
            response = requests.get(url, headers=headers)

            if response.status_code != 200:
                raise Exception(f'Site returned {response.status_code}')

            soup = BeautifulSoup(response.text, 'html.parser')
            
            target_row = next((row for row in soup.find_all('div', class_='row lv-0 yf-t22klz') 
                            if (title := row.find('div', class_='rowTitle yf-t22klz')) 
                            and title.get('title') == self.name_tables), None)
            
            if not target_row:
                raise Exception('Строка не найдена')

            values = [col.get_text().strip() 
                    for col in target_row.find_all('div', class_=['column yf-t22klz', 'column yf-t22klz alt'])
                    if 'sticky' not in col.get('class', [])]
            
            return (self.name_tables,) + tuple(values[:5])

        except Exception as e:
            print(f'Ошибка: {str(e)}')
            raise

#----------------------------------------------------------------------------------------------------#

def test_parser_returns_tuple():
    """Проверяем, что функция возвращает tuple"""
    parser = Parser_BS('AAPL', 'Total Revenue')
    result = parser.parserim()
    assert isinstance(result, tuple), "Функция должна возвращать tuple"

def test_total_revenue_for_aapl():
    """Проверяем корректность данных для Total Revenue AAPL"""
    parser = Parser_BS('AAPL', 'Total Revenue')
    result = parser.parserim()
    assert len(result) == 6, "Должно быть 6 элементов (название + 5 значений)"
    assert result[0] == 'Total Revenue', "Первый элемент должен быть 'Total Revenue'"
    assert all(val.replace(',', '').isdigit() for val in result[1:]), "Все значения должны быть числами"

def test_invalid_ticker_raises_exception():
    """Проверяем обработку неверного тикера"""
    with pytest.raises(Exception):
        parser = Parser_BS('INVALIDTICKER', 'Total Revenue')
        parser.parserim()

def test_invalid_table_field_raises_exception():
    """Проверяем обработку неверного поля таблицы"""
    with pytest.raises(Exception):
        parser = Parser_BS('AAPL', 'Invalid Field')
        parser.parserim()

#----------------------------------------------------------------------------------------------------#

def main():
    if len(argv) != 3:
        print("Usage: financial_test.py.py <ticker> <table_field>")
        exit()
    try:    
        parser = Parser_BS(argv[1], argv[2].title())
        print(parser.parserim())
    except Exception as e:
        print(f"Error: {e}")
        exit()

if __name__ == "__main__":
    if len(argv) == 1:
        pytest.main([__file__, '-v'])
    else:
        main()