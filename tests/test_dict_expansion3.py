"""Phase 48 辞書の拡充 3 のテスト（#48）。

集計・比較・変換まわりを、字句解析から評価まで通して確認する。
"""

import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


# 📌 集計
def test_sum_and_average_values(capsys):
    out = _run(
        'say sum_values({"卵": 2, "牛乳": 1.5});'
        "say sum_values({});"
        'say average_values({"卵": 2, "牛乳": 1, "小麦粉": 3});',
        capsys,
    )

    assert out == "AURORA: 3.5\nAURORA: 0\nAURORA: 2.0\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('sum_values({"卵": "2"})', "キー '卵' の値は有限の数値"),
        ('sum_values({"済み": true})', "キー '済み' の値は有限の数値"),
        ("average_values({})", "空の辞書の平均は求められません"),
        ("sum_values([])", "sum_values に渡せるのは辞書だけ"),
    ],
)
def test_sum_and_average_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


def test_min_and_max_entry(capsys):
    out = _run(
        'say min_entry({"卵": 2, "牛乳": 1, "小麦粉": 1});'
        'say max_entry({"卵": 2, "牛乳": 1});'
        'say min_entry({"b": "牛乳", "a": "卵"});'
        'say max_entry({"b": "牛乳", "a": "卵"});',
        capsys,
    )

    assert out == (
        'AURORA: {"key": "牛乳", "value": 1}\n'
        'AURORA: {"key": "卵", "value": 2}\n'
        'AURORA: {"key": "a", "value": "卵"}\n'
        'AURORA: {"key": "b", "value": "牛乳"}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("min_entry({})", "空の辞書のmin_entryは取り出せません"),
        ('max_entry({"卵": 2, "メモ": "要確認"})', "数値だけ・文字列だけ"),
        ('min_entry({"済み": true})', "数値だけ・文字列だけ"),
    ],
)
def test_min_and_max_entry_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


def test_type_counts(capsys):
    out = _run(
        'say type_counts({"卵": 2, "メモ": "要確認", '
        '"済み": true, "牛乳": 1, "材料": [1], "詳細": {}});'
        "say type_counts({});",
        capsys,
    )

    assert out == (
        'AURORA: {"数値": 2, "文字列": 1, "真偽値": 1, '
        '"リスト": 1, "辞書": 1}\n'
        "AURORA: {}\n"
    )


# 📌 比較
def test_key_comparisons(capsys):
    out = _run(
        'add stock = {"卵": 2, "牛乳": 1, "小麦粉": 3};'
        'add tomorrow = {"卵": 4, "牛乳": 1.0, "砂糖": 1};'
        "say common_keys(stock, tomorrow);"
        "say diff_keys(stock, tomorrow);"
        "say diff_keys(tomorrow, stock);"
        "say changed_keys(stock, tomorrow);"
        'say changed_keys({"材料": [1]}, {"材料": [1]});'
        "say common_keys({}, stock);",
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: ["小麦粉"]\n'
        'AURORA: ["砂糖"]\n'
        'AURORA: ["卵"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
    )


def test_key_comparison_requires_dicts(capsys):
    with pytest.raises(
        RuntimeError, match="common_keys に渡せるのは辞書だけ"
    ):
        _run("say common_keys({}, []);", capsys)


# 📌 変換
def test_deep_merge(capsys):
    out = _run(
        'add dish = {"材料": {"卵": 2, "牛乳": 1}, '
        '"名前": "パンケーキ"};'
        'say deep_merge(dish, {"材料": {"卵": 3, "砂糖": 1}});'
        'say deep_merge(dish, {"材料": "なし"});'
        "say dish;",
        capsys,
    )

    assert out == (
        'AURORA: {"材料": {"卵": 3, "牛乳": 1, "砂糖": 1}, '
        '"名前": "パンケーキ"}\n'
        'AURORA: {"材料": "なし", "名前": "パンケーキ"}\n'
        'AURORA: {"材料": {"卵": 2, "牛乳": 1}, '
        '"名前": "パンケーキ"}\n'
    )


def test_flatten_dict(capsys):
    out = _run(
        'add dish = {"材料": {"卵": 2, "詳細": {"産地": "近所"}}, '
        '"名前": "パンケーキ", "空": {}, "手順": [1, 2]};'
        "say flatten_dict(dish);"
        'say flatten_dict(dish, "/");'
        "say flatten_dict({});"
        "say dish;",
        capsys,
    )

    assert out == (
        'AURORA: {"材料.卵": 2, "材料.詳細.産地": "近所", '
        '"名前": "パンケーキ", "空": {}, "手順": [1, 2]}\n'
        'AURORA: {"材料/卵": 2, "材料/詳細/産地": "近所", '
        '"名前": "パンケーキ", "空": {}, "手順": [1, 2]}\n'
        "AURORA: {}\n"
        'AURORA: {"材料": {"卵": 2, "詳細": {"産地": "近所"}}, '
        '"名前": "パンケーキ", "空": {}, "手順": [1, 2]}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('flatten_dict({}, "")', "区切りは空でない文字列"),
        ("flatten_dict({}, 1)", "区切りは空でない文字列"),
        (
            'flatten_dict({"材料.卵": 1, "材料": {"卵": 2}})',
            "キー '材料.卵' が重なっています",
        ),
    ],
)
def test_flatten_dict_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


def test_prefix_and_scale_values(capsys):
    out = _run(
        'add stock = {"卵": 2, "牛乳": 1.5};'
        'say prefix_keys(stock, "在庫:");'
        'say prefix_keys(stock, "");'
        "say scale_values(stock, 2);"
        "say scale_values(stock, 0);"
        "say scale_values({}, 2);"
        "say stock;",
        capsys,
    )

    assert out == (
        'AURORA: {"在庫:卵": 2, "在庫:牛乳": 1.5}\n'
        'AURORA: {"卵": 2, "牛乳": 1.5}\n'
        'AURORA: {"卵": 4, "牛乳": 3.0}\n'
        'AURORA: {"卵": 0, "牛乳": 0.0}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": 2, "牛乳": 1.5}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("prefix_keys({}, 1)", "接頭辞は文字列"),
        ('scale_values({"卵": "2"}, 2)', "キー '卵' の値は有限の数値"),
        ('scale_values({}, "2")', "倍率は有限の数値"),
        ('scale_values({}, true)', "倍率は有限の数値"),
    ],
)
def test_prefix_and_scale_errors(source, message, capsys):
    with pytest.raises(RuntimeError, match=message):
        _run(f"say {source};", capsys)


# 📌 エラーの行番号と受け止め
def test_errors_have_line_numbers_and_can_be_rescued(capsys):
    out = _run(
        "try {\n"
        "  say average_values({});\n"
        "} rescue problem {\n"
        "  say problem;\n"
        "}",
        capsys,
    )

    assert out.startswith("AURORA: line 2: ")


def test_wrong_argument_count_is_error(capsys):
    with pytest.raises(RuntimeError):
        _run("say sum_values({}, {});", capsys)


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe sum_values(d) { serve "自前"; }'
        ' recipe common_keys(a, b) { serve "自前"; }'
        ' recipe flatten_dict(d) { serve "自前"; }'
        " say sum_values({});"
        " say common_keys({}, {});"
        " say flatten_dict({});",
        capsys,
    )

    assert out == "AURORA: 自前\n" * 3


# 📌 CLI と対話モード
def test_cli_runs_pantry_totals_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "pantry_totals.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 空の辞書の平均は求められません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_dict_expansion3(capsys):
    lines = iter(
        [
            ":help",
            'sum_values({"卵": 2, "牛乳": 1})',
            'flatten_dict({"材料": {"卵": 2}})',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "sum_values" in out
    assert "scale_values" in out
    assert out.endswith('3\n{"材料.卵": 2}\n')
