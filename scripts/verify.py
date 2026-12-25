#!/usr/bin/env python3
"""ASL のローカル検証を一括実行するクロスプラットフォーム runner。

テスト（カバレッジ付き）→ Lint → 依存関係監査 → Build の順に回す。
ruff と pip-audit は `python -m` 経由で呼ぶため、venv を有効化して
いなくても実行中の Python と同じ環境のツールが使われる。

監査は実行環境全体（開発依存を含む）を対象にする。プロジェクトの
実行時依存はゼロのため、プロジェクトだけを監査すると素通りして
しまう。既知の脆弱性が見つかった場合は失敗にする。ネットワーク
要因などで監査自体が走らなかった場合は、CI（環境変数 CI がある
場合）では失敗にし、ローカルでは警告を出して続行する。
`--skip-audit` を付けると監査そのものを省ける（オフライン時など）。

子プロセスには PYTHONUTF8=1 を渡し、Windows でもテスト基盤の
文字コードを UTF-8 に固定する（製品側の標準入出力は CLI が
UTF-8 にそろえる）。

Build の確認は dist/ が空でないことだけでなく、pyproject.toml の
バージョンと一致する wheel / sdist があり、中身（パッケージ、
エントリポイント、sdist のサンプル）までそろっているかを見る。
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tarfile
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _configure_streams() -> None:
    # ⚙️ Windows コンソール（cp932 など）でも絵文字や日本語の
    # 出力で落ちないよう、自プロセスの標準入出力も UTF-8 にする。
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass


def _child_env() -> dict[str, str]:
    # ⚙️ テスト基盤の文字コードを OS によらず UTF-8 に固定する。
    return {**os.environ, "PYTHONUTF8": "1"}


def _emit_ci_annotation(title: str, output: str) -> None:
    # ⚙️ CI の失敗理由を注釈にも出し、ログを開かなくても
    # 原因の末尾が読めるようにする。
    if not os.environ.get("CI"):
        return
    lines = output.split("tests coverage")[0].splitlines()
    failures = [
        line.split(" - ")[0] for line in lines
        if line.startswith(("FAILED", "ERROR"))
    ]
    tail = "\n".join(failures[:80] + lines[-60:])
    escaped = (
        tail.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    )
    print(f"::error title={title}::{escaped}", flush=True)


def run_step(*args: str) -> None:
    """コマンドを表示して実行し、失敗したらそのまま伝播させる。"""
    print(f"\n>>> {' '.join(args)}", flush=True)
    try:
        result = subprocess.run(
            args,
            cwd=ROOT,
            check=False,
            env=_child_env(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if result.stdout:
            print(result.stdout, end="")
        if result.stderr:
            print(result.stderr, end="", file=sys.stderr)
        if result.returncode != 0:
            _emit_ci_annotation(
                "verify step failed: " + " ".join(args[1:3]),
                (result.stdout or "") + (result.stderr or ""),
            )
            raise SystemExit(result.returncode)
    except FileNotFoundError as error:
        raise SystemExit(
            f"❌ コマンドが見つかりません: {error.filename}\n"
            "開発依存関係を入れてください: "
            "python -m pip install -e \".[dev]\""
        ) from error


def audit_found_vulnerabilities(result: subprocess.CompletedProcess[str]) -> bool:
    """pip-audit の JSON 出力に脆弱性が含まれているかを判定する。"""
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return False
    if not isinstance(payload, dict):
        return False
    return any(
        entry.get("vulns") for entry in payload.get("dependencies", [])
    )


def run_audit(python: str) -> None:
    # ⚙️ 対象は実行環境全体（開発依存を含む）。--skip-editable で
    # 編集可能インストールの自プロジェクトだけを除く。
    print(f"\n>>> {python} -m pip_audit --skip-editable", flush=True)
    result = subprocess.run(
        [python, "-m", "pip_audit", "--skip-editable", "-f", "json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        env=_child_env(),
    )
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    if result.returncode == 0:
        print("✅ 依存関係監査が完了しました（既知の脆弱性なし）")
        return
    _emit_ci_annotation(
        "pip-audit failed",
        (result.stdout or "") + (result.stderr or ""),
    )
    if audit_found_vulnerabilities(result):
        raise SystemExit(
            "❌ 依存関係に既知の脆弱性があります。"
            "詳細は上記の監査結果を確認してください。"
            "pip 自体が対象の場合は pip の更新も検討してください。"
        )
    if os.environ.get("CI"):
        # ⚙️ CI では監査が走らなかった状態を成功として扱わない。
        raise SystemExit(
            "❌ 依存関係監査を実行できませんでした。"
            "CI では監査なしで続行しません。"
        )
    print(
        "⚠️ 依存関係監査を実行できませんでした"
        "（ネットワークなどの環境要因の可能性があります）。",
        file=sys.stderr,
    )
    print(
        "⚠️ 監査を省いて続行します。"
        "オフライン時は --skip-audit を使ってください。",
        file=sys.stderr,
    )


def check_build_artifacts() -> list[Path]:
    """Build 成果物のバージョンと中身を確認して一覧を返す。"""
    with open(ROOT / "pyproject.toml", "rb") as stream:
        project = tomllib.load(stream)["project"]
    name = project["name"].replace("-", "_")
    version = project["version"]
    wheel = ROOT / "dist" / f"{name}-{version}-py3-none-any.whl"
    sdist = ROOT / "dist" / f"{name}-{version}.tar.gz"
    for artifact in (wheel, sdist):
        if not artifact.is_file():
            raise SystemExit(
                f"❌ Build 成果物がありません: {artifact.relative_to(ROOT)}"
                f"（バージョン {version} と一致するものが必要です）"
            )

    # 📦 wheel: パッケージ本体の全モジュールとエントリポイント
    # とバージョン表記（部分一致ではなく行単位で確かめる）。
    modules = sorted(
        f"asl/{path.name}"
        for path in (ROOT / "src" / "asl").glob("*.py")
    )
    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
        metadata_name = f"{name}-{version}.dist-info/METADATA"
        entry_points_name = f"{name}-{version}.dist-info/entry_points.txt"
        for required in (*modules, metadata_name, entry_points_name):
            if required not in names:
                raise SystemExit(
                    f"❌ wheel に {required} が含まれていません"
                )
        metadata = archive.read(metadata_name).decode("utf-8")
        if f"Version: {version}" not in metadata.splitlines():
            raise SystemExit("❌ wheel のバージョン表記が一致しません")
        entry_points = archive.read(entry_points_name).decode("utf-8")
        if "asl = asl.cli:main" not in entry_points.splitlines():
            raise SystemExit("❌ wheel に asl コマンドの登録がありません")

    # 📦 sdist: ソースとサンプル（examples/*.asl）が入っていること。
    with tarfile.open(sdist, "r:gz") as archive:
        names = archive.getnames()
    prefix = f"{name}-{version}/"
    for required in (
        "pyproject.toml",
        *(f"src/{module}" for module in modules),
    ):
        if prefix + required not in names:
            raise SystemExit(f"❌ sdist に {required} が含まれていません")
    if not any(
        entry.startswith(prefix + "examples/") and entry.endswith(".asl")
        for entry in names
    ):
        raise SystemExit("❌ sdist にサンプル（examples/*.asl）がありません")

    return [wheel, sdist]


def main(argv: list[str] | None = None) -> int:
    _configure_streams()
    parser = argparse.ArgumentParser(description="ASL の一括検証")
    parser.add_argument(
        "--skip-audit",
        action="store_true",
        help="依存関係監査（pip-audit）を省く（オフライン時など）",
    )
    args = parser.parse_args(argv)

    python = sys.executable
    run_step(python, "scripts/check_lock.py")
    run_step(python, "-m", "pip", "check")
    run_step(python, "-m", "pytest", "-q")
    run_step(python, "-m", "ruff", "check", ".")
    if not args.skip_audit:
        run_audit(python)
    # 📦 ロック済みの setuptools でビルドする（分離ビルドで
    # ネットワークから範囲内の最新版を取り直さない）。
    run_step(python, "-m", "build", "--no-isolation")
    artifacts = check_build_artifacts()
    print("\n✅ ASL のテスト・Lint・Build が完了しました")
    for artifact in artifacts:
        print(f"  - {artifact.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
