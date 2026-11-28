@echo off
rem Cria uma versao do jogo que roda SEM Python instalado (para levar em pendrive).
rem Resultado: pasta dist\A_Jornada_de_Leo com o arquivo A_Jornada_de_Leo.exe
cd /d "%~dp0"
python -m pip install pyinstaller
if errorlevel 1 goto erro
python -m PyInstaller --noconfirm --windowed --name A_Jornada_de_Leo main.py
if errorlevel 1 goto erro
xcopy /E /I /Y assets dist\A_Jornada_de_Leo\assets >nul
xcopy /E /I /Y levels dist\A_Jornada_de_Leo\levels >nul
echo.
echo Pronto! Copie a pasta dist\A_Jornada_de_Leo inteira para o pendrive.
echo Para jogar, abra A_Jornada_de_Leo.exe dentro dela.
pause
exit /b 0
:erro
echo.
echo Nao foi possivel criar o executavel. Copie o texto acima e envie para analise.
pause
