# core/logger.py
import logging
import os
import sys
import time
from logging.handlers import RotatingFileHandler, SMTPHandler
from colorama import Fore, Style
import json
from cryptography.fernet import Fernet

class SIERALogger:
    def __init__(self, log_level="INFO", enable_file_logging=True, enable_remote_logging=False):
        self.log_level = log_level
        self.enable_file_logging = enable_file_logging
        self.enable_remote_logging = enable_remote_logging
        self.encryption_key = Fernet.generate_key()
        self.fernet = Fernet(self.encryption_key)
        
        # Создание директории для логов
        self.log_dir = "logs"
        os.makedirs(self.log_dir, exist_ok=True)
        
        self.setup_logger()
    
    def setup_logger(self):
        """Настройка системы логирования"""
        self.logger = logging.getLogger('SIERA')
        self.logger.setLevel(getattr(logging, self.log_level))
        
        # Форматтер с цветами для консоли
        console_formatter = ColoredFormatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Форматтер для файлов
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Консольный обработчик
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # Файловый обработчик с ротацией
        if self.enable_file_logging:
            log_file = os.path.join(self.log_dir, 'siera_system.log')
            file_handler = RotatingFileHandler(
                log_file, 
                maxBytes=10*1024*1024,  # 10MB
                backupCount=5,
                encoding='utf-8'
            )
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
            
            # Файл для критических ошибок
            error_handler = RotatingFileHandler(
                os.path.join(self.log_dir, 'siera_errors.log'),
                maxBytes=5*1024*1024,  # 5MB
                backupCount=3,
                encoding='utf-8'
            )
            error_handler.setLevel(logging.ERROR)
            error_handler.setFormatter(file_formatter)
            self.logger.addHandler(error_handler)
    
    def encrypt_log_entry(self, log_data):
        """Шифрование записи лога"""
        if isinstance(log_data, str):
            log_data = log_data.encode()
        return self.fernet.encrypt(log_data)
    
    def decrypt_log_entry(self, encrypted_data):
        """Дешифрование записи лога"""
        return self.fernet.decrypt(encrypted_data).decode()
    
    def log_attack(self, attack_type, target, status, details=None):
        """Логирование атаки"""
        attack_log = {
            'timestamp': time.time(),
            'attack_type': attack_type,
            'target': target,
            'status': status,
            'details': details,
            'user_agent': 'SIERA_9.0'
        }
        
        # Логирование в файл атак
        attack_log_file = os.path.join(self.log_dir, 'attack_logs.json')
        try:
            with open(attack_log_file, 'a') as f:
                f.write(json.dumps(attack_log) + '\n')
        except:
            pass
        
        # Шифрованная версия
        encrypted_log = self.encrypt_log_entry(json.dumps(attack_log))
        encrypted_file = os.path.join(self.log_dir, 'attack_logs.enc')
        try:
            with open(encrypted_file, 'ab') as f:
                f.write(encrypted_log + b'\n')
        except:
            pass
        
        # Вывод в консоль
        status_color = Fore.GREEN if status == "success" else Fore.RED
        self.logger.info(
            f"{Fore.CYAN}[ATTACK]{Style.RESET_ALL} "
            f"{attack_type} on {target} - "
            f"{status_color}{status.upper()}{Style.RESET_ALL}"
        )
    
    def log_system_event(self, event_type, message, level="INFO"):
        """Логирование системных событий"""
        log_method = getattr(self.logger, level.lower(), self.logger.info)
        log_method(f"[SYSTEM] {event_type}: {message}")
    
    def log_data_exfiltration(self, data_type, size, method, status):
        """Логирование экфильтрации данных"""
        self.logger.info(
            f"{Fore.MAGENTA}[EXFIL]{Style.RESET_ALL} "
            f"{data_type} ({size} bytes) via {method} - {status}"
        )
    
    def cleanup_logs(self, days_old=7):
        """Очистка старых логов"""
        current_time = time.time()
        for filename in os.listdir(self.log_dir):
            filepath = os.path.join(self.log_dir, filename)
            if os.path.isfile(filepath):
                file_time = os.path.getmtime(filepath)
                if (current_time - file_time) > (days_old * 24 * 3600):
                    try:
                        # Перезапись файла перед удалением
                        with open(filepath, 'wb') as f:
                            f.write(os.urandom(os.path.getsize(filepath)))
                        os.remove(filepath)
                        self.logger.info(f"Удален старый лог: {filename}")
                    except:
                        pass
    
    def get_attack_statistics(self):
        """Получение статистики атак"""
        attack_log_file = os.path.join(self.log_dir, 'attack_logs.json')
        stats = {
            'total_attacks': 0,
            'successful_attacks': 0,
            'failed_attacks': 0,
            'attack_types': {}
        }
        
        try:
            with open(attack_log_file, 'r') as f:
                for line in f:
                    log_entry = json.loads(line.strip())
                    stats['total_attacks'] += 1
                    
                    if log_entry['status'] == 'success':
                        stats['successful_attacks'] += 1
                    else:
                        stats['failed_attacks'] += 1
                    
                    attack_type = log_entry['attack_type']
                    stats['attack_types'][attack_type] = stats['attack_types'].get(attack_type, 0) + 1
        except:
            pass
        
        return stats

class ColoredFormatter(logging.Formatter):
    """Форматтер с цветами для консоли"""
    COLORS = {
        'DEBUG': Fore.BLUE,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Style.BRIGHT
    }
    
    def format(self, record):
        log_message = super().format(record)
        color = self.COLORS.get(record.levelname, '')
        return f"{color}{log_message}{Style.RESET_ALL}"
