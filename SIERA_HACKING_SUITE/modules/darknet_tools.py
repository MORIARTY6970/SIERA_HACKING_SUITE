# modules/darknet_tools.py
import requests
import socket
import stem
from stem.control import Controller
from stem import Signal
from colorama import Fore, Style
import time

class DarknetSuite:
    def __init__(self):
        self.tor_proxy = {
            'http': 'socks5h://127.0.0.1:9050',
            'https': 'socks5h://127.0.0.1:9050'
        }
        self.onion_sites = {
            'search_engines': [
                'http://search7mrcgumg4e2a7n2h2xfgkf7kvyq4veygjbue2j4vmycfqxgvid.onion',
                'http://grams7enufi7jmdl.onion',
                'http://hss3uro2hsxfogfq.onion'
            ],
            'markets': [
                'http://alphabay522szl32u4ci5e3iokdsyth56ei7rwngr2o7yf4n3ug4l2yd.onion',
                'http://berlusconi222kksm4m7u2pmcl5towbjb2w3jwbsdc7zkq7yk4qd6ypaid.onion'
            ],
            'forums': [
                'http://dreadditevelidot.onion',
                'http://thehub757gcof2f3.onion'
            ]
        }
    
    def check_tor_connection(self):
        """Проверка подключения к Tor"""
        try:
            response = requests.get('http://check.torproject.org', 
                                  proxies=self.tor_proxy, timeout=30)
            if 'Congratulations' in response.text:
                print(f"{Fore.GREEN}[+] Tor подключение активно{Style.RESET_ALL}")
                return True
            else:
                print(f"{Fore.RED}[-] Tor не работает{Style.RESET_ALL}")
                return False
        except:
            print(f"{Fore.RED}[-] Не удалось подключиться к Tor{Style.RESET_ALL}")
            return False
    
    def renew_tor_identity(self):
        """Смена Tor идентичности"""
        try:
            with Controller.from_port(port=9051) as controller:
                controller.authenticate()
                controller.signal(Signal.NEWNYM)
                print(f"{Fore.GREEN}[+] Tor идентичность обновлена{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[-] Ошибка смены идентичности: {e}{Style.RESET_ALL}")
    
    def darknet_search(self, query, category='all'):
        """Поиск в даркнете"""
        if not self.check_tor_connection():
            return
        
        print(f"{Fore.YELLOW}[+] Поиск '{query}' в даркнете...{Style.RESET_ALL}")
        
        sites_to_search = []
        if category == 'all':
            for category_sites in self.onion_sites.values():
                sites_to_search.extend(category_sites)
        else:
            sites_to_search = self.onion_sites.get(category, [])
        
        found_results = []
        for site in sites_to_search:
            try:
                search_url = f"{site}/search?q={query}"
                response = requests.get(search_url, 
                                      proxies=self.tor_proxy, 
                                      timeout=30)
                
                if response.status_code == 200:
                    # Простой парсинг результатов
                    if query.lower() in response.text.lower():
                        found_results.append(site)
                        print(f"{Fore.GREEN}[+] Найдено на: {site}{Style.RESET_ALL}")
                        
                        # Поиск onion ссылок в ответе
                        import re
                        onions = re.findall(r'[a-z2-7]{16,56}\.onion', response.text)
                        for onion in set(onions):
                            print(f"    {onion}")
                
                time.sleep(2)  # Задержка между запросами
                
            except Exception as e:
                continue
        
        return found_results
    
    def scan_onion_site(self, onion_url):
        """Сканирование onion сайта"""
        if not onion_url.startswith('http'):
            onion_url = 'http://' + onion_url
            
        print(f"{Fore.YELLOW}[+] Сканирование {onion_url}{Style.RESET_ALL}")
        
        try:
            response = requests.get(onion_url, 
                                  proxies=self.tor_proxy, 
                                  timeout=30)
            
            if response.status_code == 200:
                print(f"{Fore.GREEN}[+] Сайт доступен{Style.RESET_ALL}")
                
                # Базовая информация
                print(f"    Размер: {len(response.text)} байт")
                print(f"    Заголовки: {dict(response.headers)}")
                
                # Поиск интересных данных
                interesting_keywords = [
                    'password', 'login', 'admin', 'bitcoin', 'wallet',
                    'drug', 'weapon', 'exploit', 'database', 'credit card'
                ]
                
                found_keywords = []
                for keyword in interesting_keywords:
                    if keyword in response.text.lower():
                        found_keywords.append(keyword)
                
                if found_keywords:
                    print(f"{Fore.RED}[!] Найдены ключевые слова: {', '.join(found_keywords)}{Style.RESET_ALL}")
                
                return response.text
            else:
                print(f"{Fore.RED}[-] Сайт недоступен: {response.status_code}{Style.RESET_ALL}")
                
        except Exception as e:
            print(f"{Fore.RED}[-] Ошибка сканирования: {e}{Style.RESET_ALL}")
    
    def darknet_menu(self):
        """Меню даркнет инструментов"""
        while True:
            print(f'''
{Fore.MAGENTA}ДАРКНЕТ ИНСТРУМЕНТЫ SIERA{Style.RESET_ALL}

{Fore.GREEN}[01]{Style.RESET_ALL} Проверить подключение Tor
{Fore.GREEN}[02]{Style.RESET_ALL} Сменить идентичность Tor
{Fore.GREEN}[03]{Style.RESET_ALL} Поиск в даркнете
{Fore.GREEN}[04]{Style.RESET_ALL} Сканирование onion сайта
{Fore.GREEN}[05]{Style.RESET_ALL} Мониторинг даркнет форумов

{Fore.RED}[00]{Style.RESET_ALL} Назад
            ''')
            
            choice = input(f"{Fore.CYAN}Выберите инструмент:{Style.RESET_ALL} ")
            
            if choice == '01':
                self.check_tor_connection()
                input("Нажмите Enter...")
                
            elif choice == '02':
                self.renew_tor_identity()
                input("Нажмите Enter...")
                
            elif choice == '03':
                query = input("Поисковый запрос: ")
                category = input("Категория (all/search/markets/forums): ") or "all"
                self.darknet_search(query, category)
                input("Нажмите Enter...")
                
            elif choice == '04':
                onion_url = input("Onion URL: ")
                self.scan_onion_site(onion_url)
                input("Нажмите Enter...")
                
            elif choice == '00':
                break
            else:
                print(f"{Fore.RED}Неверный выбор!{Style.RESET_ALL}")
