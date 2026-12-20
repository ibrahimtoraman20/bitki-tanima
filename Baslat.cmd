@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv || goto hata
)
".venv\Scripts\python.exe" -c "import torch, torchvision, PIL" >nul 2>&1
if errorlevel 1 (
    echo Ilk kurulum yapiliyor. Internet baglantisi gerekiyor.
    ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --no-cache-dir pip==25.3 || goto hata
    ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --no-cache-dir -r requirements.txt || goto hata
)
".venv\Scripts\python.exe" main.py || goto hata
exit /b 0
:hata
echo Kurulum veya baslatma basarisiz. Python 3.11 kurulumunu kontrol edin.
pause
exit /b 1
