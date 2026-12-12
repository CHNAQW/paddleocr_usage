@echo off
chcp 65001 >nul
setlocal EnableExtensions
set "BUILD_CI="
if /i "%~1"=="--ci" set "BUILD_CI=1"

REM ============================================================
REM 文献处理软件 26.12.12.2 EXE 打包器
REM 使用 Nuitka 原生编译为单个、无压缩 EXE，不要求代码签名证书。
REM ============================================================

set "ROOT=%~dp0"
set "SCRIPT=%ROOT%app_launcher.py"
set "ICON_ICO=%ROOT%app_icon.ico"
set "ICON_PNG=%ROOT%app_icon.png"
REM Keep the build environment separate from the launcher's .venv. The launcher
REM may legitimately use Python 3.14, while pinned Nuitka 2.7.12 requires 3.9-3.13.
set "VENV=%ROOT%.venv-nuitka-2.7.12"
set "PYTHON=%VENV%\Scripts\python.exe"
set "OUTDIR=%ROOT%PaddleOCR_PDF_to_MD_EXE"
set "WORKDIR=%ROOT%build\nuitka"
set "EXE_NAME=PaddleOCR_PDF_to_MD_26.12.12.2.exe"
set "EXE_PATH=%OUTDIR%\%EXE_NAME%"
set "HASH_PATH=%OUTDIR%\%EXE_NAME%.sha256.txt"

pushd "%ROOT%" >nul 2>nul

echo ============================================================
echo 文献处理软件 26.12.12.2 EXE 打包器
echo 输出形式：可直接对外发布的单个 EXE
echo 当前目录：%ROOT%
echo ============================================================
echo.

if not exist "%SCRIPT%" (
    echo [错误] 找不到主程序：%SCRIPT%
    goto :failed
)
if not exist "%ICON_ICO%" (
    echo [错误] 找不到 Windows 图标：%ICON_ICO%
    goto :failed
)
if not exist "%ICON_PNG%" (
    echo [错误] 找不到程序窗口图标：%ICON_PNG%
    goto :failed
)

for %%F in (paddleocr_pdf_to_md_gui.py literature_processing.py literature_ui.py workspace_ui.py ui_i18n.py ui_translations.py prompt_templates.py advanced_settings.py task_runtime.py responsive_ui.py github_ui.py model_budget.py app_launcher.py app_updater.py update_cleanup.py source_bootstrap.py update_ui.py make_update_package.py update_helper.ps1 License License.txt) do (
    if not exist "%ROOT%%%F" (
        echo [错误] 缺少文献处理模块：%%F，请完整解压源码。
        if not defined BUILD_CI pause
        exit /b 1
    )
)

set "BASEPY="
REM CI uses the x64 interpreter selected by actions/setup-python.
if defined BUILD_CI (
    set "BASEPY=python"
    goto :venv_ready
)
REM Nuitka 2.7.12 supports Python 3.9 through 3.13. Do not use `py -3`,
REM because it may select an unsupported Python 3.14 installation.
py -3.13 --version >nul 2>nul
if not errorlevel 1 set "BASEPY=py -3.13"
if not defined BASEPY py -3.12 --version >nul 2>nul
if not defined BASEPY if not errorlevel 1 set "BASEPY=py -3.12"
if not defined BASEPY py -3.11 --version >nul 2>nul
if not defined BASEPY if not errorlevel 1 set "BASEPY=py -3.11"
if not defined BASEPY py -3.10 --version >nul 2>nul
if not defined BASEPY if not errorlevel 1 set "BASEPY=py -3.10"
if not defined BASEPY py -3.9 --version >nul 2>nul
if not defined BASEPY if not errorlevel 1 set "BASEPY=py -3.9"
if not defined BASEPY python -c "import sys; raise SystemExit(0 if sys.version_info[:2] in ((3,9),(3,10),(3,11),(3,12),(3,13)) else 1)" >nul 2>nul
if not defined BASEPY if not errorlevel 1 set "BASEPY=python"
if not defined BASEPY (
    echo [错误] 没找到 Nuitka 2.7.12 支持的 Python 3.9 至 3.13。
    echo 安装 Python 时请勾选 Add python.exe to PATH。
    goto :failed
)

if exist "%PYTHON%" (
    "%PYTHON%" -c "import sys; raise SystemExit(0 if sys.version_info[:2] in ((3,9),(3,10),(3,11),(3,12),(3,13)) else 1)" >nul 2>nul || goto :rebuild_venv
)

goto :venv_ready

:rebuild_venv
echo [更新环境] 现有虚拟环境的 Python 不受 Nuitka 2.7.12 支持，正在重建...
if exist "%PYTHON%" "%PYTHON%" --version
rmdir /s /q "%VENV%"
if exist "%VENV%" goto :failed

:venv_ready

if not exist "%PYTHON%" (
    echo [首次运行] 正在创建虚拟环境：%VENV%
    %BASEPY% -m venv "%VENV%"
    if errorlevel 1 goto :failed
)

set "PYTHONUTF8=1"

echo [安装/更新] 运行依赖与 Nuitka 编译器...
"%PYTHON%" -m pip install --upgrade pip
if errorlevel 1 goto :dependency_failed
"%PYTHON%" -m pip install --upgrade -r "%ROOT%requirements.txt"
if errorlevel 1 goto :dependency_failed
"%PYTHON%" -m pip install --upgrade "Nuitka==2.7.12" "ordered-set>=4.1"
if errorlevel 1 goto :dependency_failed

if exist "%OUTDIR%" rmdir /s /q "%OUTDIR%"
if exist "%WORKDIR%" rmdir /s /q "%WORKDIR%"
mkdir "%OUTDIR%"
mkdir "%WORKDIR%"

echo.
echo [编译] 正在使用 Nuitka 管理的 MinGW64 编译无压缩单文件 EXE...
echo [提示] 首次打包会自动下载并缓存 MinGW64，无需安装 Visual Studio。
"%PYTHON%" -m nuitka ^
  --mode=onefile ^
  --onefile-no-compression ^
  --onefile-tempdir-spec="{CACHE_DIR}/PaddleOCR/PDFToMarkdown/26.12.12.2" ^
  --mingw64 ^
  --assume-yes-for-downloads ^
  --lto=yes ^
  --enable-plugin=tk-inter ^
  --windows-console-mode=disable ^
  --windows-icon-from-ico="%ICON_ICO%" ^
  --include-data-files="%ICON_ICO%=app_icon.ico" ^
  --include-data-files="%ICON_PNG%=app_icon.png" ^
  --include-data-files="%ROOT%requirements.txt=requirements.txt" ^
  --include-data-files="%ROOT%License=License" ^
  --include-data-files="%ROOT%update_helper.ps1=update_helper.ps1" ^
  --company-name="文献处理软件" ^
  --product-name="文献处理软件" ^
  --file-description="文献处理软件" ^
  --file-version=26.12.12.2 ^
  --product-version=26.12.12.2 ^
  --output-dir="%WORKDIR%" ^
  --output-filename="%EXE_NAME%" ^
  --remove-output ^
  "%SCRIPT%"

if errorlevel 1 goto :failed

if not exist "%WORKDIR%\%EXE_NAME%" (
    echo [错误] 未生成预期的 EXE：%WORKDIR%\%EXE_NAME%
    goto :failed
)
move /y "%WORKDIR%\%EXE_NAME%" "%EXE_PATH%" >nul
if errorlevel 1 goto :failed

REM 使用固定的用户缓存目录，而不是 %%TEMP%%\onefile_* 随机目录。
REM 同一版本只需安全软件检查一次，且不会与临时目录清理发生竞争。

REM 不在打包流程中调用 Defender：构建目标是避免产生高风险打包特征，
REM 而不是在告警发生后删除产物。发布者仍可在上传前自行扫描。

echo [更新包] 正在生成可在软件内导入的完整更新 ZIP...
"%PYTHON%" "%ROOT%make_update_package.py" "%EXE_PATH%"
if errorlevel 1 goto :failed

echo [校验] 正在生成 EXE 的 SHA-256...
powershell.exe -NoLogo -NoProfile -NonInteractive -Command ^
  "$h = (Get-FileHash -Algorithm SHA256 -LiteralPath $env:EXE_PATH).Hash.ToLowerInvariant(); Set-Content -LiteralPath $env:HASH_PATH -Value ($h + '  ' + $env:EXE_NAME) -Encoding ASCII"
if errorlevel 1 goto :failed

> "%ROOT%EXE位置.txt" echo %EXE_PATH%

echo.
echo [完成] 可直接对外发布：
echo %EXE_PATH%
echo [校验文件] %HASH_PATH%
echo.
echo 本构建不需要代码签名证书；请将 EXE 和 SHA-256 文件一起发布。
echo 本脚本使用 Nuitka 管理的 MinGW64 原生编译、无 UPX、无压缩载荷。
echo EXE 仍是单个文件；运行时组件固定缓存到 LocalAppData，而不使用 Temp\onefile_* 随机目录。
echo.

if not defined BUILD_CI start "" explorer.exe /select,"%EXE_PATH%"
if not defined BUILD_CI pause
popd >nul 2>nul
endlocal
exit /b 0

:dependency_failed
echo.
echo [错误] 依赖安装失败。请检查网络、代理或 pip 源。
goto :failed

:failed
echo.
if not defined BUILD_CI pause
popd >nul 2>nul
endlocal
exit /b 1
