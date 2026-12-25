@echo off
rem aurorasauce (Aurora Sauce Language) のワンコマンドビルド (Windows 用)。
rem repo 直下の .venv に開発依存関係を入れ、repo 標準の
rem scripts/verify.py（一括検証）までを一気に実行する。
rem 失敗したステップで止まり、どのステップで落ちたかを表示する。
setlocal
chcp 65001 >nul
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo ERROR: Python が見つかりません。Python 3.11 以上をインストールしてください。 1>&2
  exit /b 1
)

echo.
echo ===== 1/2 依存関係のインストール =====
if not exist .venv\Scripts\python.exe (
  python -m venv .venv
  if errorlevel 1 goto fail_venv
)
.venv\Scripts\python.exe scripts\check_lock.py
if errorlevel 1 goto fail_install
.venv\Scripts\python.exe -m pip install -r requirements.lock.txt
if errorlevel 1 goto fail_install
.venv\Scripts\python.exe -m pip install -e . --no-deps --no-build-isolation
if errorlevel 1 goto fail_install

echo.
echo ===== 2/2 一括検証 (scripts/verify.py) =====
.venv\Scripts\python.exe scripts\verify.py
if errorlevel 1 goto fail_verify

echo.
echo BUILD OK: aurorasauce のテスト・Lint・ビルドがすべて成功しました (成果物: dist\)
exit /b 0

:fail_venv
echo ERROR: ステップが失敗しました: 依存関係のインストール (.venv の作成) 1>&2
exit /b 1

:fail_install
echo ERROR: ステップが失敗しました: 依存関係のインストール (ロックどおり) 1>&2
exit /b 1

:fail_verify
echo ERROR: ステップが失敗しました: 一括検証 (scripts/verify.py) 1>&2
exit /b 1
