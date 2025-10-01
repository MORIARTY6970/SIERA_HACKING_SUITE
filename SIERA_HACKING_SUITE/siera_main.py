# siera_main.py (ОБНОВЛЕННЫЙ)
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SIERA HACKING SUITE v9.0
Advanced Penetration Testing Framework
"""

import os
import sys
import time
import threading
from colorama import init, Fore, Style

# Инициализация colorama
init(autoreset=True)

# Добавление путей для импорта
sys.path.append(os.path.join(os.path.dirname(__file__), 'core'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from core.config_manager import ConfigManager, ConfigMenu
from core.encryption_module import EncryptionEngine
from core.stealth_engine import StealthSystem
from core.update_system import UpdateManager
from core.logger import SIERALogger
from utils.helpers import clear_screen, get_platform, is_admin, install_dependencies
from utils.validator import SIERAValidator

class SIERAMain:
    def __init__(self):
        self.config = ConfigManager()
        self.encryption = EncryptionEngine()
        self.stealth = StealthSystem()
        self.updater = UpdateManager()
        self.logger = SIERALogger()
        self.validator = SIERAValidator()
        
        self.running = False
        self.modules = {}
        
        # Глобальные настройки
        self.platform = get_platform()
        self.is_admin = is_admin()
        
    def initialize_system(self):
        """Инициализация системы"""
        print(f"{Fore.CYAN}[*] Инициализация SIERA Hacking Suite...{Style.RESET_ALL}")
        
        # Проверка прав
        if not self.is_admin:
            print(f"{Fore.RED}[!] ВНИМАНИЕ: Запуск без прав администратора{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}[!] Некоторые функции могут быть недоступны{Style.RESET_ALL}")
            time.sleep(2)
        
        # Проверка зависимостей
        missing_deps = install_dependencies()
        if missing_deps:
            print(f"{Fore.YELLOW}[*] Установка недостающих зависимостей...{Style.RESET_ALL}")
            install_dependencies()
        
        # Инициализация модулей
        self.load_modules()
        
        # Запуск фоновых служб
        self.start_background_services()
        
        # Логирование запуска
        self.logger.log_system_event("SYSTEM_START", "SIERA Hacking Suite запущена")
        
        print(f"{Fore.GREEN}[+] SIERA Hacking Suite инициализирована{Style.RESET_ALL}")
    
    def load_modules(self):
        """Загрузка модулей системы"""
        print(f"{Fore.CYAN}[*] Загрузка модулей...{Style.RESET_ALL}")
        
        try:
            # Основные модули
            from modules.advanced_malware import AdvancedMalwareGenerator
            from modules.network_dominance import NetworkDominance
            from modules.exploitation_suite import ExploitationSuite
            from modules.recon_intelligence import ReconIntelligence
            from modules.social_engineering import SocialEngineering
            from modules.persistence_engine import PersistenceEngine
            from modules.data_exfiltration import DataExfiltration
            from modules.anti_forensics import AntiForensics
            from modules.backdoor_creator import BackdoorCreator
            from modules.darknet_tools import DarknetSuite
            
            self.modules = {
                'malware': AdvancedMalwareGenerator(),
                'network': NetworkDominance(),
                'exploits': ExploitationSuite(),
                'recon': ReconIntelligence(),
                'social': SocialEngineering(),
                'persistence': PersistenceEngine(),
                'exfil': DataExfiltration(),
                'anti_forensics': AntiForensics(),
                'backdoor': BackdoorCreator(),
                'darknet': DarknetSuite()
            }
            
            print(f"{Fore.GREEN}[+] Загружено {len(self.modules)} модулей{Style.RESET_ALL}")
            
        except ImportError as e:
            print(f"{Fore.RED}[-] Ошибка загрузки модулей: {e}{Style.RESET_ALL}")
            sys.exit(1)
    
    def start_background_services(self):
        """Запуск фоновых служб"""
        print(f"{Fore.CYAN}[*] Запуск фоновых служб...{Style.RESET_ALL}")
        
        # Служба обновлений
        update_thread = threading.Thread(target=self.updater.auto_update, daemon=True)
        update_thread.start()
        
        # Мониторинг безопасности
        security_thread = threading.Thread(target=self.stealth.monitor_security_software, daemon=True)
        security_thread.start()
        
        # Очистка логов
        cleanup_thread = threading.Thread(target=self.logger.cleanup_logs, daemon=True)
        cleanup_thread.start()
        
        print(f"{Fore.GREEN}[+] Фоновые службы запущены{Style.RESET_ALL}")
    
    def show_banner(self):
        """Отображение баннера системы"""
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
{Fore.CYAN}╔════════════════════════════════════════════════════════════════╗{Style.RESET_ALL}
{Fore.CYAN}║                 SIERA HACKING SUITE v9.0                      ║{Style.RESET_ALL}
{Fore.CYAN}║              Advanced Penetration Testing Framework           ║{Style.RESET_ALL}
{Fore.CYAN}║                  Created for Educational Purposes             ║{Style.RESET_ALL}
{Fore.CYAN}╚════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}

{Fore.YELLOW}Platform: {self.platform} | Admin: {self.is_admin} | Modules: {len(self.modules)}{Style.RESET_ALL}
{Fore.RED}⚠  WARNING: For authorized testing and educational purposes only!  ⚠{Style.RESET_ALL}
        """
        print(banner)
    
    def main_menu(self):
        """Главное меню системы"""
        while self.running:
            clear_screen()
            self.show_banner()
            
            menu = f"""
{Fore.MAGENTA}🏴‍☠️  ГЛАВНОЕ МЕНЮ SIERA:{Style.RESET_ALL}

{Fore.GREEN}[01]{Style.RESET_ALL} 🕵️‍♂️  Разведка и сканирование
{Fore.GREEN}[02]{Style.RESET_ALL} 🌐  Сетевые атаки и эксплуатация
{Fore.GREEN}[03]{Style.RESET_ALL} 🛠️   Создание вредоносного ПО
{Fore.GREEN}[04]{Style.RESET_ALL} 🎭  Социальная инженерия
{Fore.GREEN}[05]{Style.RESET_ALL} ⚡  Взлом и эксплойты
{Fore.GREEN}[06]{Style.RESET_ALL} 🔒  Постоянный доступ и бэкдоры
{Fore.GREEN}[07]{Style.RESET_ALL} 📡  Экфильтрация данных
{Fore.GREEN}[08]{Style.RESET_ALL} 🕶️   Даркнет инструменты
{Fore.GREEN}[09]{Style.RESET_ALL} 🧹  Анти-криминалистика
{Fore.GREEN}[10]{Style.RESET_ALL} ⚙️   Настройки системы

{Fore.RED}[00]{Style.RESET_ALL} 🚪  Выход из системы

{Fore.CYAN}Выберите опцию:{Style.RESET_ALL} """
            
            try:
                choice = input(menu)
                self.handle_menu_choice(choice)
            except KeyboardInterrupt:
                self.shutdown()
            except Exception as e:
                print(f"{Fore.RED}[!] Ошибка: {e}{Style.RESET_ALL}")
                time.sleep(2)
    
    def handle_menu_choice(self, choice):
        """Обработчик выбора меню"""
        menu_handlers = {
            '01': self.recon_menu,
            '02': self.network_menu,
            '03': self.malware_menu,
            '04': self.social_menu,
            '05': self.exploit_menu,
            '06': self.persistence_menu,
            '07': self.exfiltration_menu,
            '08': self.darknet_menu,
            '09': self.anti_forensics_menu,
            '10': self.settings_menu,
            '00': self.shutdown
        }
        
        handler = menu_handlers.get(choice)
        if handler:
            handler()
        else:
            print(f"{Fore.RED}[!] Неверный выбор!{Style.RESET_ALL}")
            time.sleep(1)
    
    def recon_menu(self):
        """Меню разведки"""
        self.modules['recon'].recon_menu()
    
    def network_menu(self):
        """Меню сетевых атак"""
        self.modules['network'].network_menu()
    
    def malware_menu(self):
        """Меню создания вредоносов"""
        self.modules['malware'].malware_menu()
    
    def social_menu(self):
        """Меню социальной инженерии"""
        self.modules['social'].social_menu()
    
    def exploit_menu(self):
        """Меню эксплойтов"""
        self.modules['exploits'].exploit_menu()
    
    def persistence_menu(self):
        """Меню постоянного доступа"""
        self.modules['persistence'].persistence_menu()
    
    def exfiltration_menu(self):
        """Меню экфильтрации данных"""
        self.modules['exfil'].exfiltration_menu()
    
    def darknet_menu(self):
        """Меню даркнет инструментов"""
        self.modules['darknet'].darknet_menu()
    
    def anti_forensics_menu(self):
        """Меню анти-криминалистики"""
        self.modules['anti_forensics'].anti_forensics_menu()
    
    def settings_menu(self):
        """Меню настроек системы"""
        config_menu = ConfigMenu()
        config_menu.settings_menu()
    
    def emergency_shutdown(self):
        """Аварийное завершение работы"""
        print(f"{Fore.RED}[!] АВАРИЙНОЕ ЗАВЕРШЕНИЕ РАБОТЫ!{Style.RESET_ALL}")
        
        # Срочная очистка следов
        self.stealth.clean_logs()
        self.stealth.remove_evidence()
        
        # Шифрование и удаление критических файлов
        self.encryption.encrypt_logs()
        
        sys.exit(0)
    
    def shutdown(self):
        """Корректное завершение работы"""
        print(f"{Fore.YELLOW}[*] Завершение работы SIERA Hacking Suite...{Style.RESET_ALL}")
        
        self.running = False
        
        # Логирование завершения
        self.logger.log_system_event("SYSTEM_SHUTDOWN", "SIERA Hacking Suite завершена")
        
        # Очистка следов
        self.stealth.cleanup()
        
        # Шифрование логов
        self.encryption.encrypt_logs()
        
        print(f"{Fore.GREEN}[+] SIERA Hacking Suite завершила работу{Style.RESET_ALL}")
        sys.exit(0)
    
    def run(self):
        """Основной цикл работы"""
        try:
            self.running = True
            
            # Инициализация системы
            self.initialize_system()
            
            # Запуск главного меню
            self.main_menu()
            
        except KeyboardInterrupt:
            self.shutdown()
        except Exception as e:
            print(f"{Fore.RED}[!] Критическая ошибка: {e}{Style.RESET_ALL}")
            self.logger.logger.error(f"Critical error: {e}")
            self.emergency_shutdown()

def main():
    """Точка входа в программу"""
    try:
        siera = SIERAMain()
        siera.run()
    except Exception as e:
        print(f"{Fore.RED}[!] Фатальная ошибка: {e}{Style.RESET_ALL}")
        sys.exit(1)

if __name__ == "__main__":
    main()
