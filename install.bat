@echo off
REM Script de instalación automática para VITALIX PoC
REM Requiere Python 3.9+ en el PATH

echo.
echo ╔════════════════════════════════════════════════════════╗
echo ║         VITALIX PoC - Setup Automático                ║
echo ╚════════════════════════════════════════════════════════╝
echo.

REM Verificar que Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python no está instalado o no está en el PATH
    echo.
    echo Descargá Python desde: https://www.python.org/downloads/
    echo Durante la instalación, marca: "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo ✅ Python encontrado
echo.

REM Instalar pip
echo 🔄 Actualizando pip...
python -m pip install --upgrade pip >nul 2>&1

REM Instalar dependencias
echo 🔄 Instalando dependencias de VITALIX...
pip install -r requirements.txt

if errorlevel 1 (
    echo ❌ ERROR durante la instalación de dependencias
    pause
    exit /b 1
)

echo.
echo ╔════════════════════════════════════════════════════════╗
echo ║           ✅ Setup completado exitosamente            ║
echo ╚════════════════════════════════════════════════════════╝
echo.
echo 📝 PRÓXIMOS PASOS:
echo.
echo 1. Obtén tu API Key de OpenAI:
echo    https://platform.openai.com/api-keys
echo.
echo 2. En PowerShell, configura la clave:
echo    $env:OPENAI_API_KEY="sk-tu-clave-aqui"
echo.
echo 3. Ejecuta el test:
echo    python vitalix_poc.py --test
echo.
echo 4. Inicia el chat interactivo:
echo    python vitalix_poc.py
echo.
pause
