@echo off
chcp 65001
set FAILED=0

echo 开始执行基础数据下载脚本
python .\base.py
if errorlevel 1 set FAILED=1
echo 开始执行基础数据更新脚本
python .\update_bond.py
if errorlevel 1 set FAILED=1

echo 开始执行物品数据下载脚本
python .\item.py
if errorlevel 1 set FAILED=1

if "%FAILED%"=="1" (
    echo.
    echo 有步骤失败，但已继续执行后续步骤，请查看上方日志。
    pause
    exit /b 1
)

pause
exit /b 0