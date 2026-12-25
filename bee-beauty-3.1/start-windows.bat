@echo off
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (echo Install Node.js 22 or newer first.& pause & exit /b 1)
if not exist node_modules call npm ci
if errorlevel 1 exit /b 1
if not exist .dev.vars copy .dev.vars.example .dev.vars >nul
call npm run db:local
if errorlevel 1 exit /b 1
echo Website: http://127.0.0.1:8787/
echo Admin:   http://127.0.0.1:8787/admin
echo Choose Owner or Staff using the matching local password in README.
call npm run dev
pause
