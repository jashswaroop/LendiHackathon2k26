@echo off
REM MedSimplify — Phase 1A Setup Script
REM Run this from D:\LendiHackathon2k26\medsimplify\
REM REQUIRES: ~3GB free space on C: (or redirect TEMP to D:)

echo ============================================================
echo  MedSimplify — Dependency Installation Script
echo  Run from: D:\LendiHackathon2k26\medsimplify\
echo ============================================================

REM Redirect pip temp to D drive to save C: space
set TEMP=D:\tmp_pip
set TMP=D:\tmp_pip
mkdir D:\tmp_pip 2>nul
mkdir D:\pip_cache 2>nul

echo.
echo [1/6] Installing AI Core (Gemini)...
pip install google-generativeai python-dotenv --cache-dir D:\pip_cache -q
if %ERRORLEVEL% NEQ 0 echo WARNING: Step 1 had errors

echo.
echo [2/6] Installing TTS (edge-tts)...
pip install edge-tts pydub --cache-dir D:\pip_cache -q
if %ERRORLEVEL% NEQ 0 echo WARNING: Step 2 had errors

echo.
echo [3/6] Installing Translation (deep-translator)...
pip install deep-translator --cache-dir D:\pip_cache -q
if %ERRORLEVEL% NEQ 0 echo WARNING: Step 3 had errors

echo.
echo [4/6] Installing OCR (EasyOCR + pdf2image + pillow)...
pip install easyocr pdf2image pillow opencv-python-headless --cache-dir D:\pip_cache -q
if %ERRORLEVEL% NEQ 0 echo WARNING: Step 4 had errors (easyocr is large, ~500MB)

echo.
echo [5/6] Installing FastAPI Backend...
pip install fastapi uvicorn[standard] python-multipart aiofiles httpx python-jose[cryptography] passlib[bcrypt] pydantic --cache-dir D:\pip_cache -q
if %ERRORLEVEL% NEQ 0 echo WARNING: Step 5 had errors

echo.
echo [6/6] Installing Database + Cache + Utils...
pip install psycopg2-binary sqlalchemy alembic redis tiktoken reportlab --cache-dir D:\pip_cache -q
if %ERRORLEVEL% NEQ 0 echo WARNING: Step 6 had errors

echo.
echo [OPTIONAL] Tesseract Fallback OCR:
echo   Download from: https://github.com/UB-Mannheim/tesseract/wiki
echo   Install, then add to PATH

echo.
echo ============================================================
echo  Verifying installation...
echo ============================================================
python -c "import google.generativeai; print('OK: google-generativeai')"
python -c "import edge_tts; print('OK: edge-tts')"
python -c "import deep_translator; print('OK: deep-translator')"
python -c "import easyocr; print('OK: easyocr')"
python -c "import fastapi; print('OK: fastapi')"

echo.
echo ============================================================
echo  Run the API test:  python tests\test_apis.py
echo ============================================================
pause
