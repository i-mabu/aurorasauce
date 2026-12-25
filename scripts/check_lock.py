# 📌 requirements.lock.txt と pyproject.toml の一致検査
"""ロックファイルの固定と直接依存の範囲適合を検証する。

CI がロックどおりにインストールする前に実行し、pyproject.toml の
範囲指定とロックの固定版が食い違ったまま進むことを防ぐ。
標準ライブラリだけで動くため、依存インストール前でも実行できる。
"""

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*")


# 📌 名前の正規化（PEP 503）
def normalize(name: str) -> str:
    """パッケージ名を比較用に正規化する。"""
    return re.sub(r"[-_.]+", "-", name).lower()


# 📌 版の数値タプル化
def version_tuple(version: str) -> tuple[int, ...]:
    """版文字列を比較用の数値タプルへ変換する（前置きの数字部分のみ）。"""
    parts = []
    for piece in version.split("."):
        match = re.match(r"\d+", piece)
        parts.append(int(match.group()) if match else 0)
    return tuple(parts)


# 📌 範囲指定への適合判定
def satisfies(version: str, specifiers: str) -> bool:
    """固定版がカンマ区切りの範囲指定（>=, <=, >, <, ==, ~=）に合うか判定する。"""
    locked = version_tuple(version)
    for spec in specifiers.split(","):
        spec = spec.strip()
        if not spec:
            continue
        match = re.match(r"(>=|<=|==|~=|>|<)\s*(.+)", spec)
        if match is None:
            return False
        operator, target = match.group(1), version_tuple(match.group(2).strip())
        width = max(len(locked), len(target))
        left = locked + (0,) * (width - len(locked))
        right = target + (0,) * (width - len(target))
        if operator == ">=" and not left >= right:
            return False
        if operator == "<=" and not left <= right:
            return False
        if operator == ">" and not left > right:
            return False
        if operator == "<" and not left < right:
            return False
        if operator == "==" and not left == right:
            return False
        if operator == "~=" and not (left >= right and left[:-1] == right[:-1]):
            return False
    return True


# 📌 ロックファイルの読み取り
def parse_lock(text: str) -> tuple[dict[str, str], list[str]]:
    """ロック本文から {正規化名: 版} と問題一覧を返す。"""
    locked: dict[str, str] = {}
    problems: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = re.match(r"^([^=<>~!\s]+)==([^\s;]+)$", stripped)
        if match is None:
            problems.append(f"完全固定でない行: {stripped}")
            continue
        name = normalize(match.group(1))
        if name in locked:
            problems.append(f"重複した固定: {match.group(1)}")
        locked[name] = match.group(2)
    return locked, problems


# 📌 直接依存の収集
def direct_requirements(pyproject: dict) -> list[str]:
    """ビルド依存・実行時依存・任意依存の直接指定を集める。"""
    requirements = list(pyproject.get("build-system", {}).get("requires", []))
    project = pyproject.get("project", {})
    requirements += list(project.get("dependencies", []))
    for extra in project.get("optional-dependencies", {}).values():
        requirements += list(extra)
    return requirements


# 📌 一致検査の本体
def check(pyproject_text: bytes, lock_text: str) -> list[str]:
    """pyproject.toml とロック本文の食い違いを問題一覧で返す。"""
    locked, problems = parse_lock(lock_text)
    pyproject = tomllib.loads(pyproject_text.decode("utf-8"))
    for requirement in direct_requirements(pyproject):
        match = _NAME_RE.match(requirement.strip())
        if match is None:
            problems.append(f"解釈できない直接依存: {requirement}")
            continue
        name = normalize(match.group(0))
        specifiers = requirement.strip()[match.end():].split(";")[0].strip()
        if specifiers.startswith("["):
            specifiers = specifiers.split("]", 1)[1].strip()
        if name not in locked:
            problems.append(f"ロックに無い直接依存: {requirement}")
        elif not satisfies(locked[name], specifiers):
            problems.append(
                f"範囲外の固定: {requirement} に対して {locked[name]}"
            )
    return problems


# ⚙️ Windowsコンソールでも絵文字や日本語で落ちないよう標準入出力をUTF-8へ統一
def _configure_streams() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass


# 📌 入口
def main() -> int:
    """リポジトリ直下の2ファイルを検査し、問題があれば失敗する。"""
    _configure_streams()
    problems = check(
        (ROOT / "pyproject.toml").read_bytes(),
        (ROOT / "requirements.lock.txt").read_text(encoding="utf-8"),
    )
    if problems:
        for problem in problems:
            print(f"❌ {problem}")
        print("💡 ロックの再生成手順は CONTRIBUTING.md の Dependencies 節を参照")
        return 1
    print("✅ requirements.lock.txt は pyproject.toml と一致")
    return 0


if __name__ == "__main__":
    sys.exit(main())
