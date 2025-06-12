#!/usr/bin/env python3
import httpx # type: ignore
from bs4 import BeautifulSoup
from sys import argv, exit
from os import makedirs
import cProfile
import pstats

class Parser_BS:
    """Оптимизированная версия парсера"""
    
    def __init__(self, tikers: str, name_tables: str) -> None:
        self.tikers = tikers.upper()
        self.name_tables = name_tables

    def parserim(self) -> tuple:
        url = f'https://finance.yahoo.com/quote/{self.tikers}/financials?p={self.tikers}'
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml',
                'Accept-Language': 'en-US,en;q=0.9',
            }

            with httpx.Client() as client:
                response = client.get(url, headers=headers, timeout=10.0, follow_redirects=True)

            if response.status_code != 200:
                raise Exception(f'HTTP Status: {response.status_code}')

            if 'text/html' not in response.headers.get('content-type', ''):
                raise Exception("Ответ не содержит HTML")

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
            raise

def main():
    if len(argv) != 3:
        print("Usage: financial_enhanced.py <ticker> <table_field>")
        exit()
    try:
        parser = Parser_BS(argv[1], argv[2].title())
        print(parser.parserim())
    except Exception as e:
        print(f"Error: {e}")
        exit()

if __name__ == "__main__":
    profiler = cProfile.Profile()
    profiler.enable()
    main()
    profiler.disable()
    
    # Save profiling results for HTTP client
    with open('profiling-http.txt', 'w') as f:
        stats = pstats.Stats(profiler, stream=f)
        stats.sort_stats('tottime').print_stats()
    
    # Save profiling sorted by number of calls
    with open('profiling-ncalls.txt', 'w') as f:
        stats = pstats.Stats(profiler, stream=f)
        stats.sort_stats('ncalls').print_stats()
    
    # Save top 5 by cumulative time using pstats
    with open('pstats-cumulative.txt', 'w') as f:
        stats = pstats.Stats(profiler, stream=f)
        stats.sort_stats('cumulative').print_stats(5)