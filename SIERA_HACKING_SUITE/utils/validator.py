# utils/validator.py
import re
import ipaddress
from colorama import Fore, Style

try:
    import validators
except ImportError:
    validators = None  # Set to None if not available

class InputValidator:
    """Класс для валидации входных данных"""
    
    @staticmethod
    def validate_email(email):
        """Валидация email адреса"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_url(url):
        """Валидация URL"""
        if validators is not None:
            return validators.url(url)
        else:
            # Fallback regex-based URL validation
            pattern = r'^https?://(?:[-\w.])+(?:\:[0-9]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:\#(?:[\w.])*)?)?$'
            return re.match(pattern, url) is not None
    
    @staticmethod
    def validate_ip(ip):
        """Валидация IP адреса"""
        try:
            ipaddress.ip_address(ip)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def validate_cidr(cidr):
        """Валидация CIDR диапазона"""
        try:
            ipaddress.ip_network(cidr, strict=False)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def validate_port(port):
        """Валидация порта"""
        try:
            port = int(port)
            return 1 <= port <= 65535
        except ValueError:
            return False
    
    @staticmethod
    def validate_mac(mac):
        """Валидация MAC адреса"""
        pattern = r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$'
        return re.match(pattern, mac) is not None
    
    @staticmethod
    def validate_filename(filename):
        """Валидация имени файла"""
        invalid_chars = '<>:"/\\|?*'
        return all(char not in filename for char in invalid_chars)
    
    @staticmethod
    def validate_password_strength(password):
        """Проверка сложности пароля"""
        if len(password) < 8:
            return False, "Пароль должен содержать минимум 8 символов"
        
        checks = {
            'lowercase': any(c.islower() for c in password),
            'uppercase': any(c.isupper() for c in password),
            'digit': any(c.isdigit() for c in password),
            'special': any(not c.isalnum() for c in password)
        }
        
        score = sum(checks.values())
        
        if score >= 3:
            return True, "Сильный пароль"
        elif score == 2:
            return True, "Средний пароль"
        else:
            return False, "Слабый пароль"
    
    @staticmethod
    def validate_credit_card(number):
        """Валидация номера кредитной карты (алгоритм Луна)"""
        def luhn_checksum(card_number):
            def digits_of(n):
                return [int(d) for d in str(n)]
            digits = digits_of(card_number)
            odd_digits = digits[-1::-2]
            even_digits = digits[-2::-2]
            checksum = sum(odd_digits)
            for d in even_digits:
                checksum += sum(digits_of(d*2))
            return checksum % 10
        
        return luhn_checksum(number) == 0

class ConfigValidator:
    """Класс для валидации конфигурации"""
    
    @staticmethod
    def validate_siera_config(config):
        """Валидация конфигурации SIERA"""
        required_fields = {
            'system': ['version', 'auto_update', 'stealth_mode'],
            'c2_servers': ['primary', 'secondary'],
            'malware': ['default_port', 'persistence_methods']
        }
        
        errors = []
        
        for section, fields in required_fields.items():
            if section not in config:
                errors.append(f"Отсутствует секция: {section}")
                continue
                
            for field in fields:
                if field not in config[section]:
                    errors.append(f"Отсутствует поле: {section}.{field}")
        
        # Валидация значений
        if 'system' in config:
            system = config['system']
            if 'version' in system and not isinstance(system['version'], str):
                errors.append("system.version должен быть строкой")
            
            if 'auto_update' in system and not isinstance(system['auto_update'], bool):
                errors.append("system.auto_update должен быть boolean")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_attack_config(config):
        """Валидация конфигурации атаки"""
        errors = []
        
        if 'target' not in config:
            errors.append("Отсутствует цель атаки (target)")
        else:
            if not InputValidator.validate_ip(config['target']) and not InputValidator.validate_url(config['target']):
                errors.append("Некорректная цель атаки")
        
        if 'port' in config and not InputValidator.validate_port(config['port']):
            errors.append("Некорректный порт")
        
        if 'threads' in config:
            try:
                threads = int(config['threads'])
                if threads <= 0 or threads > 1000:
                    errors.append("Количество потоков должно быть от 1 до 1000")
            except ValueError:
                errors.append("Количество потоков должно быть числом")
        
        return len(errors) == 0, errors

class NetworkValidator:
    """Класс для валидации сетевых данных"""
    
    @staticmethod
    def validate_subnet(subnet):
        """Валидация подсети"""
        try:
            ipaddress.ip_network(subnet)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def validate_port_range(port_range):
        """Валидация диапазона портов"""
        try:
            if '-' in port_range:
                start, end = map(int, port_range.split('-'))
                return 1 <= start <= end <= 65535
            else:
                port = int(port_range)
                return 1 <= port <= 65535
        except ValueError:
            return False
    
    @staticmethod
    def validate_protocol(protocol):
        """Валидация протокола"""
        valid_protocols = ['tcp', 'udp', 'icmp', 'http', 'https', 'ftp', 'ssh']
        return protocol.lower() in valid_protocols

class FileValidator:
    """Класс для валидации файлов"""
    
    @staticmethod
    def validate_file_exists(filepath):
        """Проверка существования файла"""
        return os.path.exists(filepath) and os.path.isfile(filepath)
    
    @staticmethod
    def validate_directory_exists(directory):
        """Проверка существования директории"""
        return os.path.exists(directory) and os.path.isdir(directory)
    
    @staticmethod
    def validate_file_permissions(filepath, mode='r'):
        """Проверка прав доступа к файлу"""
        try:
            with open(filepath, mode):
                pass
            return True
        except IOError:
            return False
    
    @staticmethod
    def validate_file_size(filepath, max_size_mb=100):
        """Проверка размера файла"""
        try:
            size = os.path.getsize(filepath)
            return size <= max_size_mb * 1024 * 1024
        except OSError:
            return False
    
    @staticmethod
    def validate_file_type(filepath, allowed_extensions=None):
        """Проверка типа файла по расширению"""
        if allowed_extensions is None:
            allowed_extensions = ['.py', '.txt', '.json', '.xml', '.html', '.php']
        
        _, ext = os.path.splitext(filepath)
        return ext.lower() in allowed_extensions

class SIERAValidator:
    """Основной класс валидации для SIERA"""
    
    def __init__(self):
        self.input_validator = InputValidator()
        self.config_validator = ConfigValidator()
        self.network_validator = NetworkValidator()
        self.file_validator = FileValidator()
    
    def validate_attack_parameters(self, attack_type, parameters):
        """Валидация параметров атаки"""
        validation_rules = {
            'port_scan': {
                'target': lambda x: self.input_validator.validate_ip(x) or self.input_validator.validate_url(x),
                'ports': self.network_validator.validate_port_range,
                'threads': lambda x: x.isdigit() and 1 <= int(x) <= 100
            },
            'ddos': {
                'target': lambda x: self.input_validator.validate_ip(x) or self.input_validator.validate_url(x),
                'port': self.input_validator.validate_port,
                'threads': lambda x: x.isdigit() and 1 <= int(x) <= 1000,
                'duration': lambda x: x.isdigit() and int(x) > 0
            },
            'phishing': {
                'target_email': self.input_validator.validate_email,
                'template': lambda x: x in ['facebook', 'paypal', 'netflix', 'google'],
                'server_port': self.input_validator.validate_port
            }
        }
        
        if attack_type not in validation_rules:
            return False, ["Неизвестный тип атаки"]
        
        rules = validation_rules[attack_type]
        errors = []
        
        for param, value in parameters.items():
            if param in rules:
                if not rules[param](value):
                    errors.append(f"Некорректное значение параметра {param}: {value}")
            else:
                errors.append(f"Неизвестный параметр: {param}")
        
        return len(errors) == 0, errors
    
    def validate_malware_config(self, malware_type, config):
        """Валидация конфигурации вредоноса"""
        base_rules = {
            'host': self.input_validator.validate_ip,
            'port': self.input_validator.validate_port,
            'persistence': lambda x: isinstance(x, bool)
        }
        
        type_specific_rules = {
            'trojan': {
                'c2_protocol': lambda x: x in ['tcp', 'http', 'https'],
                'reconnect_delay': lambda x: x.isdigit() and int(x) >= 10
            },
            'ransomware': {
                'encryption_key': lambda x: len(x) >= 16,
                'payment_address': lambda x: len(x) > 0
            },
            'keylogger': {
                'log_interval': lambda x: x.isdigit() and int(x) >= 10,
                'upload_method': lambda x: x in ['email', 'ftp', 'http']
            }
        }
        
        errors = []
        
        # Базовая валидация
        for field, validator in base_rules.items():
            if field in config and not validator(config[field]):
                errors.append(f"Некорректное значение {field}: {config[field]}")
        
        # Специфичная валидация для типа
        if malware_type in type_specific_rules:
            for field, validator in type_specific_rules[malware_type].items():
                if field in config and not validator(config[field]):
                    errors.append(f"Некорректное значение {field}: {config[field]}")
        
        return len(errors) == 0, errors
    
    def print_validation_errors(self, errors):
        """Печать ошибок валидации"""
        if errors:
            print(f"{Fore.RED}[!] Ошибки валидации:{Style.RESET_ALL}")
            for error in errors:
                print(f"  - {error}")
            return False
        return True

