"""Phase 143 統計の拡充 11 のテスト（#143）。

interpercentile_range / decile_ratio / quartile_ratio /
coefficient_of_quartile_variation /
coefficient_of_range_variation / trimmed_variance /
winsorized_variance / trimmed_standard_deviation /
qn_scale_estimator / sn_scale_estimator /
normalized_entropy / renyi_entropy /
effective_number_of_species を確認する。
元のリストは変えない。
"""

import subprocess
import sys
from pathlib import Path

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


def _error(source: str) -> str:
    try:
        Evaluator().evaluate(_parse(source))
    except RuntimeError as caught:
        return str(caught)
    raise AssertionError("エラーになりませんでした")


# 📌 百分位数の差と比
def test_percentile_difference_and_ratios(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say interpercentile_range(scores, 90, 10);"
        " say interpercentile_range(scores, 50, 50);"
        " say decile_ratio(scores);"
        " say quartile_ratio(scores);"
        " say coefficient_of_quartile_variation(scores);"
        " say coefficient_of_range_variation(scores);"
        " say coefficient_of_range_variation([5, 5]);"
        " say scores;",
        capsys,
    )

    # 💡 百分位数は percentile と同じ線形補間で、
    # 10 百分位数は 5.1、90 百分位数は 13。
    assert out == (
        "AURORA: 7.899999999999999\n"
        "AURORA: 0\n"
        "AURORA: 2.549019607843137\n"
        "AURORA: 1.3703703703703705\n"
        "AURORA: 0.15625\n"
        "AURORA: 0.7391304347826086\n"
        "AURORA: 0.0\n"
        "AURORA: [3, 6, 8, 7, 9, 8, 10, 20]\n"
    )


# 📌 両端を除いた・寄せたばらつき
def test_trimmed_and_winsorized_spread(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say trimmed_variance(scores, 25);"
        " say winsorized_variance(scores, 25);"
        " say trimmed_standard_deviation(scores, 25);"
        " say trimmed_variance(scores, 0);"
        " say variance(scores);"
        " say scores;",
        capsys,
    )

    # 💡 割合 25 では両端 2 個ずつを除く・寄せる。
    # 割合 0 の trimmed_variance は variance と一致する。
    assert out == (
        "AURORA: 0.5\n"
        "AURORA: 0.75\n"
        "AURORA: 0.7071067811865476\n"
        "AURORA: 21.609375\n"
        "AURORA: 21.609375\n"
        "AURORA: [3, 6, 8, 7, 9, 8, 10, 20]\n"
    )


# 📌 外れ値に強い尺度
def test_robust_scale_estimators(capsys):
    out = _run(
        "say qn_scale_estimator([1, 2, 3, 4]);"
        " say sn_scale_estimator([1, 2, 3, 4]);"
        " say qn_scale_estimator([5, 5, 5]);"
        " say sn_scale_estimator([5, 5, 5]);"
        " say qn_scale_estimator([0, 10]);"
        " say sn_scale_estimator([0, 10]);",
        capsys,
    )

    assert out == (
        "AURORA: 2.2219\n"
        "AURORA: 1.1926\n"
        "AURORA: 0.0\n"
        "AURORA: 0.0\n"
        "AURORA: 22.219\n"
        "AURORA: 0.0\n"
    )


# 📌 割合の散らばり
def test_entropy_measures(capsys):
    out = _run(
        "say normalized_entropy([1, 1, 2]);"
        " say normalized_entropy([1, 1, 1]);"
        " say normalized_entropy([4]);"
        " say renyi_entropy([1, 1, 2], 0);"
        " say renyi_entropy([1, 1, 2], 2);"
        " say renyi_entropy([0, 1, 1], 2);"
        " say effective_number_of_species([1, 1, 2]);"
        " say effective_number_of_species([1, 1, 1]);"
        " say effective_number_of_species([4]);",
        capsys,
    )

    # 💡 均等なら正規化エントロピーは 1、有効な種類数は
    # 正の要素の個数と一致する。1 つに集まれば 0 と 1。
    assert out == (
        "AURORA: 0.9463946303571862\n"
        "AURORA: 1.0\n"
        "AURORA: 0.0\n"
        "AURORA: 1.584962500721156\n"
        "AURORA: 1.415037499278844\n"
        "AURORA: 1.0\n"
        "AURORA: 2.82842712474619\n"
        "AURORA: 2.9999999999999996\n"
        "AURORA: 1.0\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
def test_statistics_expansion11_errors():
    cases = [
        ("say interpercentile_range([], 90, 10);", "空のリスト"),
        (
            "say interpercentile_range([1, 2], 101, 10);",
            "0 から 100",
        ),
        (
            "say interpercentile_range([1, 2], 10, 90);",
            "高い側",
        ),
        (
            "say interpercentile_range([1, 2], \"90\", 10);",
            "有限の数値",
        ),
        ("say decile_ratio([0, 0, 10]);", "10 百分位数が 0"),
        ("say quartile_ratio([0, 0, 10]);", "第 1 四分位数が 0"),
        (
            "say coefficient_of_quartile_variation([-1, 1]);",
            "合計が 0",
        ),
        (
            "say coefficient_of_range_variation([-1, 1]);",
            "合計が 0",
        ),
        ("say trimmed_variance([1, 2], 50);", "0 以上 50 未満"),
        ("say winsorized_variance([1, 2], -1);", "0 以上 50 未満"),
        (
            "say trimmed_standard_deviation([1, 2], \"25\");",
            "有限の数値",
        ),
        ("say qn_scale_estimator([5]);", "2 個以上"),
        ("say sn_scale_estimator([5]);", "2 個以上"),
        ("say normalized_entropy([-1, 2]);", "0 以上"),
        ("say normalized_entropy([0, 0]);", "正の数値"),
        ("say renyi_entropy([1, 2], 1);", "1 以外"),
        ("say renyi_entropy([1, 2], -1);", "0 以上"),
        ("say renyi_entropy([1, 2], \"2\");", "有限の数値"),
        (
            "say effective_number_of_species([0, 0]);",
            "正の数値",
        ),
        ("say decile_ratio([1, 2], 3);", "引数"),
    ]
    for source, fragment in cases:
        message = _error(source)
        assert message.startswith("line 1:"), message
        assert fragment in message, message


# 📌 try / rescue で受け止められる
def test_statistics_expansion11_rescue(capsys):
    out = _run(
        "try { say renyi_entropy([1, 1, 2], 1); }"
        " rescue { say \"次数は 1 以外です\"; }",
        capsys,
    )

    assert out == "AURORA: 次数は 1 以外です\n"


# 📌 同名のレシピが優先される
def test_statistics_expansion11_recipe_priority(capsys):
    out = _run(
        "recipe decile_ratio(values) { serve \"自前\"; }"
        " say decile_ratio([1, 2]);",
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 対話モードの :help に説明が出る
def test_repl_help_lists_statistics_expansion11(capsys):
    lines = iter([":help", ":quit"])
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "interpercentile_range" in out
    assert "decile_ratio" in out
    assert "trimmed_variance" in out
    assert "qn_scale_estimator" in out
    assert "normalized_entropy" in out
    assert "effective_number_of_species" in out


# 📌 サンプルが実行できる
def test_cli_runs_dispersing_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/dispersing.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 次数は 1 以外です\n" in result.stdout
