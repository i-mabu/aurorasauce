"""Phase 47 リストの拡充 3 のテスト（#47）。

変換・分割・結合まわりを、字句解析から評価まで通して確認する。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 要素の変換
def test_map_list(capsys):
    out = _run(
        'say map_list(["1", "2.5"], "number");'
        'say map_list([1, true], "text");'
        'say map_list(["a", "Bc"], "upper");'
        'say map_list(["A", "Bc"], "lower");'
        'say map_list([" a ", "b"], "trim");'
        'say map_list([-1, 2.5], "abs");'
        'say map_list([-1, 2.5], "negate");'
        'say map_list([], "number");',
        capsys,
    )

    assert out == (
        "AURORA: [1, 2.5]\n"
        'AURORA: ["1", "true"]\n'
        'AURORA: ["A", "BC"]\n'
        'AURORA: ["a", "bc"]\n'
        'AURORA: ["a", "b"]\n'
        "AURORA: [1, 2.5]\n"
        "AURORA: [1, -2.5]\n"
        "AURORA: []\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('map_list([1], "sqrt")', "map_list の変換は"),
        ('map_list(["a"], "number")', "1 番目を数値に変換できません"),
        ('map_list([1], "upper")', "1 番目は文字列で"),
        ('map_list([true], "abs")', "1 番目は数値で"),
        ('map_list("abc", "upper")', "map_list に渡せるのはリストだけ"),
    ],
)
def test_map_list_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 型による絞り込み
def test_filter_list_type(capsys):
    out = _run(
        'say filter_list_type([1, "a", 2.5, true, [3], {"k": 1}], "数値");'
        'say filter_list_type([1, "a"], "文字列");'
        'say filter_list_type([1, true], "真偽値");'
        'say filter_list_type([[1], 2], "リスト");'
        'say filter_list_type([{"k": 1}, 2], "辞書");'
        'say filter_list_type([], "数値");',
        capsys,
    )

    assert out == (
        "AURORA: [1, 2.5]\n"
        'AURORA: ["a"]\n'
        "AURORA: [true]\n"
        "AURORA: [[1]]\n"
        'AURORA: [{"k": 1}]\n'
        "AURORA: []\n"
    )


def test_filter_list_type_bad_type_is_error(capsys):
    with pytest.raises(RuntimeError, match="filter_list_type の型は"):
        _run('say filter_list_type([1], "number");', capsys)


# 📌 分割
def test_partition_value(capsys):
    out = _run(
        "say partition_value([1, 2, 1.0, true, 3], 1);"
        'say partition_value(["a", "b"], "c");'
        "say partition_value([], 1);"
        "say partition_value([[1], [2], [1]], [1]);",
        capsys,
    )

    assert out == (
        "AURORA: [[1, 1.0], [2, true, 3]]\n"
        'AURORA: [[], ["a", "b"]]\n'
        "AURORA: [[], []]\n"
        "AURORA: [[[1], [1]], [[2]]]\n"
    )


def test_split_at(capsys):
    out = _run(
        'say split_at(["a", "b", "c"], 0);'
        'say split_at(["a", "b", "c"], 2);'
        'say split_at(["a", "b", "c"], 3);'
        "say split_at([], 0);"
        "say split_at([1, 2], 1.0);",
        capsys,
    )

    assert out == (
        'AURORA: [[], ["a", "b", "c"]]\n'
        'AURORA: [["a", "b"], ["c"]]\n'
        'AURORA: [["a", "b", "c"], []]\n'
        "AURORA: [[], []]\n"
        "AURORA: [[1], [2]]\n"
    )


@pytest.mark.parametrize(
    "source", ["split_at([1], -1)", "split_at([1], 2)", "split_at([1], 0.5)"]
)
def test_split_at_out_of_range_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="split_at"):
        _run(f"say {source};", capsys)


def test_windows(capsys):
    out = _run(
        "say windows([1, 2, 3, 4], 2);"
        "say windows([1, 2], 2);"
        "say windows([1, 2], 3);"
        "say windows([], 1);"
        "say windows([1, 2], 1);",
        capsys,
    )

    assert out == (
        "AURORA: [[1, 2], [2, 3], [3, 4]]\n"
        "AURORA: [[1, 2]]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [[1], [2]]\n"
    )


@pytest.mark.parametrize(
    "source", ["windows([1], 0)", "windows([1], -1)", "windows([1], 1.5)"]
)
def test_windows_bad_size_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="windows"):
        _run(f"say {source};", capsys)


# 📌 結合
def test_concat_lists(capsys):
    out = _run(
        "say concat_lists([1, 2], [3]);"
        "say concat_lists([1], [], [2, 3], []);"
        "say concat_lists([], []);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 3]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: []\n"
    )


def test_concat_lists_errors(capsys):
    with pytest.raises(RuntimeError, match="2 番目はリストで"):
        _run("say concat_lists([1], 2);", capsys)
    with pytest.raises(RuntimeError, match="引数は 2 個以上"):
        _run("say concat_lists([1]);", capsys)


def test_interleave(capsys):
    out = _run(
        'say interleave(["a", "b"], [1, 2]);'
        'say interleave(["a"], [1, 2, 3]);'
        'say interleave(["a", "b", "c"], [1]);'
        "say interleave([], []);",
        capsys,
    )

    assert out == (
        'AURORA: ["a", 1, "b", 2]\n'
        'AURORA: ["a", 1, 2, 3]\n'
        'AURORA: ["a", 1, "b", "c"]\n'
        "AURORA: []\n"
    )


def test_interleave_non_list_is_error(capsys):
    with pytest.raises(RuntimeError, match="interleave に渡せるのは"):
        _run("say interleave([1], 2);", capsys)


# 📌 転置と対応付けの逆向き
def test_transpose(capsys):
    out = _run(
        "say transpose([[1, 2, 3], [4, 5, 6]]);"
        "say transpose([[1], [2]]);"
        "say transpose([]);"
        "say transpose([[], []]);"
        "say transpose(transpose([[1, 2], [3, 4]]));",
        capsys,
    )

    assert out == (
        "AURORA: [[1, 4], [2, 5], [3, 6]]\n"
        "AURORA: [[1, 2]]\n"
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: [[1, 2], [3, 4]]\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("transpose([[1], 2])", "2 番目はリストで"),
        ("transpose([[1, 2], [3]])", "行の長さはそろえて"),
    ],
)
def test_transpose_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


def test_unzip_lists(capsys):
    out = _run(
        'say unzip_lists([["a", 1], ["b", 2]]);'
        "say unzip_lists([]);"
        "say unzip_lists(zip_lists([1, 2], [3, 4]));",
        capsys,
    )

    assert out == (
        'AURORA: [["a", "b"], [1, 2]]\n'
        "AURORA: [[], []]\n"
        "AURORA: [[1, 2], [3, 4]]\n"
    )


@pytest.mark.parametrize(
    "source", ["unzip_lists([[1]])", "unzip_lists([[1, 2, 3]])", "unzip_lists([1])"]
)
def test_unzip_lists_bad_pair_is_error(source, capsys):
    with pytest.raises(RuntimeError, match="2 個のリストで"):
        _run(f"say {source};", capsys)


# 📌 番号付け・累積和・隣との差
def test_enumerate_list(capsys):
    out = _run(
        'say enumerate_list(["卵", "牛乳"]);'
        "say enumerate_list([]);",
        capsys,
    )

    assert out == (
        'AURORA: [{"index": 0, "value": "卵"}, '
        '{"index": 1, "value": "牛乳"}]\n'
        "AURORA: []\n"
    )


def test_cumulative_sum_and_differences(capsys):
    out = _run(
        "say cumulative_sum([1, 2, 3]);"
        "say cumulative_sum([1.5, 2]);"
        "say cumulative_sum([]);"
        "say differences([10, 25, 20]);"
        "say differences([5]);"
        "say differences([]);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 3, 6]\n"
        "AURORA: [1.5, 3.5]\n"
        "AURORA: []\n"
        "AURORA: [15, -5]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'cumulative_sum([1, "a"])',
        "cumulative_sum([true])",
        'differences(["a", "b"])',
    ],
)
def test_numeric_list_errors(source, capsys):
    with pytest.raises(RuntimeError, match="数値だけのリスト"):
        _run(f"say {source};", capsys)


# 📌 元のリストは変わらない
def test_original_list_is_unchanged(capsys):
    out = _run(
        "add items = [3, 1, 2];"
        'say map_list(items, "negate");'
        "say split_at(items, 1);"
        "say windows(items, 2);"
        "say concat_lists(items, [4]);"
        "say items;",
        capsys,
    )

    assert out == (
        "AURORA: [-3, -1, -2]\n"
        "AURORA: [[3], [1, 2]]\n"
        "AURORA: [[3, 1], [1, 2]]\n"
        "AURORA: [3, 1, 2, 4]\n"
        "AURORA: [3, 1, 2]\n"
    )


def test_list_expansion3_error_can_be_rescued(capsys):
    out = _run(
        "try { say split_at([1], 2); }"
        "rescue problem { say problem; }",
        capsys,
    )

    assert "split_at の位置 2 は範囲外です" in out


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe windows(items, size) { serve size; }"
        "say windows([1, 2], 2);",
        capsys,
    )

    assert out == "AURORA: 2\n"


def test_wrong_argument_count_is_error(capsys):
    with pytest.raises(RuntimeError, match="map_list の引数は 2 個"):
        _run("say map_list([1]);", capsys)


# 📌 対話モード
def test_repl_list_expansion3_builtins(capsys):
    out = _run_repl(
        ":help\n"
        'map_list(["1"], "number")\n'
        "cumulative_sum([1, 2])\n"
        ":quit\n",
        capsys,
    )

    assert "map_list(list" in out
    assert "\n[1]\n" in out
    assert out.rstrip().endswith("[1, 3]")


# 📌 E2E
def test_cli_runs_list_expansion3_program(tmp_path):
    program = tmp_path / "arranging.asl"
    program.write_text(
        'say map_list(["1", "2"], "number");\n'
        "say transpose([[1, 2], [3, 4]]);\n"
        "say differences([10, 25, 20]);\n",
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == (
        "AURORA: [1, 2]\n"
        "AURORA: [[1, 3], [2, 4]]\n"
        "AURORA: [15, -5]\n"
    )
    assert result.stderr == ""
