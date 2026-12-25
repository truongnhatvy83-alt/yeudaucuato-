@echo off
cd /d "%~dp0"
py -m pip install --upgrade pygbag pygame-ce
py -m pygbag --build --ume_block=0 .
echo.
echo If the build succeeded, the website files are in build\web
pause
