"""Phase 154 統計の拡充 12 のテスト（#154）。

winsorized_standard_deviation / trimmed_sample_variance /
trimmed_sample_standard_deviation /
winsorized_sample_variance /
winsorized_sample_standard_deviation /
normalized_median_absolute_deviation /
shamos_scale_estimator / biweight_location /
biweight_midvariance / tsallis_entropy / hill_number /
inverse_simpson_index / berger_parker_index を確認する。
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


# 📌 両端を除いた・寄せた標本のばらつき
def test_trimmed_and_winsorized_sample_spread(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say winsorized_standard_deviation(scores, 25);"
        " say trimmed_sample_variance(scores, 25);"
        " say trimmed_sample_standard_deviation(scores, 25);"
        " say winsorized_sample_variance(scores, 25);"
        " say winsorized_sample_standard_deviation(scores, 25);"
        " say scores;",
        capsys,
    )

    # 💡 25% では両端 2 個ずつを扱う。取り除くと
    # [7, 8, 8, 9]、寄せると [7, 7, 7, 8, 8, 9, 9, 9]。
    assert out == (
        "AURORA: 0.8660254037844386\n"
        "AURORA: 0.6666666666666666\n"
        "AURORA: 0.816496580927726\n"
        "AURORA: 0.8571428571428571\n"
        "AURORA: 0.9258200997725514\n"
        "AURORA: [3, 6, 8, 7, 9, 8, 10, 20]\n"
    )


# 📌 割合 0 では通常の分散・標準偏差と一致する
def test_zero_percent_matches_plain_spread(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say winsorized_standard_deviation(scores, 0);"
        " say standard_deviation(scores);"
        " say trimmed_sample_variance(scores, 0);"
        " say sample_variance(scores);",
        capsys,
    )

    lines = out.splitlines()
    assert lines[0] == lines[1]
    assert lines[2] == lines[3]


# 📌 外れ値に強い尺度と代表値
def test_robust_scale_and_location(capsys):
    out = _run(
        "add scores = [3, 6, 8, 7, 9, 8, 10, 20];"
        " say normalized_median_absolute_deviation(scores);"
        " say shamos_scale_estimator(scores);"
        " say biweight_location(scores);"
        " say biweight_midvariance(scores);"
        " say normalized_median_absolute_deviation([5, 5, 5]);"
        " say shamos_scale_estimator([5, 5, 5]);"
        " say biweight_location([5, 5, 5]);"
        " say biweight_midvariance([5, 5, 5]);",
        capsys,
    )

    # 💡 中央値は 8、MAD は 1.5 なので正規化 MAD は
    # 1.4826 × 1.5。一定の値だけなら尺度は 0。
    assert out == (
        "AURORA: 2.2239\n"
        "AURORA: 3.1450739999999997\n"
        "AURORA: 7.616775833414801\n"
        "AURORA: 6.598662890067602\n"
        "AURORA: 0.0\n"
        "AURORA: 0.0\n"
        "AURORA: 5.0\n"
        "AURORA: 0.0\n"
    )


# 📌 割合の散らばりの続き
def test_share_dispersion(capsys):
    out = _run(
        "add shares = [2, 1, 1, 0];"
        " say tsallis_entropy(shares, 2);"
        " say tsallis_entropy(shares, 0);"
        " say tsallis_entropy([4], 2);"
        " say hill_number(shares, 0);"
        " say hill_number(shares, 1);"
        " say hill_number(shares, 2);"
        " say inverse_simpson_index(shares);"
        " say berger_parker_index(shares);"
        " say hill_number([1, 1, 1], 2);"
        " say berger_parker_index([1, 1, 1]);",
        capsys,
    )

    # 💡 割合は 0.5・0.25・0.25。2 乗の合計は 0.375。
    assert out == (
        "AURORA: 0.9016844005556022\n"
        "AURORA: 2.8853900817779268\n"
        "AURORA: 0.0\n"
        "AURORA: 3.0\n"
        "AURORA: 2.82842712474619\n"
        "AURORA: 2.6666666666666665\n"
        "AURORA: 2.6666666666666665\n"
        "AURORA: 0.5\n"
        "AURORA: 3.0\n"
        "AURORA: 0.3333333333333333\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
def test_statistics_expansion12_errors():
    cases = [
        ("say trimmed_sample_variance([], 25);", "空のリスト"),
        (
            "say winsorized_standard_deviation([1, 2], 50);",
            "0 以上 50 未満",
        ),
        (
            "say trimmed_sample_variance([1, 2], -1);",
            "0 以上 50 未満",
        ),
        (
            "say winsorized_sample_variance([1, 2], \"25\");",
            "有限の数値",
        ),
        # 💡 両端を除いた後に 1 個だけでは標本の
        # ばらつきを決められない。
        (
            "say trimmed_sample_variance([1, 2, 3], 40);",
            "2 個以上",
        ),
        ("say winsorized_sample_variance([5], 0);", "2 個以上"),
        ("say shamos_scale_estimator([5]);", "2 個以上"),
        (
            "say normalized_median_absolute_deviation([\"a\"]);",
            "数値だけ",
        ),
        ("say tsallis_entropy([-1, 2], 2);", "0 以上"),
        ("say tsallis_entropy([0, 0], 2);", "正の数値"),
        ("say tsallis_entropy([1, 2], 1);", "1 以外"),
        ("say tsallis_entropy([1, 2], -1);", "0 以上"),
        ("say hill_number([1, 2], -1);", "0 以上"),
        ("say hill_number([1, 2], \"2\");", "有限の数値"),
        ("say inverse_simpson_index([0, 0]);", "正の数値"),
        ("say berger_parker_index([-1, 2]);", "0 以上"),
        ("say berger_parker_index([1, 2], 3);", "引数"),
    ]
    for source, fragment in cases:
        message = _error(source)
        assert message.startswith("line 1:"), message
        assert fragment in message, message


# 📌 try / rescue で受け止められる
def test_statistics_expansion12_rescue(capsys):
    out = _run(
        "try { say tsallis_entropy([1, 1, 2], 1); }"
        " rescue { say \"次数は 1 以外です\"; }",
        capsys,
    )

    assert out == "AURORA: 次数は 1 以外です\n"


# 📌 同名のレシピが優先される
def test_statistics_expansion12_recipe_priority(capsys):
    out = _run(
        "recipe hill_number(values, order) { serve \"自前\"; }"
        " say hill_number([1, 2], 2);",
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 対話モードの :help に説明が出る
def test_repl_help_lists_statistics_expansion12(capsys):
    lines = iter([":help", ":quit"])
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "winsorized_standard_deviation" in out
    assert "trimmed_sample_variance" in out
    assert "normalized_median_absolute_deviation" in out
    assert "shamos_scale_estimator" in out
    assert "biweight_location" in out
    assert "tsallis_entropy" in out
    assert "hill_number" in out
    assert "berger_parker_index" in out


# 📌 サンプルが実行できる
def test_cli_runs_robustness_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/robustness.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 次数は 1 以外です\n" in result.stdout
