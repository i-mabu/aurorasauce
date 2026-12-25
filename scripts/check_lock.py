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


# 📌 版の比較キー化（PEP 440 の要点）
_PRE_ORDER = {"a": 0, "alpha": 0, "b": 1, "beta": 1, "c": 2, "rc": 2,
              "pre": 2, "preview": 2}


def _version_key(version: str) -> tuple:
    """版文字列を PEP 440 の順序で比べられるキーへ変換する。

    epoch、release、pre / post / dev、local の順に見る。
    解釈できない形は ValueError にする。
    """
    text = version.strip().lower()
    epoch = 0
    if "!" in text:
        epoch_text, text = text.split("!", 1)
        epoch = int(epoch_text)
    local: tuple = ()
    if "+" in text:
        text, local_text = text.split("+", 1)
        local = tuple(
            (0, int(piece), "") if piece.isdigit() else (1, 0, piece)
            for piece in re.split(r"[._-]", local_text)
        )
    match = re.fullmatch(
        r"(\d+(?:\.\d+)*)"
        r"(?:[-_.]?(a|alpha|b|beta|c|rc|pre|preview)[-_.]?(\d*))?"
        r"(?:[-_.]?post[-_.]?(\d*))?"
        r"(?:[-_.]?dev[-_.]?(\d*))?",
        text,
    )
    if match is None:
        raise ValueError(f"解釈できない版: {version}")
    release = tuple(int(piece) for piece in match.group(1).split("."))
    while release and release[-1] == 0:
        release = release[:-1]
    pre_label, pre_num, post_num, dev_num = match.groups()[1:]
    if pre_label is None and post_num is None and dev_num is not None:
        pre_key: tuple = (-1, 0)  # 1.0.dev1 は 1.0a1 より前
    elif pre_label is None:
        pre_key = (3, 0)  # 通常版は pre 版より後
    else:
        pre_key = (_PRE_ORDER[pre_label], int(pre_num or 0))
    post_key = -1 if post_num is None else int(post_num or 0)
    dev_key = (1, 0) if dev_num is None else (0, int(dev_num or 0))
    return (epoch, release, pre_key, post_key, dev_key, local)


def _release_prefix(version: str, width: int) -> tuple[int, ...]:
    """版の release 部分の先頭 width 個（足りない分は 0）。"""
    text = version.strip().lower().split("!", 1)[-1]
    match = re.match(r"\d+(?:\.\d+)*", text)
    release = (
        tuple(int(piece) for piece in match.group().split("."))
        if match
        else ()
    )
    return release[:width] + (0,) * max(0, width - len(release))


# 📌 範囲指定への適合判定
def satisfies(version: str, specifiers: str) -> bool:
    """固定版がカンマ区切りの範囲指定に合うか判定する（PEP 440）。"""
    try:
        locked = _version_key(version)
    except ValueError:
        return False
    for spec in specifiers.split(","):
        spec = spec.strip()
        if not spec:
            continue
        match = re.match(r"(>=|<=|==|!=|~=|>|<)\s*(.+)", spec)
        if match is None:
            return False
        operator, target_text = match.group(1), match.group(2).strip()
        if operator in ("==", "!=") and target_text.endswith(".*"):
            base = target_text[:-2]
            width = len(base.split("."))
            matched = _release_prefix(version, width) == _release_prefix(
                base, width
            )
            if matched != (operator == "=="):
                return False
            continue
        try:
            target = _version_key(target_text)
        except ValueError:
            return False
        if operator == ">=" and not locked >= target:
            return False
        if operator == "<=" and not locked <= target:
            return False
        if operator == ">" and not locked > target:
            return False
        if operator == "<" and not locked < target:
            return False
        if operator == "==" and not locked == target:
            return False
        if operator == "!=" and not locked != target:
            return False
        if operator == "~=":
            # 📌 ~=2 は >=2 かつ ==2.*、~=2.2 は >=2.2 かつ ==2.*
            if locked < target:
                return False
            width = len(target_text.split(".")) - 1
            if width > 0 and _release_prefix(version, width) != _release_prefix(
                target_text, width
            ):
                return False
    return True


# 📌 ロックファイルの読み取り
def parse_lock(text: str) -> tuple[dict[str, str], list[str]]:
    """ロック本文から {正規化名: 版} と問題一覧を返す。

    環境マーカー付きの固定（Windows 専用依存など）と、行末の
    コメントを認める。同じ名前でもマーカーが違えば別に数える。
    """
    locked: dict[str, str] = {}
    problems: list[str] = []
    seen: set[tuple[str, str]] = set()
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        body = re.split(r"\s+#", stripped, maxsplit=1)[0].strip()
        match = re.match(r"^([^=<>~!\s;]+)==([^\s;]+)(?:\s*;\s*(.+))?$", body)
        if match is None:
            problems.append(f"完全固定でない行: {stripped}")
            continue
        name = normalize(match.group(1))
        marker = (match.group(3) or "").strip()
        if (name, marker) in seen:
            problems.append(f"重複した固定: {match.group(1)}")
        seen.add((name, marker))
        locked.setdefault(name, match.group(2))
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
