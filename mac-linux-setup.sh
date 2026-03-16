#!/bin/bash
echo "============================================================"
echo " LinkedIntel — Mac/Linux Setup"
echo "============================================================"
echo ""

# Check Python version
PYTHON_CMD=""
if command -v python3 &>/dev/null; then
    PYTHON_CMD="python3"
elif command -v python &>/dev/null; then
    PYTHON_CMD="python"
else
    echo "[ERROR] Python not found. Install Python 3.10+ first."
    echo "  Mac:   brew install python"
    echo "  Linux: sudo apt install python3 python3-pip"
    exit 1
fi

PYTHON_VER=$($PYTHON_CMD -c "import sys; print(sys.version_info.major * 10 + sys.version_info.minor)")
if [ "$PYTHON_VER" -lt "310" ]; then
    echo "[ERROR] Python 3.10+ required. Found: $($PYTHON_CMD --version)"
    exit 1
fi
echo "[OK] $($PYTHON_CMD --version)"

# Install dependencies
echo ""
echo "Installing Python dependencies..."
$PYTHON_CMD -m pip install --upgrade pip
$PYTHON_CMD -m pip install undetected-chromedriver selenium pyautogui setuptools \
    openai flask flask-cors requests schedule

if [ $? -ne 0 ]; then
    echo "[ERROR] pip install failed. Check your internet connection."
    exit 1
fi
echo "[OK] Dependencies installed."

# Create directories
echo ""
echo "Creating folder structure..."
mkdir -p "all resumes/default"
echo "[OK] Folders created."

# Make this script executable going forward
chmod +x setup/mac-linux-setup.sh 2>/dev/null

echo ""
echo "============================================================"
echo " Setup complete!"
echo ""
echo " Next steps:"
echo "   1. Add resume PDF to:  all resumes/default/resume.pdf"
echo "   2. Edit config/secrets.py   — LinkedIn credentials"
echo "   3. Edit config/personals.py — your personal details"
echo "   4. Edit config/search.py    — job search terms & filters"
echo "   5. Run bot:       python3 runAiBot.py"
echo "   6. Run dashboard: python3 app.py"
echo "      Then open:     http://localhost:5000"
echo "============================================================"
