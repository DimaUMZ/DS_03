#!/usr/bin/env python3
import logging
import requests
from bs4 import BeautifulSoup
from sys import argv, exit
from os import makedirs
from time import sleep

#----------------------------------------------------------------------------------------------------#
class Parser_BS:
    """Класс для парсинга финансового сайта яхо по тикеру и столбцу"""  
    
    def __init__(self, tikers:str, name_tables:str) -> None:
        '''инициализация обьектов класса тикер и таблицы'''     
        self.tikers = tikers.upper()
        self.name_tables = name_tables
        logging.info(f"УСПЕХ! инициализация обьектов класса в атрибуты прошла успешна")

#----------------------------------------------------------------------------------------------------#  
    @staticmethod    
    def logi() -> None:
        '''создаем папку если ее нет и настраиваем параметры логирования в файл'''
        makedirs("Logs", exist_ok=True)
        logging.basicConfig(
            level=logging.INFO,
            format = "%(asctime)s, %(message)s",
            handlers=[
                logging.FileHandler('Logs/analitik.log'),
                #logging.StreamHandler()
            ]
        )
        
#----------------------------------------------------------------------------------------------------#

    def parserim(self) -> tuple:
        url = f'https://finance.yahoo.com/quote/{self.tikers}/financials?p={self.tikers}'
        sleep(5)
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml',
                'Accept-Language': 'en-US,en;q=0.9',
            }
            response = requests.get(url, headers=headers)
            logging.info(f"УСПЕХ! получили гет запрос с сайта {response}")

            if response.status_code != 200:
                logging.error(f'Ошибка: статус {response.status_code}')
                raise Exception(f'Site returned {response.status_code}')

            soup = BeautifulSoup(response.text, 'html.parser')
            logging.info(f"УСПЕХ! запарсили сайт")
            
            makedirs("Logs", exist_ok=True)
            with open("Logs/HtmlDebager.html", "w", encoding="utf-8") as f:
                f.write(str(soup))
                logging.info(f'Запись html распарсинового прошла успешно')

            target_row = None                                                                               # ищем ищем в строке заголовок
            for row in soup.find_all('div', class_='row lv-0 yf-t22klz'):
                title_div = row.find('div', class_='rowTitle yf-t22klz')
                if title_div and title_div.get('title') == self.name_tables:
                    target_row = row
                    break
            logging.info(f"УСПЕХ! поиск по строке прошел штатно")
            
            if not target_row:
                logging.error(f'Ошибка в Аргументах тикера или в наименовании строки поиска')
                raise Exception(f'Ошибка в Аргументах тикера или в наименовании строки поиска')

            values = []                                                                                       # Извлекаем все что есть в этих классах, числа логичччно
            for col in target_row.find_all('div', class_=['column yf-t22klz', 'column yf-t22klz alt']):
                if 'sticky' in col.get('class', []):                                                          # Пропускаем заголовок
                    continue
                value = col.get_text().strip()                                                                # Чистка
                values.append(value)
                logging.info(f'УСПЕХ! данные записаны {values}')

            return (self.name_tables,) + tuple(values[:5])

        except Exception as e:
            logging.error(f'Ошибка: {str(e)}')
            raise

#----------------------------------------------------------------------------------------------------#

def main():
    Parser_BS.logi()
    if len(argv) != 3:
        print("I'll write it in English for fun. No one will understand what it says anyway. You need to enter two attributes, the first is the ticker, and the second is the table field.")
        logging.error(f"Пользователь ввел не то количество аргументов которое я захотел")
        exit()
    try:    
        tiker = argv[1]
        name_table = argv[2].title()
        parser = Parser_BS(tiker, name_table)
        result = parser.parserim()  
        print(result)
        logging.info(f'УСПЕХ! сборка маин файла прошла успешно')
    except Exception as e:
        logging.info(f'ФЭИЛ! сборка маин прошла с ошибкой {e}')
        print(f'ФЭИЛ! {e}')
        exit()

#----------------------------------------------------------------------------------------------------#

if __name__ == "__main__":
    main()