@echo off
cd /d "%~dp0"
title Fechar o Painel Vibe Pet
set PY=python
where py >nul 2>nul && set PY=py

set PORTA=8766
for /f %%a in ('%PY% -c "import json;print(json.load(open('marca.json',encoding='utf-8')).get('porta',8766))" 2^>nul') do set PORTA=%%a

set ACHOU=nao
for /f "tokens=5" %%p in ('netstat -ano -p tcp ^| findstr /c:"LISTENING" ^| findstr /c:":%PORTA% "') do (
  set ACHOU=sim
  taskkill /f /pid %%p >nul 2>nul
)
if "%ACHOU%"=="sim" (
  echo Painel fechado. Agora pode abrir o iniciar.bat de novo.
) else (
  echo Nao havia nenhum painel aberto na porta %PORTA%.
)
echo.
pause
