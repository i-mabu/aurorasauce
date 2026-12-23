"""Phase 78 乱数の拡充 5 のテスト（#78）。

random_beta_prime / random_burr / random_frechet /
random_gompertz / random_power / random_von_mises /
random_inverse_gaussian / random_bernoulli /
random_rademacher（分布）、random_subset / random_cut /
random_adjacent_swap / random_reverse_segment
（抽選・並び替え）を、種を固定して確認する。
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


# 📌 分布（ベータプライム・バー・フレシェ・ゴンペルツ）
def test_random_beta_prime_with_seed(capsys):
    out = _run("seed(42); say random_beta_prime(2, 3);", capsys)

    assert out == "AURORA: 0.7001857777028463\n"


def test_random_beta_prime_errors():
    assert "random_beta_prime" in _error(
        "say random_beta_prime(0, 3);"
    )
    assert "random_beta_prime" in _error(
        "say random_beta_prime(2, -1);"
    )
    assert "random_beta_prime" in _error(
        'say random_beta_prime("2", 3);'
    )


def test_random_burr_with_seed(capsys):
    out = _run("seed(42); say random_burr(2, 3);", capsys)

    assert out == "AURORA: 0.7549431492046744\n"


def test_random_burr_errors():
    assert "random_burr" in _error("say random_burr(0, 3);")
    assert "random_burr" in _error("say random_burr(2, 0);")
    assert "random_burr" in _error("say random_burr(2, true);")


def test_random_frechet_with_seed(capsys):
    out = _run("seed(42); say random_frechet(2, 1);", capsys)

    assert out == "AURORA: 1.8288149457058498\n"


def test_random_frechet_zero_scale(capsys):
    out = _run("seed(42); say random_frechet(2, 0);", capsys)

    assert out == "AURORA: 0.0\n"


def test_random_frechet_errors():
    assert "random_frechet" in _error("say random_frechet(0, 1);")
    assert "random_frechet" in _error("say random_frechet(2, -1);")


def test_random_gompertz_with_seed(capsys):
    out = _run("seed(42); say random_gompertz(0.5, 1);", capsys)

    assert out == "AURORA: 1.033482542485346\n"


def test_random_gompertz_errors():
    assert "random_gompertz" in _error(
        "say random_gompertz(0, 1);"
    )
    assert "random_gompertz" in _error(
        "say random_gompertz(0.5, 0);"
    )


# 📌 分布（べき・フォン・ミーゼス・逆ガウス）
def test_random_power_with_seed(capsys):
    out = _run("seed(42); say random_power(2);", capsys)

    assert out == "AURORA: 0.861141613657024\n"


def test_random_power_stays_below_one(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 { v = random_power(0.5);"
        "if v < 0 { ok = false; }"
        "if v >= 1 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_random_power_errors():
    assert "random_power" in _error("say random_power(0);")
    assert "random_power" in _error('say random_power("2");')


def test_random_von_mises_with_seed(capsys):
    out = _run("seed(42); say random_von_mises(0, 2);", capsys)

    assert out == "AURORA: -1.3692006337742744\n"


def test_random_von_mises_zero_concentration(capsys):
    out = _run("seed(42); say random_von_mises(0, 0);", capsys)

    assert out == "AURORA: 1.5177968970297382\n"


def test_random_von_mises_stays_in_range(capsys):
    out = _run(
        "seed(3); add i = 0; add ok = true; add v = 0;"
        "while i < 200 { v = random_von_mises(3, 5);"
        "if v <= -3.141592653589793 { ok = false; }"
        "if v > 3.141592653589793 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_random_von_mises_errors():
    assert "random_von_mises" in _error(
        "say random_von_mises(0, -1);"
    )
    assert "random_von_mises" in _error(
        "say random_von_mises(0, 1000001);"
    )
    assert "random_von_mises" in _error(
        'say random_von_mises("0", 2);'
    )


def test_random_inverse_gaussian_with_seed(capsys):
    out = _run(
        "seed(42); say random_inverse_gaussian(2, 3);", capsys
    )

    assert out == "AURORA: 0.9876016936776582\n"


def test_random_inverse_gaussian_is_positive(capsys):
    out = _run(
        "seed(4); add i = 0; add ok = true; add v = 0;"
        "while i < 200 { v = random_inverse_gaussian(2, 3);"
        "if v <= 0 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_random_inverse_gaussian_errors():
    assert "random_inverse_gaussian" in _error(
        "say random_inverse_gaussian(0, 3);"
    )
    assert "random_inverse_gaussian" in _error(
        "say random_inverse_gaussian(2, 0);"
    )


# 📌 分布（ベルヌーイ・ラデマッハー）
def test_random_bernoulli_with_seed(capsys):
    out = _run("seed(42); say random_bernoulli(0.7);", capsys)

    assert out == "AURORA: 0\n"


def test_random_bernoulli_bounds(capsys):
    out = _run(
        "seed(1); say random_bernoulli(0);"
        "say random_bernoulli(1);",
        capsys,
    )

    assert out == "AURORA: 0\nAURORA: 1\n"


def test_random_bernoulli_errors():
    assert "random_bernoulli" in _error(
        "say random_bernoulli(-0.1);"
    )
    assert "random_bernoulli" in _error(
        "say random_bernoulli(1.1);"
    )


def test_random_rademacher_with_seed(capsys):
    out = _run("seed(42); say random_rademacher();", capsys)

    assert out == "AURORA: 1\n"


def test_random_rademacher_values(capsys):
    out = _run(
        "seed(5); add i = 0; add ok = true; add v = 0;"
        "while i < 200 { v = random_rademacher();"
        "if v != -1 { if v != 1 { ok = false; } }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


# 📌 抽選・並び替え（部分集合・切り分け・入れ替え・逆順）
def test_random_subset_with_seed(capsys):
    out = _run(
        "seed(42); say random_subset([1, 2, 3, 4, 5]);", capsys
    )

    assert out == "AURORA: [2, 3, 4, 5]\n"


def test_random_subset_probability_bounds(capsys):
    out = _run(
        "seed(1); say random_subset([1, 2, 3], 0);"
        "say random_subset([1, 2, 3], 1);"
        "say random_subset([], 0.5);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [1, 2, 3]\nAURORA: []\n"


def test_random_subset_errors():
    assert "random_subset" in _error(
        "say random_subset([1], 1.5);"
    )
    assert "random_subset" in _error('say random_subset("x");')


def test_random_cut_with_seed(capsys):
    out = _run("seed(42); say random_cut([1, 2, 3]);", capsys)

    assert out == "AURORA: [[1], [2, 3]]\n"


def test_random_cut_empty(capsys):
    out = _run("seed(1); say random_cut([]);", capsys)

    assert out == "AURORA: [[], []]\n"


def test_random_adjacent_swap_with_seed(capsys):
    out = _run(
        "seed(42); say random_adjacent_swap([1, 2, 3, 4]);",
        capsys,
    )

    assert out == "AURORA: [1, 3, 2, 4]\n"


def test_random_adjacent_swap_short_lists(capsys):
    out = _run(
        "seed(1); say random_adjacent_swap([]);"
        "say random_adjacent_swap([9]);"
        "say random_adjacent_swap([9, 8]);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [9]\nAURORA: [8, 9]\n"


def test_random_reverse_segment_with_seed(capsys):
    out = _run(
        "seed(42); say random_reverse_segment([1, 2, 3, 4, 5]);",
        capsys,
    )

    assert out == "AURORA: [1, 2, 3, 5, 4]\n"


def test_random_reverse_segment_short_lists(capsys):
    out = _run(
        "seed(1); say random_reverse_segment([]);"
        "say random_reverse_segment([9]);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [9]\n"


def test_original_list_is_not_changed(capsys):
    out = _run(
        'seed(42); add members = ["あお", "そら", "うみ"];'
        "say random_subset(members);"
        "say random_cut(members);"
        "say random_adjacent_swap(members);"
        "say random_reverse_segment(members);"
        "say members;",
        capsys,
    )

    assert out.endswith('AURORA: ["あお", "そら", "うみ"]\n')


def test_same_name_recipe_takes_priority(capsys):
    out = _run(
        "recipe random_power(shape) { serve 99; }"
        "say random_power(2);",
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_power(0); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_argument_count_errors():
    assert "random_power" in _error("say random_power();")
    assert "random_rademacher" in _error(
        "say random_rademacher(1);"
    )
    assert "random_subset" in _error("say random_subset();")
    assert "random_cut" in _error("say random_cut([1], [2]);")


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "random_beta_prime" in out
    assert "random_von_mises" in out
    assert "random_reverse_segment" in out


def test_cli_runs_casting_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/casting.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert (
        'AURORA: ["あお", "そら", "うみ", "かぜ", "ほし"]\n'
        in result.stdout
    )
