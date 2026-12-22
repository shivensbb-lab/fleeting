@echo off
rem Double-click this. It makes the MARA Unreal project next to the fleeting folder, builds it and opens it.
rem Safe to run again after a git pull: it refreshes the game code and data, and leaves your maps and settings alone.
setlocal
set "SCRIPT=%~dp0make_project.py"
where py >nul 2>nul && ( py -3 "%SCRIPT%" --build --open %* & goto done )
for /d %%E in ("%ProgramFiles%\Epic Games\UE_5*") do set "UEPY=%%E\Engine\Binaries\ThirdParty\Python3\Win64\python.exe"
if defined UEPY if exist "%UEPY%" ( "%UEPY%" "%SCRIPT%" --build --open %* & goto done )
where python >nul 2>nul && ( python "%SCRIPT%" --build --open %* & goto done )
echo No Python found. Install Unreal Engine 5.9 from the Epic Games Launcher first (it brings its own Python).
:done
echo.
pause
