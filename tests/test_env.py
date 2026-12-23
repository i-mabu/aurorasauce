"""Phase 16 環境変数の読み取りのテスト（#16）。

env("名前") が環境変数の値を文字列で返し、無いときは空の文字列
（2 つ目の引数があれば既定値）を返すこと、has_env("名前") が
あるかどうかを返すこと、読み取り専用で同名レシピが優先される
ことを確認する。読み取り先は評価器へ差し込んで固定する。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import main, run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _run(source: str, capsys, environ=None) -> str:
    Evaluator(environ=environ).evaluate(
        Parser(Lexer(source).tokenize()).parse()
    )
    return capsys.readouterr().out


# 📌 env() の基本
def test_env_returns_value_as_string(capsys):
    out = _run(
        'say env("ASL_CHEF"); say env("ASL_CHEF") + "さん";',
        capsys,
        environ={"ASL_CHEF": "オーロラ"},
    )

    assert out == "AURORA: オーロラ\nAURORA: オーロラさん\n"


def test_env_missing_returns_empty_string(capsys):
    out = _run(
        'say env("ASL_NOT_SET"); say count(env("ASL_NOT_SET"));',
        capsys,
        environ={},
    )

    assert out == "AURORA: \nAURORA: 0\n"


def test_env_missing_returns_default(capsys):
    out = _run(
        'say env("ASL_CHEF", "見習い");',
        capsys,
        environ={},
    )

    assert out == "AURORA: 見習い\n"


def test_env_empty_value_is_not_replaced_by_default(capsys):
    # 🌡️ 空の文字列が設定されている場合は「ある」として扱い、
    # 既定値は使わない。
    out = _run(
        'say env("ASL_CHEF", "見習い"); say has_env("ASL_CHEF");',
        capsys,
        environ={"ASL_CHEF": ""},
    )

    assert out == "AURORA: \nAURORA: true\n"


def test_has_env_reports_presence(capsys):
    out = _run(
        'say has_env("ASL_CHEF"); say has_env("ASL_NOT_SET");',
        capsys,
        environ={"ASL_CHEF": "オーロラ"},
    )

    assert out == "AURORA: true\nAURORA: false\n"


def test_env_keeps_numbers_as_strings(capsys):
    # 🌡️ 値は変換されず文字列のまま。数として使うなら number。
    out = _run(
        'say env("ASL_SERVINGS") + 1;'
        'say number(env("ASL_SERVINGS", "2")) + 1;',
        capsys,
        environ={"ASL_SERVINGS": "2"},
    )

    assert out == "AURORA: 21\nAURORA: 3\n"


def test_env_copies_the_given_environ(capsys):
    # 🌡️ 評価器へ渡した後で外の辞書を書き換えても届かない。
    environ = {"ASL_CHEF": "オーロラ"}
    evaluator = Evaluator(environ=environ)
    environ["ASL_CHEF"] = "別人"
    evaluator.evaluate(
        Parser(Lexer('say env("ASL_CHEF");').tokenize()).parse()
    )

    assert capsys.readouterr().out == "AURORA: オーロラ\n"


def test_env_reads_process_environ_by_default(capsys, monkeypatch):
    # 🌡️ 差し込まなければ実行環境の環境変数をそのつど読む。
    monkeypatch.setenv("ASL_CHEF", "オーロラ")
    evaluator = Evaluator()
    monkeypatch.setenv("ASL_CHEF", "別人")
    evaluator.evaluate(
        Parser(Lexer('say env("ASL_CHEF");').tokenize()).parse()
    )

    assert capsys.readouterr().out == "AURORA: 別人\n"


def test_env_is_usable_inside_a_recipe(capsys):
    out = _run(
        'recipe chef() { serve env("ASL_CHEF", "見習い"); }'
        "say chef();",
        capsys,
        environ={},
    )

    assert out == "AURORA: 見習い\n"


# 📌 誤りの扱い
@pytest.mark.parametrize(
    "source",
    [
        "say env();",
        'say env("A", "B", "C");',
    ],
)
def test_env_with_wrong_arity_is_a_japanese_error(source, capsys):
    with pytest.raises(RuntimeError, match="env の引数は 1 個か 2 個"):
        _run(source, capsys, environ={})


def test_has_env_with_wrong_arity_is_a_japanese_error(capsys):
    with pytest.raises(RuntimeError, match="has_env の引数は 1 個"):
        _run("say has_env();", capsys, environ={})


@pytest.mark.parametrize(
    "source",
    [
        "say env(1);",
        "say env(true);",
        'say env("");',
        'say env("A=B");',
        'say env("ASL_CHEF", 2);',
        "say has_env(1);",
        'say has_env("");',
    ],
)
def test_env_with_bad_name_or_default_is_a_japanese_error(source, capsys):
    with pytest.raises(RuntimeError, match="line 1:"):
        _run(source, capsys, environ={"ASL_CHEF": "オーロラ"})


def test_env_error_can_be_rescued(capsys):
    out = _run(
        'try { say env(""); } rescue { say "受け止めた"; }',
        capsys,
        environ={},
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピの優先
def test_user_recipes_named_env_and_has_env_win(capsys):
    # 🍳 同名のレシピを定義した場合はそちらが優先される
    # （予約語ではない）。
    out = _run(
        'recipe env(name) { serve "自前"; }'
        "recipe has_env(name) { serve false; }"
        'say env("ASL_CHEF"); say has_env("ASL_CHEF");',
        capsys,
        environ={"ASL_CHEF": "オーロラ"},
    )

    assert out == "AURORA: 自前\nAURORA: false\n"


# 📌 CLI 経由（実行環境の環境変数を読む）
def test_cli_run_reads_environment(tmp_path, capsys, monkeypatch):
    program = tmp_path / "kitchen.asl"
    program.write_text(
        'say env("ASL_CHEF", "見習い");\nsay has_env("ASL_CHEF");\n',
        encoding="utf-8",
    )
    monkeypatch.setenv("ASL_CHEF", "オーロラ")

    code = main(["run", str(program)])

    captured = capsys.readouterr()
    assert code == 0
    assert captured.out == "AURORA: オーロラ\nAURORA: true\n"


def test_cli_run_without_environment_uses_default(
    tmp_path, capsys, monkeypatch
):
    program = tmp_path / "kitchen.asl"
    program.write_text(
        'say env("ASL_CHEF", "見習い");\nsay has_env("ASL_CHEF");\n',
        encoding="utf-8",
    )
    monkeypatch.delenv("ASL_CHEF", raising=False)

    code = main(["run", str(program)])

    captured = capsys.readouterr()
    assert code == 0
    assert captured.out == "AURORA: 見習い\nAURORA: false\n"


def test_repl_reads_environment(capsys, monkeypatch):
    monkeypatch.setenv("ASL_CHEF", "オーロラ")
    lines = iter(['env("ASL_CHEF");', ":quit"])

    code = run_repl(input_fn=lambda prompt="": next(lines))

    assert code == 0
    # 💬 対話モードの式の値は AURORA: なしで表示される。
    assert "オーロラ" in capsys.readouterr().out


def test_repl_help_mentions_env(capsys):
    lines = iter([":help", ":quit"])

    code = run_repl(input_fn=lambda prompt="": next(lines))

    assert code == 0
    assert 'env("名前")' in capsys.readouterr().out


# 📌 E2E（別プロセスで環境変数を渡す）
def test_e2e_env_via_subprocess(tmp_path):
    program = tmp_path / "kitchen.asl"
    program.write_text(
        'say env("ASL_CHEF", "見習い");\n'
        'say number(env("ASL_SERVINGS", "2"));\n',
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    env["ASL_CHEF"] = "オーロラ"
    env.pop("ASL_SERVINGS", None)

    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == "AURORA: オーロラ\nAURORA: 2\n"
    assert result.stderr == ""
