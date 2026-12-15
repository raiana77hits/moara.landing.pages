@echo off
setlocal
title Verificacao de seguranca do ambiente de TESTE (dados ficticios)
rem =====================================================================================
rem  TESTE SEGURO NO WINDOWS. Nao usa dados reais.
rem  - Copia SO o codigo (painel.py, static, ferramentas, iniciar-teste.bat) para uma pasta
rem    temporaria nova. Nunca copia banco.db, config.json, dados, fotos ou backups.
rem  - Monta um computador "hostil" de mentira: modo real, chaves ficticias, host aberto,
rem    pasta de backup externa de mentira.
rem  - Roda o iniciar-teste.bat nessa pasta e confere que o painel mesmo assim fica em modo
rem    teste, sem chaves, sem internet, so com dados ficticios e sem gravar fora da pasta.
rem  Nada aqui chama iFood, 99Food, Nuvemshop ou qualquer loja.
rem =====================================================================================
set DEST=%TEMP%\rayintegration-verificacao-%RANDOM%%RANDOM%
mkdir "%DEST%" || goto erro
copy /y "%~dp0painel.py" "%DEST%\" >nul || goto erro
copy /y "%~dp0iniciar-teste.bat" "%DEST%\" >nul || goto erro
xcopy "%~dp0static" "%DEST%\static\" /e /i /q >nul || goto erro
xcopy "%~dp0ferramentas" "%DEST%\ferramentas\" /e /i /q >nul || goto erro
rem --- computador "hostil" de mentira (tudo ficticio) ---
set PAINEL_MODO=real
set NUVEMSHOP_ACCESS_TOKEN=ficticio-token-do-computador
set NUVEMSHOP_STORE_ID=ficticio-loja
set IFOOD_CLIENT_ID=ficticio-id-do-computador
set IFOOD_CLIENT_SECRET=ficticio-segredo-do-computador
set PAINEL_SENHA=ficticio-senha
set PAINEL_HOST=0.0.0.0
set PAINEL_BACKUP_EXTRA=%TEMP%\rayintegration-ISTO-NAO-PODE-SER-CRIADO-%RANDOM%
set PAINEL_DB=%DEST%\isca\banco.db
set PAINEL_CONFIG=%DEST%\isca\config.json
cd /d "%DEST%"
call iniciar-teste.bat /verificar
set RESULTADO=%errorlevel%
if exist "%PAINEL_BACKUP_EXTRA%" (
  echo FALHA - a pasta de backup externo de mentira foi criada: o modo teste gravou fora da pasta de teste.
  set RESULTADO=1
)
echo.
if "%RESULTADO%"=="0" (
  echo ===== TUDO CERTO: o ambiente de teste e seguro. =====
) else (
  echo ===== FALHOU: nao use o ambiente de teste. Mande este resultado para a Humanize. =====
)
echo Relatorio em: %DEST%\dados-teste\verificacao.txt
echo Pode apagar a pasta %DEST% quando quiser.
pause
exit /b %RESULTADO%

:erro
echo Nao foi possivel preparar a verificacao. Nada foi alterado.
pause
exit /b 1
