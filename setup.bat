@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0deploy\windows\setup.ps1"
pause
