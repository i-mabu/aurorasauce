"""Phase 15 コマンドライン引数のテスト（#15）。

args() が asl run のファイル名の後ろ（対話モードでは asl repl の
後ろ）に書かれた引数を文字列のリストとして返すこと、呼び出す
たびに新しいリストになること、同名レシピが優先されることを
確認する。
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


def _run(source: str, capsys, arguments=None) -> str:
    Evaluator(arguments=arguments).evaluate(
        Parser(Lexer(source).tokenize()).parse()
    )
    return capsys.readouterr().out


def _run_cli(argv: list[str], capsys) -> tuple[int, str, str]:
    code = main(argv)
    captured = capsys.readouterr()
    return code, captured.out, captured.err


# 📌 args() の基本
def test_args_returns_arguments_as_string_list(capsys):
    out = _run(
        "say args(); say count(args()); say args()[0];",
        capsys,
        arguments=["卵", "牛乳"],
    )

    assert out == 'AURORA: ["卵", "牛乳"]\nAURORA: 2\nAURORA: 卵\n'


def test_args_defaults_to_empty_list(capsys):
    out = _run("say args(); say count(args());", capsys)

    assert out == "AURORA: []\nAURORA: 0\n"


def test_args_returns_a_fresh_list_each_call(capsys):
    # ⌨️ 受け取ったリストを書き換えても、次に受け取る引数は
    # 変わらない。
    out = _run(
        "add first = args();"
        'push(first, "小麦粉");'
        'first[0] = "豆乳";'
        "say first;"
        "say args();",
        capsys,
        arguments=["卵"],
    )

    assert out == 'AURORA: ["豆乳", "小麦粉"]\nAURORA: ["卵"]\n'


def test_args_copies_the_given_arguments(capsys):
    # ⌨️ 評価器へ渡した後で外のリストを書き換えても届かない。
    arguments = ["卵"]
    evaluator = Evaluator(arguments=arguments)
    arguments.append("牛乳")
    evaluator.evaluate(Parser(Lexer("say args();").tokenize()).parse())

    assert capsys.readouterr().out == 'AURORA: ["卵"]\n'


def test_args_accepts_any_iterable(capsys):
    out = _run("say args();", capsys, arguments=("卵", "牛乳"))

    assert out == 'AURORA: ["卵", "牛乳"]\n'


def test_args_keeps_numbers_as_strings(capsys):
    # ⌨️ 引数は変換されず文字列のまま。数として使うなら number。
    out = _run(
        "say args()[0] + 1; say number(args()[0]) + 1;",
        capsys,
        arguments=["2"],
    )

    assert out == "AURORA: 21\nAURORA: 3\n"


def test_args_with_wrong_arity_is_a_japanese_error(capsys):
    with pytest.raises(RuntimeError, match="args の引数は 0 個"):
        _run("say args(1);", capsys)


def test_user_recipe_named_args_wins(capsys):
    # 🍳 同名のレシピを定義した場合はそちらが優先される
    # （予約語ではない）。
    out = _run(
        'recipe args() { serve "自前"; } say args();',
        capsys,
        arguments=["卵"],
    )

    assert out == "AURORA: 自前\n"


def test_args_is_usable_inside_a_recipe(capsys):
    out = _run(
        "recipe first() { serve args()[0]; } say first();",
        capsys,
        arguments=["卵", "牛乳"],
    )

    assert out == "AURORA: 卵\n"


# 📌 asl run の引数
def test_run_passes_arguments_after_the_file(tmp_path, capsys):
    program = tmp_path / "shopping.asl"
    program.write_text("say args();", encoding="utf-8")

    code, out, err = _run_cli(
        ["run", str(program), "卵", "牛乳"], capsys
    )

    assert code == 0
    assert out == 'AURORA: ["卵", "牛乳"]\n'
    assert err == ""


def test_run_without_arguments_gives_empty_list(tmp_path, capsys):
    program = tmp_path / "shopping.asl"
    program.write_text("say args();", encoding="utf-8")

    code, out, _ = _run_cli(["run", str(program)], capsys)

    assert code == 0
    assert out == "AURORA: []\n"


def test_run_passes_dash_arguments_through(tmp_path, capsys):
    # ⌨️ ファイル名の後ろは - で始まるものもそのまま渡る。
    program = tmp_path / "shopping.asl"
    program.write_text("say args();", encoding="utf-8")

    code, out, _ = _run_cli(
        ["run", str(program), "-x", "--help"], capsys
    )

    assert code == 0
    assert out == 'AURORA: ["-x", "--help"]\n'


def test_run_skips_a_leading_double_dash_separator(tmp_path, capsys):
    program = tmp_path / "shopping.asl"
    program.write_text("say args();", encoding="utf-8")

    code, out, _ = _run_cli(
        ["run", str(program), "--", "--help", "--"], capsys
    )

    assert code == 0
    assert out == 'AURORA: ["--help", "--"]\n'


def test_run_keeps_spaces_inside_one_argument(tmp_path, capsys):
    program = tmp_path / "shopping.asl"
    program.write_text("say args();", encoding="utf-8")

    code, out, _ = _run_cli(
        ["run", str(program), "卵 牛乳", ""], capsys
    )

    assert code == 0
    assert out == 'AURORA: ["卵 牛乳", ""]\n'


def test_run_help_shows_an_example(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["run", "--help"])

    assert exit_info.value.code == 0
    out = capsys.readouterr().out
    assert "args()" in out
    assert "asl run shopping.asl 卵 牛乳" in out


# 📌 対話モードの引数
def test_repl_receives_arguments(capsys):
    lines = iter(["args()", ":quit"])

    assert (
        run_repl(
            input_fn=lambda prompt="": next(lines),
            arguments=["卵", "牛乳"],
        )
        == 0
    )

    # 💬 対話モードの式の値は AURORA: なしで表示される。
    assert '["卵", "牛乳"]' in capsys.readouterr().out


def test_repl_without_arguments_gives_empty_list(capsys):
    lines = iter(["args()", ":quit"])

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    assert "[]" in capsys.readouterr().out


def test_repl_help_mentions_args(capsys):
    lines = iter([":help", ":quit"])

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    assert "args()" in capsys.readouterr().out


def test_repl_command_line_arguments_reach_args(monkeypatch, capsys):
    # ⌨️ asl repl の後ろの引数も args() で受け取れる。
    lines = iter(["args()", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(lines)
    )

    code, out, _ = _run_cli(["repl", "卵", "--", "牛乳"], capsys)

    assert code == 0
    assert '["卵", "--", "牛乳"]' in out


# 📌 E2E（別プロセス）
def test_cli_e2e_passes_arguments(tmp_path):
    program = tmp_path / "shopping.asl"
    program.write_text(
        "say count(args()); say join(args(), \"と\");",
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(program),
            "卵",
            "牛乳",
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == "AURORA: 2\nAURORA: 卵と牛乳\n"
    assert result.stderr == ""
