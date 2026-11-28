@echo off
rem Gera a versao do jogo que roda no NAVEGADOR (usa a ferramenta pygbag).
rem Resultado: web_build\jogo_web.zip, pronto para enviar ao itch.io como jogo HTML.
cd /d "%~dp0"
python -m pip install pygbag
if errorlevel 1 goto erro
if exist web_build rmdir /S /Q web_build
mkdir web_build\a_jornada_de_leo
copy main.py web_build\a_jornada_de_leo\ >nul
xcopy /E /I /Y src web_build\a_jornada_de_leo\src >nul
xcopy /E /I /Y assets web_build\a_jornada_de_leo\assets >nul
xcopy /E /I /Y levels web_build\a_jornada_de_leo\levels >nul
if exist web_build\a_jornada_de_leo\src\__pycache__ rmdir /S /Q web_build\a_jornada_de_leo\src\__pycache__
python -m pygbag --build --title "A Jornada de Leo" web_build\a_jornada_de_leo
if errorlevel 1 goto erro
powershell -NoProfile -Command "Compress-Archive -Path 'web_build\a_jornada_de_leo\build\web\*' -DestinationPath 'web_build\jogo_web.zip' -Force"
if errorlevel 1 goto erro
echo.
echo Pronto! Arquivo para publicar: web_build\jogo_web.zip
echo.
echo Agora o jogo sera aberto no seu navegador para teste (http://localhost:8000).
echo Se a pagina abrir vazia, espere alguns segundos e aperte F5.
echo Para encerrar o teste, feche esta janela.
pause
start "" cmd /c "timeout /t 10 >nul & start http://localhost:8000"
python -m pygbag --title "A Jornada de Leo" web_build\a_jornada_de_leo
exit /b 0
:erro
echo.
echo Nao foi possivel gerar a versao web. Copie o texto acima e envie para analise.
pause
