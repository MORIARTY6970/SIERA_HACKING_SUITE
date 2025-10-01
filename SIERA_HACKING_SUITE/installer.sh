#!/bin/bash
# installer.sh - Установщик SIERA для Linux

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                   SIERA Hacking Suite v9.0                    ║"
echo "║                 Advanced Penetration Testing                  ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Проверка прав root
if [ "$EUID" -ne 0 ]; then
    echo "[ERROR] Запустите установщик с правами root: sudo ./installer.sh"
    exit 1
fi

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Функции для вывода
print_info() {
    echo -e "${CYAN}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Переменные
INSTALL_DIR="/opt/siera"
BIN_DIR="/usr/local/bin"
CONFIG_DIR="/etc/siera"

print_info "Начало установки SIERA Hacking Suite..."

# Обновление системы
print_info "Обновление пакетов системы..."
apt-get update && apt-get upgrade -y

# Установка зависимостей
print_info "Установка системных зависимостей..."
apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    nmap \
    wireshark \
    tshark \
    net-tools \
    tor \
    proxychains \
    build-essential \
    libssl-dev \
    libffi-dev \
    python3-dev

# Создание директорий
print_info "Создание структуры директорий..."
mkdir -p $INSTALL_DIR
mkdir -p $CONFIG_DIR
mkdir -p $INSTALL_DIR/logs
mkdir -p $INSTALL_DIR/temp
mkdir -p $INSTALL_DIR/resources

# Копирование файлов
print_info "Копирование файлов системы..."
cp -r core/ $INSTALL_DIR/
cp -r modules/ $INSTALL_DIR/
cp -r payloads/ $INSTALL_DIR/
cp -r resources/ $INSTALL_DIR/
cp siera_main.py $INSTALL_DIR/
cp siera_config.json $INSTALL_DIR/
cp requirements.txt $INSTALL_DIR/

# Создание виртуального окружения Python
print_info "Создание виртуального окружения Python..."
python3 -m venv $INSTALL_DIR/venv

# Активация виртуального окружения и установка Python зависимостей
print_info "Установка Python зависимостей..."
$INSTALL_DIR/venv/bin/pip install --upgrade pip
$INSTALL_DIR/venv/bin/pip install -r $INSTALL_DIR/requirements.txt

# Создание конфигурационных файлов
print_info "Настройка конфигурации..."
cat > $CONFIG_DIR/siera.conf << EOF
# Конфигурация SIERA Hacking Suite
[system]
install_dir = $INSTALL_DIR
log_level = INFO
auto_update = true

[security]
tor_enabled = true
proxychains_enabled = true
stealth_mode = true

[directories]
logs = $INSTALL_DIR/logs
temp = $INSTALL_DIR/temp
resources = $INSTALL_DIR/resources
EOF

# Создание файла службы systemd
print_info "Создание службы systemd..."
cat > /etc/systemd/system/siera.service << EOF
[Unit]
Description=SIERA Hacking Suite Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$INSTALL_DIR
ExecStart=$INSTALL_DIR/venv/bin/python3 $INSTALL_DIR/siera_main.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Создание исполняемого файла
print_info "Создание исполняемого файла..."
cat > $BIN_DIR/siera << EOF
#!/bin/bash
cd $INSTALL_DIR
source venv/bin/activate
python3 siera_main.py "\$@"
EOF

chmod +x $BIN_DIR/siera

# Настройка прав
print_info "Настройка прав доступа..."
chown -R root:root $INSTALL_DIR
chmod -R 755 $INSTALL_DIR
chmod 600 $CONFIG_DIR/siera.conf

# Настройка Tor
print_info "Настройка Tor..."
if systemctl is-active --quiet tor; then
    print_info "Tor уже запущен"
else
    systemctl start tor
    systemctl enable tor
fi

# Добавление в исключения фаервола
print_info "Настройка фаервола..."
if command -v ufw >/dev/null 2>&1; then
    ufw allow out 9050/tcp comment "SIERA Tor"
    ufw allow out 9051/tcp comment "SIERA Tor Control"
fi

# Создание пользователя для SIERA (опционально)
print_info "Создание системного пользователя..."
if ! id "siera" &>/dev/null; then
    useradd -r -s /bin/false -d $INSTALL_DIR siera
    chown -R siera:siera $INSTALL_DIR
fi

# Запуск служб
print_info "Запуск служб..."
systemctl daemon-reload
systemctl enable siera.service

# Финальная настройка
print_info "Выполнение финальных настроек..."
# Создание файла обновления
cat > $INSTALL_DIR/update_siera.sh << EOF
#!/bin/bash
echo "Обновление SIERA Hacking Suite..."
cd $INSTALL_DIR
git pull origin master
$INSTALL_DIR/venv/bin/pip install -r requirements.txt
systemctl restart siera
echo "Обновление завершено!"
EOF

chmod +x $INSTALL_DIR/update_siera.sh

# Создание скрипта удаления
cat > $INSTALL_DIR/uninstall_siera.sh << EOF
#!/bin/bash
echo "Удаление SIERA Hacking Suite..."
systemctl stop siera
systemctl disable siera
rm -f /etc/systemd/system/siera.service
rm -f $BIN_DIR/siera
rm -rf $INSTALL_DIR
rm -rf $CONFIG_DIR
userdel siera 2>/dev/null
echo "SIERA полностью удалена!"
EOF

chmod +x $INSTALL_DIR/uninstall_siera.sh

# Проверка установки
print_info "Проверка установки..."
if [ -f "$BIN_DIR/siera" ] && [ -d "$INSTALL_DIR" ]; then
    print_success "SIERA Hacking Suite успешно установлена!"
    echo ""
    echo -e "${GREEN}╔════════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                    УСТАНОВКА ЗАВЕРШЕНА                       ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${CYAN}Доступные команды:${NC}"
    echo -e "  Запуск SIERA: ${YELLOW}siera${NC}"
    echo -e "  Запуск службы: ${YELLOW}systemctl start siera${NC}"
    echo -e "  Остановка службы: ${YELLOW}systemctl stop siera${NC}"
    echo -e "  Обновление: ${YELLOW}$INSTALL_DIR/update_siera.sh${NC}"
    echo -e "  Удаление: ${YELLOW}$INSTALL_DIR/uninstall_siera.sh${NC}"
    echo ""
    echo -e "${CYAN}Директории:${NC}"
    echo -e "  Установка: ${YELLOW}$INSTALL_DIR${NC}"
    echo -e "  Конфигурация: ${YELLOW}$CONFIG_DIR${NC}"
    echo -e "  Логи: ${YELLOW}$INSTALL_DIR/logs${NC}"
    echo ""
    echo -e "${YELLOW}[ВНИМАНИЕ] Используйте только в образовательных целях!${NC}"
else
    print_error "Ошибка установки!"
    exit 1
fi

# Запуск начальной проверки
print_info "Выполнение начальной проверки системы..."
cd $INSTALL_DIR
$INSTALL_DIR/venv/bin/python3 -c "
import sys
sys.path.append('$INSTALL_DIR')
from utils.helpers import check_dependencies
missing = check_dependencies()
if missing:
    print('Отсутствующие зависимости:', missing)
else:
    print('Все зависимости установлены корректно')
"

echo ""
print_success "Установка завершена успешно!"
