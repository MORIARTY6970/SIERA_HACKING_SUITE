@echo off
chcp 65001 >nul
title SIERA Hacking Suite Installer

echo.
echo ███████╗██╗███████╗██████╗  █████╗ 
echo ██╔════╝██║██╔════╝██╔══██╗██╔══██╗
echo ███████╗██║█████╗  ██████╔╝███████║
echo ╚════██║██║██╔══╝  ██╔══██╗██╔══██║
echo ███████║██║███████╗██║  ██║██║  ██║
echo ╚══════╝╚═╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝
echo.
echo SIERA Hacking Suite v9.0 Installation
echo.

:: Проверка прав администратора
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Требуются права администратора!
    pause
    exit /b 1
)

:: Создание директорий
echo [*] Создание структуры директорий...
if not exist "C:\SIERA" mkdir "C:\SIERA"
mkdir "C:\SIERA\core"
mkdir "C:\SIERA\modules" 
mkdir "C:\SIERA\payloads"
mkdir "C:\SIERA\resources"
mkdir "C:\SIERA\logs"

:: Копирование файлов
echo [*] Копирование файлов системы...
xcopy "core\*" "C:\SIERA\core\" /E /Y /Q
xcopy "modules\*" "C:\SIERA\modules\" /E /Y /Q
xcopy "resources\*" "C:\SIERA\resources\" /E /Y /Q

:: Установка Python зависимостей
echo [*] Установка зависимостей Python...
pip install -r requirements.txt

:: Создание ярлыка
echo [*] Создание ярлыка...
echo Set WshShell = CreateObject("WScript.Shell") > "%TEMP%\create_shortcut.vbs"
echo Set shortcut = WshShell.CreateShortcut("%PUBLIC%\Desktop\SIERA.lnk") >> "%TEMP%\create_shortcut.vbs"
echo shortcut.TargetPath = "C:\SIERA\siera_main.py" >> "%TEMP%\create_shortcut.vbs"
echo shortcut.WorkingDirectory = "C:\SIERA" >> "%TEMP%\create_shortcut.vbs"
echo shortcut.Save >> "%TEMP%\create_shortcut.vbs"
cscript //nologo "%TEMP%\create_shortcut.vbs"
del "%TEMP%\create_shortcut.vbs"

:: Скрытие директории
attrib +s +h "C:\SIERA" /s /d

echo.
echo [SUCCESS] SIERA Hacking Suite успешно установлена!
echo [INFO] Ярлык создан на рабочем столе
echo.
pause
