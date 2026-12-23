"""Phase 44 統計の拡充 2 のテスト（#44）。

value_range / interquartile_range / mean_absolute_deviation /
median_absolute_deviation / coefficient_of_variation /
geometric_mean / harmonic_mean / root_mean_square /
trimmed_mean / deciles / covariance / sample_covariance /
correlation を確認する。元のリストは変えない。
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


def _error(source: str) -> str:
    with pytest.raises(RuntimeError) as caught:
        Evaluator().evaluate(_parse(source))
    return str(caught.value)


# 📌 範囲と四分位範囲
def test_value_and_interquartile_range(capsys):
    out = _run(
        "say value_range([8, 6, 9, 6, 7, 10, 6, 8]);"
        " say interquartile_range([8, 6, 9, 6, 7, 10, 6, 8]);"
        " say value_range([5]);"
        " say interquartile_range([5]);"
        " say value_range([-2.5, 2.5]);",
        capsys,
    )

    assert out == (
        "AURORA: 4\n"
        "AURORA: 2.25\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 5.0\n"
    )


# 📌 絶対偏差と変動係数
def test_absolute_deviations_and_variation(capsys):
    out = _run(
        "say mean_absolute_deviation([8, 6, 9, 6, 7, 10, 6, 8]);"
        " say median_absolute_deviation([8, 6, 9, 6, 7, 10, 6, 8]);"
        " say coefficient_of_variation([10, 10, 10]);"
        " say coefficient_of_variation([-10, -20]);",
        capsys,
    )

    # 💡 変動係数は平均の絶対値で割るため、負の平均でも正になる。
    assert out == (
        "AURORA: 1.25\n"
        "AURORA: 1.5\n"
        "AURORA: 0.0\n"
        "AURORA: 0.3333333333333333\n"
    )


def test_coefficient_of_variation_zero_mean():
    assert "平均が 0" in _error(
        "say coefficient_of_variation([-1, 1]);"
    )


# 📌 幾何平均・調和平均・二乗平均
def test_other_means(capsys):
    out = _run(
        "say geometric_mean([2, 8]);"
        " say geometric_mean([5]);"
        " say harmonic_mean([2, 2, 4, 4]);"
        " say root_mean_square([3, 4]);"
        " say root_mean_square([-5]);",
        capsys,
    )

    assert out == (
        "AURORA: 4.0\n"
        "AURORA: 5.0\n"
        "AURORA: 2.6666666666666665\n"
        "AURORA: 3.5355339059327378\n"
        "AURORA: 5.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say geometric_mean([0, 1]);",
        "say geometric_mean([-1, 1]);",
        "say harmonic_mean([0, 1]);",
        "say harmonic_mean([-1, 1]);",
    ],
)
def test_positive_means_reject_non_positive(source):
    assert "正の数値だけ" in _error(source)


# 📌 刈り込み平均と十分位数
def test_trimmed_mean_and_deciles(capsys):
    out = _run(
        "say trimmed_mean([1, 2, 3, 4, 100], 20);"
        " say trimmed_mean([1, 2, 3, 4, 100], 0);"
        " say trimmed_mean([10, 20], 49);"
        " say deciles([0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]);"
        " say deciles([7]);",
        capsys,
    )

    # 💡 切り取る個数は割合から切り捨てるため、2 個の 49% では
    # どちらも切り取らない。
    assert out == (
        "AURORA: 3.0\n"
        "AURORA: 22.0\n"
        "AURORA: 15.0\n"
        "AURORA: [10, 20, 30, 40, 50, 60, 70, 80, 90]\n"
        "AURORA: [7, 7, 7, 7, 7, 7, 7, 7, 7]\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say trimmed_mean([1, 2], -1);",
        "say trimmed_mean([1, 2], 50);",
        'say trimmed_mean([1, 2], "20");',
        "say trimmed_mean([1, 2], true);",
    ],
)
def test_trimmed_mean_rejects_bad_percent(source):
    assert "trimmed_mean の割合" in _error(source)


# 📌 共分散と相関
def test_covariance_and_correlation(capsys):
    out = _run(
        "say covariance([1, 2, 3], [2, 4, 6]);"
        " say sample_covariance([1, 2, 3], [2, 4, 6]);"
        " say correlation([1, 2, 3], [2, 4, 6]);"
        " say correlation([1, 2, 3], [6, 4, 2]);"
        " say covariance([5], [7]);",
        capsys,
    )

    assert out == (
        "AURORA: 1.3333333333333333\n"
        "AURORA: 2.0\n"
        "AURORA: 1.0\n"
        "AURORA: -1.0\n"
        "AURORA: 0.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say covariance([1, 2], [1]);",
        "say sample_covariance([1], [2]);",
        "say correlation([5, 5], [1, 2]);",
        "say correlation([1, 2], [5, 5]);",
        'say covariance([1, 2], "x");',
        "say covariance([1, true], [1, 2]);",
        "say covariance([], []);",
    ],
)
def test_paired_statistics_errors(source):
    assert "line 1:" in _error(source)


# 📌 形の違う入力と元のリスト
@pytest.mark.parametrize(
    "source",
    [
        "say value_range([]);",
        'say deciles(["a"]);',
        "say root_mean_square([true]);",
        "say geometric_mean(5);",
        "say value_range([1, 2], [3]);",
        "say trimmed_mean([1, 2]);",
    ],
)
def test_statistics_expansion2_errors(source):
    assert "line 1:" in _error(source)


def test_keeps_original_order_and_try_rescue(capsys):
    out = _run(
        "add scores = [9, 1, 5];"
        " say trimmed_mean(scores, 0); say scores;"
        " try { say deciles([]); }"
        ' rescue problem { say "まだありません"; }',
        capsys,
    )

    assert out == (
        "AURORA: 5.0\n"
        "AURORA: [9, 1, 5]\n"
        "AURORA: まだありません\n"
    )


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe value_range(list) { serve 99; }"
        " say value_range([1, 2]);",
        capsys,
    )

    assert out == "AURORA: 99\n"


# 📌 対話モードと CLI
def test_repl_statistics_expansion2_and_help(monkeypatch, capsys):
    lines = iter(
        ["correlation([1, 2, 3], [2, 4, 6])", ":help", ":quit"]
    )
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(lines)
    )

    assert run_repl() == 0
    out = capsys.readouterr().out
    assert "\n1.0\n" in out
    assert "value_range" in out
    assert "correlation" in out


def test_cli_run_distribution_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/distribution.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 0.9205746178983234\n" in result.stdout
    assert result.stdout.endswith("AURORA: 相関は求められません\n")
