@echo off
call data.bat || exit /b 1
call train.bat || exit /b 1
call test.bat || exit /b 1
