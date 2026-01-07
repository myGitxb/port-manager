@echo off
echo 正在安装依赖...
pip install -r requirements.txt

echo.
echo 正在构建可执行文件...
echo 请稍候，这可能需要几分钟...

pyinstaller --name="端口管理器" ^
    --onefile ^
    --windowed ^
    --add-data="assets/*;assets" ^
    --clean ^
    --noconsole ^
    main.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo 构建成功！
    echo 可执行文件位置: dist\端口管理器.exe
) else (
    echo.
    echo 构建失败！
    pause
    exit /b 1
)

echo.
echo 正在清理临时文件...
rmdir /s /q build
del /q 端口管理器.spec

echo.
echo 完成！
pause
