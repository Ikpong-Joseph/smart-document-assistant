@echo off
REM Setup script for RAG Document Assistant (Windows)
REM This script automates the environment setup process

echo =========================================
echo RAG Document Assistant - Setup Script
echo =========================================
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://www.python.org/
    pause
    exit /b 1
)
echo Python detected
echo.

REM Create virtual environment
echo Creating virtual environment...
if exist genai-document-assistant\ (
    echo Warning: Virtual environment already exists. Skipping creation.
) else (
    python -m venv genai-document-assistant
    echo Virtual environment created
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call genai-document-assistant\Scripts\activate.bat
echo Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip >nul 2>&1
echo Pip upgraded
echo.

REM Install dependencies
echo Installing dependencies...
echo This may take a few minutes...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed
echo.

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env
    echo .env file created
    echo WARNING: Please edit .env and add your API keys
) else (
    echo Warning: .env file already exists. Skipping creation.
)
echo.

REM Create necessary directories
echo Creating data directories...
if not exist data\vector_store mkdir data\vector_store
if not exist data\uploads mkdir data\uploads
echo Data directories created
echo.

REM Create Streamlit config
echo Creating Streamlit configuration...
if not exist .streamlit mkdir .streamlit
(
echo [server]
echo headless = true
echo port = 8501
echo enableCORS = false
echo enableXsrfProtection = true
echo.
echo [browser]
echo gatherUsageStats = false
echo.
echo [theme]
echo primaryColor = "#FF4B4B"
echo backgroundColor = "#FFFFFF"
echo secondaryBackgroundColor = "#F0F2F6"
echo textColor = "#262730"
echo font = "sans serif"
) > .streamlit\config.toml
echo Streamlit configuration created
echo.

echo =========================================
echo Setup complete!
echo =========================================
echo.
echo Next steps:
echo 1. Edit .env and add your OpenAI API key
echo 2. Activate the virtual environment: genai-document-assistant\Scripts\activate
echo 3. Run the application: streamlit run app.py
echo.
echo For more information, see README.md
echo.
pause
