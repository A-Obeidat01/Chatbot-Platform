@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" goto setup
if not exist "demo\gradio_app.py" goto location
if /i "%~1"=="api" goto api

where ollama >nul 2>&1 || goto noollama
ollama list >nul 2>&1
if errorlevel 1 start "Chatbot Platform - Ollama" /min ollama serve
for /l %%I in (1,1,20) do (
    ollama list >nul 2>&1 && goto models
    timeout /t 1 /nobreak >nul
)
echo Ollama could not start. Open Ollama and try again.
goto failed

:models
for %%M in (qwen3:4b bge-m3) do (
    ollama show %%M >nul 2>&1 || (
        echo Missing model. Run: ollama pull %%M
        goto failed
    )
)
call :check_api && goto ui
start "Chatbot Platform - API" "%ComSpec%" /d /c call "%~f0" api
for /l %%I in (1,1,30) do (
    call :check_api && goto ui
    timeout /t 1 /nobreak >nul
)
echo The chatbot API did not start. Check its window and port 8000.
goto failed

:ui
"%PY%" -c "import requests,sys; sys.exit('DIGIXAI' not in str(requests.get('http://127.0.0.1:7860/config',timeout=2).json().get('title','')))" >nul 2>&1
if not errorlevel 1 (
    start "" "http://127.0.0.1:7860"
    exit /b 0
)
set "CHATBOT_OPEN_BROWSER=1"
"%PY%" demo\gradio_app.py
if errorlevel 1 goto failed
exit /b 0

:check_api
"%PY%" -c "import requests,sys; p=requests.get('http://127.0.0.1:8000/openapi.json',timeout=2).json()['paths']; sys.exit(not all(x in p for x in ['/education/chat','/finance/chat','/chat','/rag/chat']))" >nul 2>&1
exit /b %errorlevel%

:api
"%PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
if errorlevel 1 goto failed
exit /b 0

:setup
echo Create .venv and install requirements first. See README.md.
goto failed
:location
echo Place this file beside requirements.txt in the chatbot-platform root.
goto failed
:noollama
echo Install Ollama for Windows first. See README.md.
:failed
pause
exit /b 1
