@echo off
setlocal
cd /d "%SystemRoot%\System32"
python.exe -I -S -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>nul
if not errorlevel 1 (
  python.exe -I -S "%~dp0gamestick.py"
  goto done
)
py.exe -3 -I -S -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>nul
if not errorlevel 1 (
  py.exe -3 -I -S "%~dp0gamestick.py"
  goto done
)
echo Install Python 3.10 or later and enable the python or py command.
:done
pause
