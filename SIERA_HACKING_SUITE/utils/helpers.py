# utils/helpers.py
import os
import sys
import platform
import subprocess
import random
import string
import hashlib
import time
from colorama import Fore, Style

def clear_screen():
    """Очистка экрана консоли"""
    os.system('cls' if platform.system() == 'Windows' else 'clear')

def get_platform():
    """Определение платформы"""
    return platform.system().lower()

def is_admin():
    """Проверка прав администратора"""
    try:
        if get_platform() == 'windows':
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin()
        else:
            return os.getuid() == 0
    except:
        return False

def generate_random_string(length=10):
    """Генерация случайной строки"""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def calculate_hash(filepath, algorithm='sha256'):
    """Вычисление хеша файла"""
    hash_func = getattr(hashlib, algorithm)()
    try:
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_func.update(chunk)
        return hash_func.hexdigest()
    except:
        return None

def check_dependencies():
    """Проверка зависимостей"""
    dependencies = [
        ("colorama", "colorama"),
        ("cryptography", "cryptography"),
        ("requests", "requests"),
        ("scapy", "scapy"),
        ("paramiko", "paramiko"),
        ("PIL", "pillow"),
        ("psutil", "psutil"),
        ("pynput", "pynput"),
        ("nmap", "python-nmap"),
        ("stem", "stem"),
        ("bs4", "beautifulsoup4"),
        ("selenium", "selenium"),
        ("Crypto", "pycryptodome"),
        ("openai", "openai"),
    ]
    
    missing = []
    for import_name, pip_name in dependencies:
        try:
            __import__(import_name)
        except ImportError:
            missing.append(pip_name)
    
    return missing

def install_dependencies(missing=None):
    """Установка зависимостей"""
    if missing is None:
        missing = check_dependencies()
    if missing:
        print(f"{Fore.YELLOW}[*] Установка недостающих зависимостей...{Style.RESET_ALL}")
        for dep in missing:
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', dep])
                print(f"{Fore.GREEN}[+] Установлен: {dep}{Style.RESET_ALL}")
            except:
                print(f"{Fore.RED}[-] Ошибка установки: {dep}{Style.RESET_ALL}")
    else:
        print(f"{Fore.GREEN}[+] Все зависимости установлены{Style.RESET_ALL}")
    return missing

def get_system_info():
    """Получение информации о системе"""
    info = {
        'platform': platform.system(),
        'platform_release': platform.release(),
        'platform_version': platform.version(),
        'architecture': platform.machine(),
        'processor': platform.processor(),
        'python_version': platform.python_version()
    }
    return info

def create_directory_structure():
    """Создание структуры директорий"""
    directories = [
        'core',
        'modules', 
        'payloads/windows',
        'payloads/linux',
        'payloads/android',
        'payloads/web',
        'resources/wordlists',
        'resources/exploits',
        'resources/templates',
        'resources/certificates',
        'logs/sessions',
        'logs/captured_data',
        'logs/system',
        'temp'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"{Fore.GREEN}[+] Создана директория: {directory}{Style.RESET_ALL}")

def print_banner(text, color=Fore.CYAN):
    """Печать красивого баннера"""
    banner = f"""
{color}
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║{text.center(64)}║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
{Style.RESET_ALL}
    """
    print(banner)

def progress_bar(iteration, total, prefix='', suffix='', length=50, fill='█'):
    """Отображение прогресс-бара"""
    percent = ("{0:.1f}").format(100 * (iteration / float(total)))
    filled_length = int(length * iteration // total)
    bar = fill * filled_length + '-' * (length - filled_length)
    print(f'\r{prefix} |{bar}| {percent}% {suffix}', end='\r')
    if iteration == total:
        print()

def countdown_timer(seconds, message="Ожидание"):
    """Таймер обратного отсчета"""
    for i in range(seconds, 0, -1):
        print(f"\r{message}: {i} секунд...", end='')
        time.sleep(1)
    print("\r" + " " * 50 + "\r", end='')

def validate_ip(ip):
    """Валидация IP адреса"""
    import socket
    try:
        socket.inet_aton(ip)
        return True
    except socket.error:
        return False

def validate_port(port):
    """Валидация порта"""
    try:
        port = int(port)
        return 1 <= port <= 65535
    except ValueError:
        return False

def format_file_size(size_bytes):
    """Форматирование размера файла"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
        
    return f"{size_bytes:.2f} {size_names[i]}"

def get_timestamp():
    """Получение временной метки"""
    return time.strftime("%Y-%m-%d %H:%M:%S")

def backup_file(filepath):
    """Создание резервной копии файла"""
    if os.path.exists(filepath):
        backup_path = f"{filepath}.backup_{int(time.time())}"
        import shutil
        shutil.copy2(filepath, backup_path)
        return backup_path
    return None

def restore_backup(backup_path, original_path):
    """Восстановление из резервной копии"""
    if os.path.exists(backup_path):
        import shutil
        shutil.copy2(backup_path, original_path)
        return True
    return False

class SIERAHelpers:
    """Класс вспомогательных функций SIERA"""
    
    @staticmethod
    def check_internet_connection():
        """Проверка подключения к интернету"""
        try:
            import requests
            response = requests.get("https://www.google.com", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    @staticmethod
    def get_external_ip():
        """Получение внешнего IP адреса"""
        try:
            import requests
            response = requests.get("https://api.ipify.org", timeout=5)
            return response.text
        except:
            return "Не удалось определить"
    
    @staticmethod
    def compress_directory(directory_path, output_path):
        """Сжатие директории в ZIP"""
        import zipfile
        try:
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(directory_path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, directory_path)
                        zipf.write(file_path, arcname)
            return True
        except:
            return False
    
    @staticmethod
    def extract_zip(zip_path, extract_path):
        """Распаковка ZIP архива"""
        import zipfile
        try:
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                zipf.extractall(extract_path)
            return True
        except:
            return False
