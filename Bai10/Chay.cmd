@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
set "PY="
set "ARG="
if /i "%~1"=="--test" set "ARG=--test"
if /i "%~1"=="--no-browser" set "ARG=--no-browser"

rem Tìm Python trong môi trường ảo của bài, thư mục môn học hoặc trên hệ thống.
for %%D in (.venv ..\.venv ..\..\.venv) do (
    if exist "%%D\Scripts\python.exe" call :check "%%D\Scripts\python.exe"
    if defined PY goto run
)
where.exe py.exe >nul 2>&1 && call :check py -3
if defined PY goto run
for /f "delims=" %%P in ('where.exe python.exe 2^>nul ^| findstr.exe /i /v /l "Microsoft\WindowsApps"') do (
    call :check "%%P"
    if defined PY goto run
)
echo Cần Python 3.10 trở lên cùng cryptography. Chạy python -m pip install -r requirements.txt
set "RESULT=1"
goto end

:check
%* -E -B -X utf8 -c "import sys,cryptography; sys.exit(sys.version_info < (3,10))" 2>nul
if not errorlevel 1 set PY=%*
exit /b

:run
%PY% -E -B -X utf8 main.py %ARG%
set "RESULT=%ERRORLEVEL%"

:end
popd
echo.
if "%~1"=="" pause
exit /b %RESULT%
