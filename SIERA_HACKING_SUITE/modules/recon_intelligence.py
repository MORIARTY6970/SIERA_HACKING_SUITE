# modules/recon_intelligence.py
import socket
import requests
import dns.resolver
from colorama import Fore, Style
import json

try:
    import whois
except ImportError:
    whois = None  # Set to None if not available

try:
    import shodan
except ImportError:
    shodan = None  # Set to None if not available

class ReconIntelligence:
    def __init__(self):
        self.shodan_api = ""  # Set your API key
        
    def domain_recon(self, domain):
        """Полная разведка домена"""
        print(f"{Fore.CYAN}[+] Разведка домена: {domain}{Style.RESET_ALL}")
        
        # WHOIS информация
        if whois is not None:
            try:
                w = whois.whois(domain)
                print(f"{Fore.GREEN}[+] WHOIS информация:{Style.RESET_ALL}")
                print(f"  Регистратор: {w.registrar}")
                print(f"  Создан: {w.creation_date}")
                print(f"  Истекает: {w.expiration_date}")
            except: pass
        else:
            print(f"{Fore.YELLOW}[-] Модуль whois недоступен{Style.RESET_ALL}")
        
        # DNS записи
        record_types = ['A', 'AAAA', 'MX', 'NS', 'TXT', 'CNAME']
        for record in record_types:
            try:
                answers = dns.resolver.resolve(domain, record)
                print(f"{Fore.GREEN}[+] DNS {record} записи:{Style.RESET_ALL}")
                for rdata in answers:
                    print(f"  {rdata}")
            except: pass
        
        # Поиск поддоменов
        self.find_subdomains(domain)
        
    def find_subdomains(self, domain):
        """Поиск поддоменов"""
        print(f"{Fore.YELLOW}[+] Поиск поддоменов...{Style.RESET_ALL}")
        
        subdomains = [
            'www', 'mail', 'ftp', 'localhost', 'webmail', 'smtp', 'pop', 'ns1', 'webdisk',
            'ns2', 'cpanel', 'whm', 'autodiscover', 'autoconfig', 'm', 'imap', 'test',
            'ns', 'blog', 'pop3', 'dev', 'www2', 'admin', 'forum', 'news', 'vpn', 'ns3',
            'mail2', 'new', 'mysql', 'old', 'lists', 'support', 'mobile', 'mx', 'static',
            'docs', 'beta', 'shop', 'sql', 'secure', 'demo', 'cp', 'calendar', 'wiki',
            'web', 'media', 'email', 'images', 'img', 'www1', 'intranet', 'portal',
            'video', 'sip', 'dns2', 'api', 'cdn', 'stats', 'dns1', 'ns4', 'www3',
            'chat', 'search', 'apps', 'download', 'remote', 'db', 'forums', 'store',
            'feed', 'files', 'newsletter', 'app', 'assets', 'backup', 'cdn', 'live',
            'origin', 'private', 'proxy', 'share', 'uploads', 'videos'
        ]
        
        found = []
        for sub in subdomains:
            subdomain = f"{sub}.{domain}"
            try:
                socket.gethostbyname(subdomain)
                found.append(subdomain)
                print(f"{Fore.GREEN}[+] Найден: {subdomain}{Style.RESET_ALL}")
            except: pass
            
        return found

    def port_scan_advanced(self, target_ip):
        """Продвинутое сканирование портов"""
        print(f"{Fore.CYAN}[+] Сканирование портов {target_ip}{Style.RESET_ALL}")
        
        common_ports = {
            21: 'FTP', 22: 'SSH', 23: 'Telnet', 25: 'SMTP', 53: 'DNS',
            80: 'HTTP', 110: 'POP3', 143: 'IMAP', 443: 'HTTPS', 993: 'IMAPS',
            995: 'POP3S', 1433: 'MSSQL', 1521: 'Oracle', 3306: 'MySQL',
            3389: 'RDP', 5432: 'PostgreSQL', 5900: 'VNC', 6379: 'Redis'
        }
        
        open_ports = {}
        for port, service in common_ports.items():
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((target_ip, port))
            sock.close()
            
            if result == 0:
                open_ports[port] = service
                print(f"{Fore.GREEN}[+] {port}/tcp открыт ({service}){Style.RESET_ALL}")
                
        return open_ports

    def shodan_search(self, query):
        """Поиск через Shodan"""
        if shodan is None:
            print(f"{Fore.RED}[-] Модуль shodan недоступен{Style.RESET_ALL}")
            return
            
        if not self.shodan_api:
            print(f"{Fore.RED}[-] Shodan API ключ не установлен{Style.RESET_ALL}")
            return
            
        try:
            api = shodan.Shodan(self.shodan_api)
            results = api.search(query)
            
            print(f"{Fore.GREEN}[+] Найдено результатов: {results['total']}{Style.RESET_ALL}")
            for result in results['matches'][:5]:
                print(f"IP: {result['ip_str']}")
                print(f"Порт: {result['port']}")
                print(f"Организация: {result.get('org', 'N/A')}")
                print(f"ОС: {result.get('os', 'N/A')}")
                print("---")
                
        except Exception as e:
            print(f"{Fore.RED}[-] Ошибка Shodan: {e}{Style.RESET_ALL}")

    def recon_menu(self):
        """Меню разведки"""
        while True:
            print(f'''
{Fore.MAGENTA}РАЗВЕДКА SIERA{Style.RESET_ALL}

{Fore.GREEN}[01]{Style.RESET_ALL} Разведка домена
{Fore.GREEN}[02]{Style.RESET_ALL} Поиск поддоменов
{Fore.GREEN}[03]{Style.RESET_ALL} Сканирование портов
{Fore.GREEN}[04]{Style.RESET_ALL} Shodan поиск
{Fore.GREEN}[05]{Style.RESET_ALL} Полная разведка цели

{Fore.RED}[00]{Style.RESET_ALL} Назад
            ''')
            
            choice = input(f"{Fore.CYAN}Выберите метод:{Style.RESET_ALL} ")
            
            if choice == '01':
                domain = input("Домен: ")
                self.domain_recon(domain)
                input("Нажмите Enter...")
                
            elif choice == '02':
                domain = input("Домен: ")
                self.find_subdomains(domain)
                input("Нажмите Enter...")
                
            elif choice == '03':
                target = input("Целевой IP: ")
                self.port_scan_advanced(target)
                input("Нажмите Enter...")
                
            elif choice == '04':
                query = input("Поисковый запрос: ")
                self.shodan_search(query)
                input("Нажмите Enter...")
                
            elif choice == '00':
                break
            else:
                print(f"{Fore.RED}Неверный выбор!{Style.RESET_ALL}")
