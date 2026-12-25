#!/usr/bin/env bash
# 🤖 aurorasauce (Aurora Sauce Language) のワンコマンドビルド。
# repo 直下の .venv に開発依存関係を入れ、repo 標準の
# scripts/verify.py（一括検証）までを一気に実行する。
# 失敗したステップで止まり、どのステップで落ちたかを表示する。

set -euo pipefail
cd "$(dirname "$0")"

step() {
  echo
  echo "===== $1 ====="
}

fail() {
  echo "ERROR: ステップが失敗しました: $1" >&2
  exit 1
}

command -v python3 >/dev/null 2>&1 || fail "前提チェック (Python 3 が見つかりません)"

step "1/2 依存関係のインストール"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv || fail "依存関係のインストール (.venv の作成)"
fi
.venv/bin/python scripts/check_lock.py || fail "依存関係のインストール (ロック一致検査)"
.venv/bin/python -m pip install -r requirements.lock.txt || fail "依存関係のインストール (ロックどおり)"
.venv/bin/python -m pip install -e . --no-deps --no-build-isolation || fail "依存関係のインストール (本体)"

step "2/2 一括検証 (scripts/verify.py)"
.venv/bin/python scripts/verify.py || fail "一括検証 (scripts/verify.py)"

echo
echo "BUILD OK: aurorasauce のテスト・Lint・ビルドがすべて成功しました (成果物: dist/)"
