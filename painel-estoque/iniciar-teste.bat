@echo off
cd /d "%~dp0"
title Painel de Estoque - COPIA DE TESTE (porta 8766)
rem Copia SEPARADA para testes: banco proprio, sem nenhuma senha/chave de loja, porta 8766.
rem Nada aqui chega no iFood, na 99 ou na Nuvemshop (nao ha chaves). O painel de verdade (porta 8765) nao muda.
if not exist dados-teste mkdir dados-teste
if not exist dados-teste\banco.db if exist banco.db copy /y banco.db dados-teste\banco.db >nul
if not exist dados-teste\config.json echo {} > dados-teste\config.json
set PAINEL_DB=%~dp0dados-teste\banco.db
set PAINEL_CONFIG=%~dp0dados-teste\config.json
set PAINEL_PORTA=8766
echo Abra: http://127.0.0.1:8766  (copia de teste, pode mexer a vontade)
where py >nul 2>nul && (py painel.py) || (python painel.py)
pause
