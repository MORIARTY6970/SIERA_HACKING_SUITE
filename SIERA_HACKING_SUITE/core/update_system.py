# core/update_system.py
import requests
import json
import hashlib
import os
import subprocess
from colorama import Fore, Style

class UpdateManager:
    def __init__(self):
        self.update_url = "https://raw.githubusercontent.com/siera-project/updates/main/"
        self.version_file = "version.json"
        self.current_version = "9.0"
        
    def check_for_updates(self):
        """Проверка обновлений"""
        print(f"{Fore.CYAN}[+] Проверка обновлений...{Style.RESET_ALL}")
        
        try:
            response = requests.get(f"{self.update_url}{self.version_file}", timeout=10)
            if response.status_code == 200:
                latest_data = response.json()
                latest_version = latest_data.get('version', '0.0')
                
                if self.compare_versions(latest_version, self.current_version) > 0:
                    print(f"{Fore.GREEN}[+] Доступно обновление: {latest_version}{Style.RESET_ALL}")
                    return latest_data
                else:
                    print(f"{Fore.YELLOW}[-] Используется последняя версия{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}[-] Не удалось проверить обновления{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[-] Ошибка проверки обновлений: {e}{Style.RESET_ALL}")
            
        return None

    def compare_versions(self, v1, v2):
        """Сравнение версий"""
        v1_parts = list(map(int, v1.split('.')))
        v2_parts = list(map(int, v2.split('.')))
        
        for i in range(max(len(v1_parts), len(v2_parts))):
            v1_part = v1_parts[i] if i < len(v1_parts) else 0
            v2_part = v2_parts[i] if i < len(v2_parts) else 0
            
            if v1_part > v2_part:
                return 1
            elif v1_part < v2_part:
                return -1
                
        return 0

    def download_update(self, update_data):
        """Загрузка обновления"""
        print(f"{Fore.YELLOW}[+] Загрузка обновления...{Style.RESET_ALL}")
        
        try:
            for file_info in update_data.get('files', []):
                filename = file_info['name']
                file_hash = file_info['hash']
                
                response = requests.get(f"{self.update_url}{filename}", timeout=30)
                if response.status_code == 200:
                    # Проверка хеша
                    downloaded_hash = hashlib.sha256(response.content).hexdigest()
                    if downloaded_hash == file_hash:
                        # Сохранение файла
                        with open(filename, 'wb') as f:
                            f.write(response.content)
                        print(f"{Fore.GREEN}[+] Загружено: {filename}{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[-] Ошибка проверки хеша: {filename}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[-] Ошибка загрузки: {filename}{Style.RESET_ALL}")
                    
            return True
        except Exception as e:
            print(f"{Fore.RED}[-] Ошибка загрузки обновления: {e}{Style.RESET_ALL}")
            return False

    def apply_update(self):
        """Применение обновления"""
        print(f"{Fore.YELLOW}[+] Применение обновления...{Style.RESET_ALL}")
        
        try:
            # Бэкап текущей версии
            if not os.path.exists('backup'):
                os.makedirs('backup')
                
            # Перезапуск системы с обновлениями
            if os.name == 'nt':  # Windows
                subprocess.run(['python', 'siera_main.py'], shell=True)
            else:  # Linux
                subprocess.run(['python3', 'siera_main.py'])
                
            print(f"{Fore.GREEN}[+] Обновление применено{Style.RESET_ALL}")
            return True
        except Exception as e:
            print(f"{Fore.RED}[-] Ошибка применения обновления: {e}{Style.RESET_ALL}")
            return False

    def auto_update(self):
        """Автоматическое обновление"""
        update_data = self.check_for_updates()
        if update_data:
            choice = input(f"{Fore.CYAN}[?] Установить обновление? (y/n): {Style.RESET_ALL}")
            if choice.lower() == 'y':
                if self.download_update(update_data):
                    self.apply_update()

    def update_menu(self):
        """Меню обновлений"""
        while True:
            print(f'''
{Fore.MAGENTA}СИСТЕМА ОБНОВЛЕНИЙ SIERA{Style.RESET_ALL}

{Fore.GREEN}[01]{Style.RESET_ALL} Проверить обновления
{Fore.GREEN}[02]{Style.RESET_ALL} Автоматическое обновление
{Fore.GREEN}[03]{Style.RESET_ALL} Ручное обновление
{Fore.GREEN}[04]{Style.RESET_ALL} Информация о версии

{Fore.RED}[00]{Style.RESET_ALL} Назад
            ''')
            
            choice = input(f"{Fore.CYAN}Выберите действие:{Style.RESET_ALL} ")
            
            if choice == '01':
                self.check_for_updates()
                input("Нажмите Enter...")
                
            elif choice == '02':
                self.auto_update()
                input("Нажмите Enter...")
                
            elif choice == '03':
                print(f"{Fore.YELLOW}[!] Ручное обновление не реализовано{Style.RESET_ALL}")
                input("Нажмите Enter...")
                
            elif choice == '04':
                print(f"{Fore.CYAN}[+] Текущая версия: {self.current_version}{Style.RESET_ALL}")
                input("Нажмите Enter...")
                
            elif choice == '00':
                break
            else:
                print(f"{Fore.RED}Неверный выбор!{Style.RESET_ALL}")
