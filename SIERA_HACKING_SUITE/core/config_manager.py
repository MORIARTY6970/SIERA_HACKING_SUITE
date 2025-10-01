# core/config_manager.py
import json
import os
import hashlib
from cryptography.fernet import Fernet
from colorama import Fore, Style

class ConfigManager:
    def __init__(self, config_file="siera_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
        self.encryption_key = self.generate_encryption_key()
        
    def generate_encryption_key(self):
        """Генерация ключа шифрования на основе системной информации"""
        system_info = f"{os.getpid()}{os.urandom(32)}{hashlib.sha256(os.urandom(1024)).hexdigest()}"
        return hashlib.sha512(system_info.encode()).digest()[:32]
    
    def load_config(self):
        """Загрузка конфигурации"""
        default_config = {
            "system": {
                "version": "9.0",
                "auto_update": True,
                "stealth_mode": True,
                "encryption_enabled": True,
                "log_level": "INFO"
            },
            "c2_servers": {
                "primary": "https://c2.siera-network.com",
                "secondary": "https://backup.siera-tor.onion", 
                "fallback": "http://192.168.1.100:8080",
                "heartbeat_interval": 300
            },
            "malware": {
                "default_port": 4444,
                "polymorphic": True,
                "anti_analysis": True,
                "persistence_methods": ["registry", "service", "scheduled_task"]
            },
            "encryption": {
                "algorithm": "AES-256-GCM",
                "key_derivation": "PBKDF2-HMAC-SHA256",
                "key_rotation_days": 7
            },
            "communication": {
                "protocol": "HTTPS",
                "obfuscation": "base64+xor",
                "compression": "zlib"
            },
            "attack_settings": {
                "ddos_threads": 100,
                "port_scan_delay": 1,
                "bruteforce_timeout": 5
            }
        }
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    loaded_config = json.load(f)
                    # Объединение с конфигом по умолчанию
                    return self.merge_configs(default_config, loaded_config)
            else:
                self.save_config(default_config)
                return default_config
        except Exception as e:
            print(f"{Fore.RED}[-] Ошибка загрузки конфигурации: {e}{Style.RESET_ALL}")
            return default_config
    
    def merge_configs(self, default, loaded):
        """Рекурсивное объединение конфигураций"""
        merged = default.copy()
        for key, value in loaded.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self.merge_configs(merged[key], value)
            else:
                merged[key] = value
        return merged
    
    def save_config(self, config=None):
        """Сохранение конфигурации"""
        if config is None:
            config = self.config
            
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=4)
            print(f"{Fore.GREEN}[+] Конфигурация сохранена{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[-] Ошибка сохранения конфигурации: {e}{Style.RESET_ALL}")
    
    def get(self, key_path, default=None):
        """Получение значения по пути ключа"""
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path, value):
        """Установка значения по пути ключа"""
        keys = key_path.split('.')
        config_ref = self.config
        
        for key in keys[:-1]:
            if key not in config_ref:
                config_ref[key] = {}
            config_ref = config_ref[key]
        
        config_ref[keys[-1]] = value
        self.save_config()
    
    def get_all_configs(self):
        """Получение всей конфигурации"""
        return self.config.copy()
    
    def reset_to_default(self):
        """Сброс к конфигурации по умолчанию"""
        default_config = self.load_config()
        self.config = default_config
        self.save_config(default_config)
        print(f"{Fore.GREEN}[+] Конфигурация сброшена к значениям по умолчанию{Style.RESET_ALL}")

class ConfigMenu:
    def __init__(self):
        self.config_manager = ConfigManager()
    
    def show_config(self):
        """Отображение текущей конфигурации"""
        config = self.config_manager.get_all_configs()
        print(f"{Fore.CYAN}[+] Текущая конфигурация:{Style.RESET_ALL}")
        print(json.dumps(config, indent=2, ensure_ascii=False))
    
    def edit_config(self):
        """Редактирование конфигурации"""
        print(f"{Fore.YELLOW}[*] Редактирование конфигурации{Style.RESET_ALL}")
        
        key_path = input("Путь к параметру (например: system.stealth_mode): ")
        current_value = self.config_manager.get(key_path)
        
        if current_value is None:
            print(f"{Fore.RED}[-] Параметр не найден{Style.RESET_ALL}")
            return
        
        print(f"Текущее значение: {current_value}")
        
        if isinstance(current_value, bool):
            new_value = input("Новое значение (true/false): ").lower() == 'true'
        elif isinstance(current_value, int):
            new_value = int(input("Новое значение: "))
        elif isinstance(current_value, list):
            new_value = input("Новое значение (через запятую): ").split(',')
        else:
            new_value = input("Новое значение: ")
        
        self.config_manager.set(key_path, new_value)
        print(f"{Fore.GREEN}[+] Параметр обновлен{Style.RESET_ALL}")
    
    def settings_menu(self):
        """Меню настроек"""
        while True:
            print(f'''
{Fore.MAGENTA}НАСТРОЙКИ SIERA{Style.RESET_ALL}

{Fore.GREEN}[01]{Style.RESET_ALL} Показать конфигурацию
{Fore.GREEN}[02]{Style.RESET_ALL} Редактировать параметр
{Fore.GREEN}[03]{Style.RESET_ALL} Сбросить настройки
{Fore.GREEN}[04]{Style.RESET_ALL} Экспорт конфигурации
{Fore.GREEN}[05]{Style.RESET_ALL} Импорт конфигурации

{Fore.RED}[00]{Style.RESET_ALL} Назад
            ''')
            
            choice = input(f"{Fore.CYAN}Выберите действие:{Style.RESET_ALL} ")
            
            if choice == '01':
                self.show_config()
                input("Нажмите Enter...")
                
            elif choice == '02':
                self.edit_config()
                input("Нажмите Enter...")
                
            elif choice == '03':
                confirm = input(f"{Fore.RED}[!] Вы уверены? (y/n): {Style.RESET_ALL}")
                if confirm.lower() == 'y':
                    self.config_manager.reset_to_default()
                input("Нажмите Enter...")
                
            elif choice == '04':
                self.export_config()
                input("Нажмите Enter...")
                
            elif choice == '05':
                self.import_config()
                input("Нажмите Enter...")
                
            elif choice == '00':
                break
            else:
                print(f"{Fore.RED}Неверный выбор!{Style.RESET_ALL}")
    
    def export_config(self):
        """Экспорт конфигурации"""
        filename = input("Имя файла для экспорта: ") or "siera_config_backup.json"
        try:
            with open(filename, 'w') as f:
                json.dump(self.config_manager.get_all_configs(), f, indent=4)
            print(f"{Fore.GREEN}[+] Конфигурация экспортирована в {filename}{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[-] Ошибка экспорта: {e}{Style.RESET_ALL}")
    
    def import_config(self):
        """Импорт конфигурации"""
        filename = input("Имя файла для импорта: ")
        try:
            with open(filename, 'r') as f:
                imported_config = json.load(f)
            self.config_manager.save_config(imported_config)
            print(f"{Fore.GREEN}[+] Конфигурация импортирована из {filename}{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[-] Ошибка импорта: {e}{Style.RESET_ALL}")
