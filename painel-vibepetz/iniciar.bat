@echo off
cd /d "%~dp0"
title Painel Vibe Pet
set PY=python
where py >nul 2>nul && set PY=py

rem Descobre a porta deste painel (vem do marca.json)
set PORTA=8766
for /f %%a in ('%PY% -c "import json;print(json.load(open('marca.json',encoding='utf-8')).get('porta',8766))" 2^>nul') do set PORTA=%%a

rem Se um painel antigo ainda estiver segurando essa porta, fecha ele.
rem Sem isso, depois de atualizar os arquivos o painel velho continua respondendo.
for /f "tokens=5" %%p in ('netstat -ano -p tcp ^| findstr /c:"LISTENING" ^| findstr /c:":%PORTA% "') do (
  echo Havia um painel antigo aberto na porta %PORTA%. Fechando ele primeiro...
  taskkill /f /pid %%p >nul 2>nul
)

%PY% painel.py
if errorlevel 1 (
  echo.
  echo Nao consegui abrir o painel. Confira se o Python esta instalado: https://www.python.org/downloads/
  pause
)
