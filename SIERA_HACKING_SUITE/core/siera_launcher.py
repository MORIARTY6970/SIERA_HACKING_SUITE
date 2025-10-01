#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import time
import threading
import subprocess
from colorama import init, Fore, Style
import platform
import hashlib

# Добавляем пути для импорта
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.config_manager import ConfigManager
from core.encryption_module import EncryptionEngine
from core.stealth_engine import StealthSystem
from core.update_system import UpdateManager

class SieraLauncher:
    def __init__(self):
        self.config = ConfigManager()
        self.encryption = EncryptionEngine()
        self.stealth = StealthSystem()
        self.updater = UpdateManager()
        
        self.running = False
        self.modules = {}
        
    def system_check(self):
        """Проверка системы и прав"""
        system = platform.system().lower()
        
        # Проверка прав администратора
        if system == 'windows':
            try:
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin()
            except:
                return False
        else:
            return os.geteuid() == 0
    
    def load_modules(self):
        """Динамическая загрузка модулей"""
        modules_dir = os.path.join(os.path.dirname(__file__), '../modules')
        
        module_files = {
            'malware': 'advanced_malware.py',
            'network': 'network_dominance.py', 
            'exploits': 'exploitation_suite.py',
            'recon': 'recon_intelligence.py',
            'social': 'social_engineering.py',
            'persistence': 'persistence_engine.py',
            'exfil': 'data_exfiltration.py',
            'anti_forensics': 'anti_forensics.py'
        }
        
        for name, filename in module_files.items():
            try:
                module_path = os.path.join(modules_dir, filename)
                if os.path.exists(module_path):
                    # Динамический импорт модуля
                    spec = importlib.util.spec_from_file_location(name, module_path)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    self.modules[name] = module
                    print(f"{Fore.GREEN}[+] Модуль {name} загружен{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}[-] Ошибка загрузки {name}: {e}{Style.RESET_ALL}")
    
    def initialize_stealth(self):
        """Инициализация системы скрытности"""
        self.stealth.hide_process()
        self.stealth.masquerade_as_system()
        self.stealth.clean_logs()
        
        # Шифрование конфигурации
        encrypted_config = self.encryption.encrypt_data(
            self.config.get_all_configs()
        )
        
    def start_background_services(self):
        """Запуск фоновых служб"""
        services = [
            self.updater.check_for_updates,
            self.stealth.monitor_security_software,
            self.modules['persistence'].ensure_persistence
        ]
        
        for service in services:
            thread = threading.Thread(target=service, daemon=True)
            thread.start()
    
    def show_banner(self):
        """Показать баннер системы"""
        banner = f"""
{Fore.RED}
▓█████▄  ██▓ ██▓███   ▄████▄   ▒█████   ██▀███  
▒██▀ ██▌▓██▒▓██░  ██▒▒██▀ ▀█  ▒██▒  ██▒▓██ ▒ ██▒
░██   █▌▒██▒▓██░ ██▓▒▒▓█    ▄ ▒██░  ██▒▓██ ░▄█ ▒
░▓█▄   ▌░██░▒██▄█▓▒ ▒▒▓▓▄ ▄██▒▒██   ██░▒██▀▀█▄  
░▒████▓ ░██░▒██▒ ░  ░▒ ▓███▀ ░░ ████▓▒░░██▓ ▒██▒
 ▒▒▓  ▒ ░▓  ▒▓▒░ ░  ░░ ░▒ ▒  ░░ ▒░▒░▒░ ░ ▒▓ ░▒▓░
 ░ ▒  ▒  ▒ ░░▒ ░       ░  ▒     ░ ▒ ▒░   ░▒ ░ ▒░
 ░ ░  ░  ▒ ░░░       ░        ░ ░ ░ ▒    ░░   ░ 
   ░     ░           ░ ░          ░ ░     ░     
 ░                   ░                          
{Style.RESET_ALL}
{Fore.CYAN}SIERA Hacking Suite v9.0 | Advanced Penetration Testing Framework{Style.RESET_ALL}
{Fore.YELLOW}Собран для образовательных целей | Use Responsibly{Style.RESET_ALL}
        """
        print(banner)
    
    def main_menu(self):
        """Главное меню системы"""
        while self.running:
            os.system('cls' if platform.system() == 'Windows' else 'clear')
            self.show_banner()
            
            menu = f"""
{Fore.MAGENTA}ОСНОВНОЕ МЕНЮ:{Style.RESET_ALL}

{Fore.GREEN}[01]{Style.RESET_ALL} Разведка и сканирование
{Fore.GREEN}[02]{Style.RESET_ALL} Сетевые атаки  
{Fore.GREEN}[03]{Style.RESET_ALL} Взлом и эксплойты
{Fore.GREEN}[04]{Style.RESET_ALL} Социальная инженерия
{Fore.GREEN}[05]{Style.RESET_ALL} Создание вредоносов
{Fore.GREEN}[06]{Style.RESET_ALL} Постоянный доступ
{Fore.GREEN}[07]{Style.RESET_ALL} Экфильтрация данных
{Fore.GREEN}[08]{Style.RESET_ALL} Анти-криминалистика
{Fore.GREEN}[09]{Style.RESET_ALL} Даркнет инструменты
{Fore.GREEN}[10]{Style.RESET_ALL} Настройки системы

{Fore.RED}[00]{Style.RESET_ALL} Выход из системы

{Fore.CYAN}Выберите опцию:{Style.RESET_ALL} """
            
            choice = input(menu)
            self.handle_menu_choice(choice)
    
    def handle_menu_choice(self, choice):
        """Обработчик выбора меню"""
        menu_handlers = {
            '01': self.modules['recon'].recon_menu,
            '02': self.modules['network'].network_menu,
            '03': self.modules['exploits'].exploit_menu,
            '04': self.modules['social'].social_menu,
            '05': self.modules['malware'].malware_menu,
            '06': self.modules['persistence'].persistence_menu,
            '07': self.modules['exfil'].exfiltration_menu,
            '08': self.modules['anti_forensics'].anti_forensics_menu,
            '09': self.darknet_tools,
            '10': self.system_settings,
            '00': self.shutdown
        }
        
        handler = menu_handlers.get(choice)
        if handler:
            handler()
        else:
            print(f"{Fore.RED}Неверный выбор!{Style.RESET_ALL}")
            time.sleep(1)
    
    def darknet_tools(self):
        """Инструменты даркнета"""
        from modules.darknet_tools import DarknetSuite
        suite = DarknetSuite()
        suite.main_menu()
    
    def system_settings(self):
        """Настройки системы"""
        from core.config_manager import ConfigMenu
        menu = ConfigMenu()
        menu.settings_menu()
    
    def shutdown(self):
        """Корректное завершение работы"""
        print(f"{Fore.YELLOW}[*] Завершение работы SIERA...{Style.RESET_ALL}")
        
        # Очистка следов
        self.stealth.cleanup()
        
        # Шифрование логов
        self.encryption.encrypt_logs()
        
        self.running = False
        print(f"{Fore.GREEN}[+] SIERA завершила работу{Style.RESET_ALL}")
        sys.exit(0)
    
    def run(self):
        """Основной цикл работы"""
        try:
            self.running = True
            
            # Инициализация
            if not self.system_check():
                print(f"{Fore.RED}[!] Требуются права администратора!{Style.RESET_ALL}")
                sys.exit(1)
            
            self.initialize_stealth()
            self.load_modules()
            self.start_background_services()
            
            # Запуск основного меню
            self.main_menu()
            
        except KeyboardInterrupt:
            self.shutdown()
        except Exception as e:
            print(f"{Fore.RED}[!] Критическая ошибка: {e}{Style.RESET_ALL}")
            self.shutdown()

if __name__ == "__main__":
    init(autoreset=True)
    launcher = SieraLauncher()
    launcher.run()

