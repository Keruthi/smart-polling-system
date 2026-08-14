@echo off
echo ============================================
echo  Smart Polling System - Installer
echo ============================================
echo.

echo Checking Python...
python --version 2>NUL
if %errorlevel% NEQ 0 (
    echo ERROR: Python not found. Install Python 3.9+ from python.org
    pause
    exit /b 1
)

echo.
echo Installing dependencies...
echo (This may take several minutes for dlib/face_recognition)
echo.

pip install cmake
pip install dlib
pip install face-recognition
pip install opencv-python
pip install Pillow
pip install numpy
pip install python-docx
pip install PyMuPDF

echo.
echo ============================================
echo  Installation Complete!
echo  Run: python main.py
echo ============================================
pause
