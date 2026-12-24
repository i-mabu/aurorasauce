"""抜け穴修正の回帰テスト。

小数の合計が Python の版（3.11 の素朴な加算と 3.12 以降の
補償付き加算）で末尾の桁まで一致すること、BOM 付きソースを
読めること、大きすぎる合計が日本語エラーになることを確認する。
"""

import pytest

from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser


def _run(source: str, capsys) -> str:
    program = Parser(Lexer(source).tokenize()).parse()
    Evaluator().evaluate(program)
    return capsys.readouterr().out


# 📌 小数の合計は版によらず math.fsum と同じ結果になる
def test_float_sums_are_version_independent(capsys):
    out = _run(
        "say sum([10000000000000000.0, 1.0, -10000000000000000.0]);"
        "say average([10000000000000000.0, 1.0,"
        " -10000000000000000.0]);"
        'say sum_values({"a": 10000000000000000.0, "b": 1.0,'
        ' "c": -10000000000000000.0});'
        'say average_values({"a": 10000000000000000.0, "b": 1.0,'
        ' "c": -10000000000000000.0});',
        capsys,
    )

    assert out == (
        "AURORA: 1.0\n"
        "AURORA: 0.3333333333333333\n"
        "AURORA: 1.0\n"
        "AURORA: 0.3333333333333333\n"
    )


# 📌 整数だけの合計は整数のまま
def test_integer_sum_stays_integer(capsys):
    assert _run("say sum([1, 2, 3]);", capsys) == "AURORA: 6\n"


# 📌 BOM 付きソースでも読める
def test_bom_source_runs(capsys):
    assert _run("﻿say 1;", capsys) == "AURORA: 1\n"


# 📌 float 化できない巨大な整数と小数の混合は日本語エラー
def test_huge_mixed_sum_is_japanese_error(capsys):
    huge = "1" + "0" * 400
    with pytest.raises(RuntimeError, match="計算結果が大きすぎます"):
        _run(f"say sum([{huge}, 1.0]);", capsys)
