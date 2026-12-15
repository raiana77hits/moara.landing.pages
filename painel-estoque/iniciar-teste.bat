@echo off
cd /d "%~dp0"
title Painel de Estoque - TESTE (dados ficticios, porta 8766)
rem =====================================================================================
rem  AMBIENTE DE TESTE. So dados FICTICIOS. Nao copia o banco real, nao le o config real,
rem  nao usa nenhuma senha ou chave de loja e nao fala com iFood, 99Food nem Nuvemshop.
rem  O painel de verdade (iniciar.bat, porta 8765) nao e tocado por este arquivo.
rem =====================================================================================
rem 1) Modo de teste OBRIGATORIO, sempre, nao importa o que ja estava configurado no Windows.
set PAINEL_MODO=teste
rem 2) Apaga qualquer chave de loja que exista nas variaveis do computador (so para esta janela).
set NUVEMSHOP_ACCESS_TOKEN=
set NUVEMSHOP_STORE_ID=
set NUVEMSHOP_USER_AGENT=
set NUVEMSHOP_API_BASE=
set IFOOD_CLIENT_ID=
set IFOOD_CLIENT_SECRET=
set IFOOD_MERCHANT_ID=
set IFOOD_TEST_CLIENT_ID=
set IFOOD_TEST_CLIENT_SECRET=
set IFOOD_API_BASE=
set N99_APP_ID=
set PAINEL_SENHA=
set PAINEL_BACKUP_EXTRA=
set PAINEL_HOST=127.0.0.1
rem 3) Banco e config SO da pasta dados-teste (fictícios).
if not exist dados-teste mkdir dados-teste
set PAINEL_DB=%~dp0dados-teste\banco.db
set PAINEL_CONFIG=%~dp0dados-teste\config.json
set PAINEL_PORTA=8766
set PY=python
where py >nul 2>nul && set PY=py
rem 4) Cria os produtos fictícios (recusa se a pasta tiver um banco que nao seja fictício).
%PY% ferramentas\criar_dados_ficticios.py "%~dp0dados-teste"
if errorlevel 1 (
  echo.
  echo Nao foi possivel preparar o ambiente de teste. Leia a mensagem acima.
  pause
  exit /b 1
)
if /i "%~1"=="/verificar" goto verificar
echo Abra: http://127.0.0.1:8766  (teste com dados ficticios; o painel mostra "TESTE" no alto)
%PY% painel.py
pause
exit /b 0

:verificar
rem Modo de verificacao de seguranca (usado por verificar-ambiente-windows.bat): nao abre o painel.
%PY% ferramentas\verificar_ambiente.py
exit /b %errorlevel%
