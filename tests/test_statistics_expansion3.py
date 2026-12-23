"""Phase 55 統計の拡充 3 のテスト（#55）。

skewness / excess_kurtosis / midrange / midhinge / trimean /
quintiles / ranks / percentile_rank / z_scores /
winsorized_mean / weighted_mean / histogram_counts /
iqr_outliers を確認する。元のリストは変えない。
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


# 📌 分布の形
def test_skewness_and_kurtosis(capsys):
    out = _run(
        "say skewness([1, 2, 3, 4, 5]);"
        " say skewness([1, 1, 1, 2, 10]);"
        " say skewness([10, 10, 10, 9, 1]);"
        " say excess_kurtosis([1, 2, 3, 4, 5]);"
        " say excess_kurtosis([0, 0, 0, 0, 10]);",
        capsys,
    )

    # 💡 対称なら歪度は 0、右に裾が長ければ正、左なら負。
    assert out == (
        "AURORA: 0.0\n"
        "AURORA: 1.4565472846013436\n"
        "AURORA: -1.4565472846013436\n"
        "AURORA: -1.3\n"
        "AURORA: 0.25\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say skewness([5, 5, 5]);",
        "say excess_kurtosis([5]);",
    ],
)
def test_shape_rejects_constant(source):
    assert "一定の値だけ" in _error(source)


# 📌 中点系の代表値と五分位数
def test_midpoints_and_quintiles(capsys):
    out = _run(
        "say midrange([8, 6, 9]);"
        " say midhinge([8, 6, 9, 6, 7, 10, 6, 8]);"
        " say trimean([8, 6, 9, 6, 7, 10, 6, 8]);"
        " say quintiles([0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]);"
        " say quintiles([7]);"
        " say midrange([5]);",
        capsys,
    )

    assert out == (
        "AURORA: 7.5\n"
        "AURORA: 7.125\n"
        "AURORA: 7.3125\n"
        "AURORA: [20, 40, 60, 80]\n"
        "AURORA: [7, 7, 7, 7]\n"
        "AURORA: 5.0\n"
    )


# 📌 順位
def test_ranks_and_percentile_rank(capsys):
    out = _run(
        "say ranks([10, 20, 20, 30, 20]);"
        " say ranks([30, 10, 20]);"
        " say ranks([5]);"
        " say percentile_rank([10, 20, 20, 30], 20);"
        " say percentile_rank([10, 20, 30], 5);"
        " say percentile_rank([10, 20, 30], 99);",
        capsys,
    )

    # 💡 同じ値は占める順位の平均。百分位順位は同じ値の
    # 半分を数えるため、範囲外の値は 0 と 100 になる。
    assert out == (
        "AURORA: [1, 3, 3, 5, 3]\n"
        "AURORA: [3, 1, 2]\n"
        "AURORA: [1]\n"
        "AURORA: 50.0\n"
        "AURORA: 0.0\n"
        "AURORA: 100.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say percentile_rank([1, 2], "2");',
        "say percentile_rank([1, 2], true);",
    ],
)
def test_percentile_rank_rejects_bad_value(source):
    assert "percentile_rank の値" in _error(source)


# 📌 標準化
def test_z_scores(capsys):
    out = _run(
        "say z_scores([10, 20, 30]);"
        " say z_scores([5, 5, 5]);"
        " say z_scores([7]);",
        capsys,
    )

    # 💡 一定の値だけなら、ばらつきが無いので全部 0。
    assert out == (
        "AURORA: [-1.224744871391589, 0.0, 1.224744871391589]\n"
        "AURORA: [0.0, 0.0, 0.0]\n"
        "AURORA: [0.0]\n"
    )


# 📌 ウィンザー化平均と重み付き平均
def test_winsorized_and_weighted_mean(capsys):
    out = _run(
        "say winsorized_mean([1, 2, 3, 4, 100], 20);"
        " say winsorized_mean([1, 2, 3, 4, 100], 0);"
        " say winsorized_mean([10, 20], 49);"
        " say weighted_mean([10, 20], [1, 3]);"
        " say weighted_mean([10, 20, 30], [0, 1, 0]);",
        capsys,
    )

    # 💡 寄せる個数は割合から切り捨てるため、2 個の 49% では
    # どちらも寄せない。重み 0 の値は平均に入らない。
    assert out == (
        "AURORA: 3.0\n"
        "AURORA: 22.0\n"
        "AURORA: 15.0\n"
        "AURORA: 17.5\n"
        "AURORA: 20.0\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say winsorized_mean([1, 2], -1);",
        "say winsorized_mean([1, 2], 50);",
        'say winsorized_mean([1, 2], "20");',
        "say weighted_mean([1, 2], [1]);",
        "say weighted_mean([1, 2], [1, -1]);",
        "say weighted_mean([1, 2], [0, 0]);",
        'say weighted_mean([1, 2], "x");',
        "say weighted_mean([1, true], [1, 1]);",
    ],
)
def test_winsorized_and_weighted_errors(source):
    assert "line 1:" in _error(source)


# 📌 ヒストグラムと外れ値
def test_histogram_and_outliers(capsys):
    out = _run(
        "say histogram_counts([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5);"
        " say histogram_counts([5, 5], 3);"
        " say histogram_counts([1, 2, 3], 1);"
        " say iqr_outliers([1, 2, 3, 4, 5, 100, 0]);"
        " say iqr_outliers([1, 2, 3, 4, 5]);"
        " say iqr_outliers([100, 1, 2, 3, 4, 5, -50]);",
        capsys,
    )

    # 💡 最大値は最後の区間に入り、一定の値だけなら全部が
    # 最初の区間に入る。外れ値は元の順で返る。
    assert out == (
        "AURORA: [2, 2, 2, 2, 3]\n"
        "AURORA: [2, 0, 0]\n"
        "AURORA: [3]\n"
        "AURORA: [100]\n"
        "AURORA: []\n"
        "AURORA: [100, -50]\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say histogram_counts([1, 2], 0);",
        "say histogram_counts([1, 2], 10001);",
        "say histogram_counts([1, 2], 2.5);",
        'say histogram_counts([1, 2], "2");',
        "say histogram_counts([1, 2], true);",
    ],
)
def test_histogram_rejects_bad_bins(source):
    assert "histogram_counts の区間数" in _error(source)


# 📌 形の違う入力と元のリスト
@pytest.mark.parametrize(
    "source",
    [
        "say skewness([]);",
        'say ranks(["a"]);',
        "say z_scores([true]);",
        "say quintiles(5);",
        "say ranks([1, 2], [3]);",
        "say weighted_mean([1, 2]);",
    ],
)
def test_statistics_expansion3_errors(source):
    assert "line 1:" in _error(source)


def test_keeps_original_order_and_try_rescue(capsys):
    out = _run(
        "add scores = [9, 1, 5];"
        " say ranks(scores); say scores;"
        " try { say skewness([5, 5]); }"
        ' rescue problem { say "まだありません"; }',
        capsys,
    )

    assert out == (
        "AURORA: [3, 1, 2]\n"
        "AURORA: [9, 1, 5]\n"
        "AURORA: まだありません\n"
    )


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe ranks(list) { serve 99; }"
        " say ranks([1, 2]);",
        capsys,
    )

    assert out == "AURORA: 99\n"


# 📌 対話モードと CLI
def test_repl_statistics_expansion3_and_help(monkeypatch, capsys):
    lines = iter(["ranks([10, 20, 20])", ":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(lines)
    )

    assert run_repl() == 0
    out = capsys.readouterr().out
    assert "\n[1, 2.5, 2.5]\n" in out
    assert "skewness" in out
    assert "iqr_outliers" in out


def test_cli_run_standings_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/standings.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: [5.5, 2, 7, 2, 4, 8, 2, 5.5]\n" in result.stdout
    assert result.stdout.endswith("AURORA: 歪度は求められません\n")
