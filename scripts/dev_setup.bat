@echo off
REM Development setup script for demand-ts-generators
REM Usage: run from repository root in cmd.exe: scripts\dev_setup.bat

SET VENV_DIR=.venv

REM Step 0: Ensure we're running in cmd.exe (not Powershell)
if "%COMSPEC%"=="" (
    echo This script expects cmd.exe.
)

REM Step 1: Remove broken virtual environment if pyvenv.cfg missing
REM If venv exists but missing pyvenv.cfg or activation, attempt forced removal
if exist %VENV_DIR% (
    if not exist %VENV_DIR%\pyvenv.cfg (
        echo Found broken virtual environment (missing pyvenv.cfg), removing...
        attrib -r -s -h /s /d %VENV_DIR% 2>nul
        powershell -NoProfile -Command "Remove-Item -LiteralPath '%cd%\\%VENV_DIR%' -Recurse -Force" 2>nul
        if exist %VENV_DIR% (
            echo PowerShell removal did not remove all files, attempting rmdir...
            rmdir /s /q %VENV_DIR% 2>nul
        )
    ) else if not exist %VENV_DIR%\Scripts\activate.bat (
        echo Virtual environment missing activation script, removing to recreate...
        attrib -r -s -h /s /d %VENV_DIR% 2>nul
        powershell -NoProfile -Command "Remove-Item -LiteralPath '%cd%\\%VENV_DIR%' -Recurse -Force" 2>nul
        if exist %VENV_DIR% (
            rmdir /s /q %VENV_DIR% 2>nul
        )
    )
)

REM Step 2: Create virtual environment if it doesn't exist
if not exist %VENV_DIR% (
    echo Creating virtual environment...
    uv venv
    REM If uv venv produced a minimal env without activation scripts, try python -m venv fallback
    if not exist %VENV_DIR%\Scripts\activate.bat (
        echo uv venv did not produce activation scripts; creating venv with python -m venv
        if exist %VENV_DIR% (
            attrib -r -s -h /s /d %VENV_DIR% 2>nul
            powershell -NoProfile -Command "Remove-Item -LiteralPath '%cd%\\%VENV_DIR%' -Recurse -Force" 2>nul
        )
        python -m venv %VENV_DIR%
    )
) else (
    echo Virtual environment already exists.
)

REM Step 3: Activate virtual environment (batch activation)
REM Verify activation script exists; if not, try to recreate venv once
if not exist %VENV_DIR%\Scripts\activate.bat (
    echo Activation script not found. Attempting to recreate virtual environment...
    if exist %VENV_DIR% (
        attrib -r -s -h /s /d %VENV_DIR% 2>nul
        powershell -NoProfile -Command "Remove-Item -LiteralPath '%cd%\\%VENV_DIR%' -Recurse -Force" 2>nul
        if exist %VENV_DIR% rmdir /s /q %VENV_DIR% 2>nul
    )
    uv venv
)

if exist %VENV_DIR%\Scripts\activate.bat (
    call "%VENV_DIR%\Scripts\activate.bat"
) else (
    echo Could not find activation script: %VENV_DIR%\Scripts\activate.bat
    echo Ensure the virtual environment was created successfully or run `uv venv` manually.
    exit /b 1
)

REM Step 4: Upgrade pip via uv and install project + notebook extras
uv pip install --upgrade pip
uv pip install -e .[notebooks]

REM Step 5: Ensure ipykernel is installed via uv, then register kernel using venv python
uv pip install ipykernel
%VENV_DIR%\Scripts\python.exe -m ipykernel install --user --name demand-ts-generators --display-name "Python (demand-ts-generators)"

echo.
echo Development environment setup complete.
echo To activate the environment in a new shell, run:
echo     %VENV_DIR%\Scripts\activate.bat
echo To start Jupyter Notebook/Lab, run:
echo     jupyter notebook
echo or
echo     jupyter lab
