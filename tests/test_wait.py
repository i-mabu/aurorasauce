"""Phase 17 時間待ちのテスト（#17）。

wait(秒数) が指定した秒数だけ待って秒数を返すこと、範囲外や
数値でない値は行番号付き日本語エラーになること、Ctrl-C は
try / rescue で受け止められず中断として外へ出ること、同名
レシピが優先されることを確認する。待つ処理は評価器へ差し込んで
記録するので、テストでは実際に待たない。
"""

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from asl.cli import main, run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _run(source: str, capsys, sleeper=None) -> str:
    Evaluator(sleeper=sleeper).evaluate(
        Parser(Lexer(source).tokenize()).parse()
    )
    return capsys.readouterr().out


# 📌 wait() の基本
def test_wait_calls_sleeper_with_seconds(capsys):
    waited = []
    out = _run(
        'say "煮込みます"; wait(3); say "できました";',
        capsys,
        sleeper=waited.append,
    )

    assert waited == [3.0]
    assert out == "AURORA: 煮込みます\nAURORA: できました\n"


def test_wait_accepts_decimal_and_expression(capsys):
    waited = []
    _run("wait(0.5); wait(1 + 2);", capsys, sleeper=waited.append)

    assert waited == [0.5, 3.0]


def test_wait_zero_is_allowed(capsys):
    waited = []
    out = _run("say wait(0);", capsys, sleeper=waited.append)

    assert waited == [0.0]
    assert out == "AURORA: 0\n"


def test_wait_returns_the_seconds(capsys):
    # ⏳ 待った秒数をそのまま返す（文でも式でも使える）。
    out = _run(
        "add waited = wait(2); say waited; say wait(0.5) + 1;",
        capsys,
        sleeper=lambda seconds: None,
    )

    assert out == "AURORA: 2\nAURORA: 1.5\n"


def test_wait_upper_limit_is_allowed(capsys):
    waited = []
    _run("wait(3600);", capsys, sleeper=waited.append)

    assert waited == [3600.0]


def test_wait_inside_recipe_and_repeat(capsys):
    waited = []
    out = _run(
        "recipe simmer(seconds) { wait(seconds); serve seconds; }"
        "repeat 2 { say simmer(1); }",
        capsys,
        sleeper=waited.append,
    )

    assert waited == [1.0, 1.0]
    assert out == "AURORA: 1\nAURORA: 1\n"


def test_wait_actually_waits_by_default(capsys):
    # ⏳ 差し込まなければ実際に待つ。短い秒数で経過を確かめる。
    start = time.monotonic()
    _run("wait(0.05);", capsys)

    assert time.monotonic() - start >= 0.05


# 📌 誤りの扱い
@pytest.mark.parametrize(
    "source",
    [
        "wait(-1);",
        "wait(0 - 0.5);",
    ],
)
def test_wait_negative_is_a_japanese_error(source, capsys):
    waited = []
    with pytest.raises(RuntimeError, match="line 1: wait の秒数は 0 以上"):
        _run(source, capsys, sleeper=waited.append)
    assert waited == []


@pytest.mark.parametrize(
    "source",
    [
        "wait(3601);",
        "wait(60 * 61);",
    ],
)
def test_wait_too_long_is_a_japanese_error(source, capsys):
    waited = []
    with pytest.raises(
        RuntimeError, match="line 1: wait で待てるのは 3600 秒"
    ):
        _run(source, capsys, sleeper=waited.append)
    assert waited == []


@pytest.mark.parametrize(
    "source",
    [
        'wait("3");',
        "wait(true);",
        "wait([1]);",
        'wait({"秒": 1});',
    ],
)
def test_wait_non_number_is_a_japanese_error(source, capsys):
    waited = []
    with pytest.raises(RuntimeError, match="line 1: wait の秒数は数値"):
        _run(source, capsys, sleeper=waited.append)
    assert waited == []


@pytest.mark.parametrize(
    "source",
    [
        "wait();",
        "wait(1, 2);",
    ],
)
def test_wait_with_wrong_arity_is_a_japanese_error(source, capsys):
    with pytest.raises(RuntimeError, match="wait の引数は 1 個"):
        _run(source, capsys, sleeper=lambda seconds: None)


def test_wait_error_can_be_rescued(capsys):
    out = _run(
        'try { wait(-1); } rescue { say "受け止めた"; }',
        capsys,
        sleeper=lambda seconds: None,
    )

    assert out == "AURORA: 受け止めた\n"


def test_wait_error_message_has_line_number(capsys):
    with pytest.raises(RuntimeError, match="line 2:"):
        _run(
            'say "煮込みます";\nwait(9999);',
            capsys,
            sleeper=lambda seconds: None,
        )


# 📌 Ctrl-C の扱い
def test_wait_keyboard_interrupt_is_not_rescued(capsys):
    # ⏳ 待っている間の Ctrl-C は中断としてそのまま外へ出る
    # （try / rescue では受け止めない）。
    def interrupt(seconds):
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        _run(
            'try { wait(10); } rescue { say "受け止めた"; }',
            capsys,
            sleeper=interrupt,
        )
    assert capsys.readouterr().out == ""


def test_repl_wait_keyboard_interrupt_continues(capsys, monkeypatch):
    # 💬 対話モードで待っている間の Ctrl-C は表示して次へ進む。
    import asl.evaluator as evaluator_module

    def interrupt(seconds):
        raise KeyboardInterrupt

    monkeypatch.setattr(evaluator_module.time, "sleep", interrupt)
    lines = iter(["wait(10);", "1 + 2;", ":quit"])

    code = run_repl(input_fn=lambda prompt="": next(lines))

    captured = capsys.readouterr()
    assert code == 0
    assert "中断しました" in captured.err
    assert "3" in captured.out


# 📌 同名レシピの優先
def test_user_recipe_named_wait_wins(capsys):
    # 🍳 同名のレシピを定義した場合はそちらが優先される
    # （予約語ではない）。組み込みの待つ処理は呼ばれない。
    waited = []
    out = _run(
        'recipe wait(seconds) { serve "自前"; } say wait(3);',
        capsys,
        sleeper=waited.append,
    )

    assert waited == []
    assert out == "AURORA: 自前\n"


# 📌 CLI 経由
def test_cli_run_wait(tmp_path, capsys):
    program = tmp_path / "resting.asl"
    program.write_text(
        'say "少し休ませます";\nwait(0.01);\nsay "できました";\n',
        encoding="utf-8",
    )

    code = main(["run", str(program)])

    captured = capsys.readouterr()
    assert code == 0
    assert captured.out == "AURORA: 少し休ませます\nAURORA: できました\n"


def test_cli_run_wait_error(tmp_path, capsys):
    program = tmp_path / "resting.asl"
    program.write_text("wait(-1);\n", encoding="utf-8")

    code = main(["run", str(program)])

    captured = capsys.readouterr()
    assert code == 1
    assert "wait の秒数は 0 以上" in captured.err


def test_repl_help_mentions_wait(capsys):
    lines = iter([":help", ":quit"])

    code = run_repl(input_fn=lambda prompt="": next(lines))

    assert code == 0
    assert "wait(秒数)" in capsys.readouterr().out


# 📌 E2E（別プロセスで実行）
def test_e2e_wait_via_subprocess(tmp_path):
    program = tmp_path / "resting.asl"
    program.write_text(
        'say "煮込みます";\nwait(0.01);\nsay "できました";\n',
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")

    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == "AURORA: 煮込みます\nAURORA: できました\n"
    assert result.stderr == ""
