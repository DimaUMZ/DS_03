#!/usr/bin/env python3
import os
import subprocess
import logging

class Installing:
    '''Класс для установки нескольких библиотек одновременно через тхт файл'''
    
    def logirovanie(self):
        os.makedirs("Logs", exist_ok=True)
        logging.basicConfig(
            level = logging.INFO,
            format = "%(asctime)s %(message)s",   
            handlers=[
                logging.FileHandler('Logs/analitik.log'),
                logging.StreamHandler()
            ]         
        )
    
    def test_venv(self):
        if not os.environ.get("VIRTUAL_ENV"):
            logging.info(f"ФЭИЛ! Виртуалка не запущена")
            raise Exception("Виртуалка не запущена")
        else:
            logging.info(f"УСПЕХ! виртуалка есть: {os.environ.get("VIRTUAL_ENV")}")
        
    def install_liberti(self):
        try:
            subprocess.run(["pip", "install", "beautifulsoup4", "pytest"], check=True)
            logging.info("УСПЕХ! Библиотеки установлены")
            
            with open("requirements.txt", "w") as f:
                subprocess.run(["pip", "freeze"], stdout=f)
                logging.info('УСПЕХ! Файл requirements.txt создан')
                
        except subprocess.CalledProcessError as e:
            logging.error(f"ФЭИЛ! Ошибка при установке библиотек: {e}")
            raise
        except Exception as e:
            logging.error(f'ФЭИЛ! Ошибка при работе с файлом: {e}')
            raise
    
def main():
    try:
        instal = Installing()
        instal.logirovanie()
        instal.test_venv()
        instal.install_liberti()
        print("Installed libraries:")
        subprocess.run(["pip", "freeze"])
        logging.info(f"УСПЕХ! мэин файл собрался")
    except Exception as e:
        logging.error(f'ФЭИЛ! Ноу: {e}') 
        raise Exception(f'Ноу: {e}') 
    
if __name__ == "__main__":
    main()