@echo off
rem Duplo clique para jogar (precisa do Python e do pygame-ce instalados).
cd /d "%~dp0"
python main.py
if errorlevel 1 pause
