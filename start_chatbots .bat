@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" goto setup
if not exist "demo\gradio_app.py" goto location
if not exist "app\main.py" goto location
if /i "%~1"=="api" goto api
if /i "%~1"=="ui" goto run_ui
set "UI_URL=http://127.0.0.1:7860/?__theme=light"

set "OLLAMA_HOST=http://127.0.0.1:11434"
where ollama.exe >nul 2>&1 || goto noollama
ollama list >nul 2>&1
if not errorlevel 1 goto models
start "Chatbot Platform - Ollama" /min ollama.exe serve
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
call :check_api
if not errorlevel 1 goto ui
call :port_in_use 8000
if not errorlevel 1 goto api_port_busy
start "Chatbot Platform - API" "%ComSpec%" /d /c call "%~f0" api
for /l %%I in (1,1,30) do (
    call :check_api && goto ui
    timeout /t 1 /nobreak >nul
)
echo The chatbot API did not start. Check its window and port 8000.
goto failed

:ui
call :check_ui
if not errorlevel 1 goto open_ui
call :port_in_use 7860
if not errorlevel 1 goto ui_port_busy
start "Chatbot Platform - Gradio" "%ComSpec%" /d /k call "%~f0" ui
for /l %%I in (1,1,45) do (
    call :check_ui
    if not errorlevel 1 goto open_ui
    timeout /t 1 /nobreak >nul
)
echo Gradio did not start. Check the Gradio console for the error.
goto failed

:open_ui
start "" "%UI_URL%"
exit /b 0

:run_ui
set "CHATBOT_OPEN_BROWSER=0"
"%PY%" demo\gradio_app.py
exit /b %errorlevel%

:check_api
"%PY%" -c "import requests,sys; p=requests.get('http://127.0.0.1:8000/openapi.json',timeout=2).json()['paths']; sys.exit(not all(x in p for x in ['/education/chat','/finance/chat','/chat','/rag/chat']))" >nul 2>&1
exit /b %errorlevel%

:check_ui
"%PY%" -c "import requests,sys; r=requests.get('http://127.0.0.1:7860/config',timeout=2); r.raise_for_status(); title=str(r.json().get('title','')).strip().casefold(); sys.exit(not (title=='obiedat chatbot platform' or title.startswith('digixai |')))" >nul 2>&1
exit /b %errorlevel%

:port_in_use
"%PY%" -c "import socket,sys; s=socket.socket(); s.settimeout(1); sys.exit(s.connect_ex(('127.0.0.1',int(sys.argv[1])))!=0)" "%~1" >nul 2>&1
exit /b %errorlevel%

:api_port_busy
echo Port 8000 is in use and the four expected API routes were not found.
echo Stop the process using port 8000 and run this launcher again.
goto failed

:ui_port_busy
echo Port 7860 is in use by another application.
echo Close the process using port 7860 and run this launcher again.
goto failed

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
