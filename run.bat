@echo off
setlocal

:: Check if venv folder exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo Failed to create virtual environment. Please make sure Python is installed.
        pause
        exit /b %errorlevel%
    )
    
    echo Activating environment and installing dependencies...
    call venv\Scripts\activate
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo Failed to install requirements.
        pause
        exit /b %errorlevel%
    )
) else (
    call venv\Scripts\activate
)

echo Starting the Alzheimer Disease Detection System...
python app.py

pause
