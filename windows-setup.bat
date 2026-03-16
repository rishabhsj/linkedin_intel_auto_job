@echo off
echo ============================================================
echo  LinkedIntel — Windows Setup
echo  Auto-installs ChromeDriver for your Chrome version
echo ============================================================
echo.

REM Check Python is available
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python not found. Please install Python 3.10+ and add to PATH.
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [OK] Python found.

REM Install all pip dependencies
echo.
echo Installing Python dependencies...
pip install undetected-chromedriver selenium pyautogui setuptools openai flask flask-cors requests schedule
IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] pip install failed. Please check your internet connection.
    pause
    exit /b 1
)
echo [OK] Dependencies installed.

REM Create required directories
echo.
echo Creating folder structure...
if not exist "all resumes\default" mkdir "all resumes\default"
echo [OK] Folders created.

REM Done
echo.
echo ============================================================
echo  Setup complete!
echo.
echo  Next steps:
echo    1. Add your resume PDF to: "all resumes\default\resume.pdf"
echo    2. Edit config\secrets.py  — add LinkedIn credentials
echo    3. Edit config\personals.py — fill in your details
echo    4. Edit config\search.py   — set your job search terms
echo    5. Run: python runAiBot.py
echo    6. Dashboard: python app.py  then open http://localhost:5000
echo ============================================================
pause
