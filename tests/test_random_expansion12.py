"""Phase 155 乱数の拡充 12 のテスト（#155）。

random_circular_uniform / random_beta_geometric /
random_exponential_logarithmic / random_galton_watson /
random_compound_poisson / random_rounded_normal /
random_delaporte /
random_zero_inflated_negative_binomial（分布）、
random_shuffle_blocks / random_reverse_blocks /
random_rotate_blocks / random_shuffle_triples /
random_knockout（並び替え）を、種を固定して確認する。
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


# 📌 分布（角度・確率そのものを引く・個数の合計）
def test_circular_and_beta_geometric_with_seed(capsys):
    out = _run(
        "seed(42);"
        "say random_circular_uniform();"
        "say random_beta_geometric(2, 5);",
        capsys,
    )

    assert out == "AURORA: 4.659389550619531\nAURORA: 6\n"


def test_exponential_logarithmic_with_seed(capsys):
    out = _run(
        "seed(42); say random_exponential_logarithmic(0.5, 2);",
        capsys,
    )

    assert out == "AURORA: 0.25040489747695477\n"


def test_galton_watson_and_compound_poisson_with_seed(capsys):
    out = _run(
        "seed(42);"
        "say random_galton_watson(2, 3);"
        "say random_compound_poisson(3, 10);",
        capsys,
    )

    assert out == "AURORA: 0\nAURORA: 23.628143861439735\n"


def test_rounded_normal_and_counts_with_seed(capsys):
    out = _run(
        "seed(42);"
        "say random_rounded_normal(10, 2);"
        "say random_delaporte(2, 3, 0.5);"
        "say random_zero_inflated_negative_binomial(0.3, 3, 0.5);",
        capsys,
    )

    assert out == "AURORA: 12\nAURORA: 3\nAURORA: 1\n"


def test_distributions_stay_in_range(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 {"
        "v = random_circular_uniform();"
        "if v < 0 { ok = false; }"
        "if v >= 6.283185307179586 { ok = false; }"
        "if random_beta_geometric(2, 5) < 0 { ok = false; }"
        "if random_exponential_logarithmic(0.5, 2) < 0 {"
        " ok = false; }"
        "if random_galton_watson(1.2, 5) < 0 { ok = false; }"
        "if random_compound_poisson(3, 10) < 0 { ok = false; }"
        "if random_delaporte(2, 3, 0.5) < 0 { ok = false; }"
        "if random_zero_inflated_negative_binomial"
        "(0.3, 3, 0.5) < 0 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_degenerate_distributions(capsys):
    out = _run(
        "seed(3);"
        "say random_galton_watson(0, 5);"
        "say random_galton_watson(2, 0);"
        "say random_compound_poisson(0, 10);"
        "say random_rounded_normal(10, 0);"
        "say random_delaporte(0, 0, 0.5);"
        "say random_zero_inflated_negative_binomial(1, 3, 0.5);"
        "say random_zero_inflated_negative_binomial(0, 3, 1);",
        capsys,
    )

    assert out == (
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: 0.0\n"
        "AURORA: 10\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
    )


def test_distribution_errors():
    assert "random_beta_geometric" in _error(
        "say random_beta_geometric(0, 5);"
    )
    assert "random_exponential_logarithmic" in _error(
        "say random_exponential_logarithmic(1, 2);"
    )
    assert "random_exponential_logarithmic" in _error(
        "say random_exponential_logarithmic(0.5, 0);"
    )
    assert "random_galton_watson" in _error(
        "say random_galton_watson(-1, 3);"
    )
    assert "random_galton_watson" in _error(
        "say random_galton_watson(2, -1);"
    )
    assert "random_compound_poisson" in _error(
        "say random_compound_poisson(3, 0);"
    )
    assert "random_rounded_normal" in _error(
        "say random_rounded_normal(10, -1);"
    )
    assert "random_delaporte" in _error(
        "say random_delaporte(2, 3, 0);"
    )
    assert "random_zero_inflated_negative_binomial" in _error(
        "say random_zero_inflated_negative_binomial(0.3, 3, 0);"
    )
    assert "random_zero_inflated_negative_binomial" in _error(
        "say random_zero_inflated_negative_binomial(2, 3, 0.5);"
    )


# 📌 並び替え（塊の中だけ・勝ち抜き）
def test_block_transforms_with_seed(capsys):
    out = _run(
        "seed(42); add cards = [1, 2, 3, 4, 5, 6];"
        "say random_shuffle_blocks(cards, 3);"
        "say random_reverse_blocks(cards, 2);"
        "say random_rotate_blocks(cards, 3);"
        "say random_shuffle_triples(cards);"
        "say cards;",
        capsys,
    )

    assert out == (
        "AURORA: [1, 3, 2, 5, 6, 4]\n"
        "AURORA: [2, 1, 3, 4, 6, 5]\n"
        "AURORA: [3, 1, 2, 5, 6, 4]\n"
        "AURORA: [1, 2, 3, 6, 4, 5]\n"
        "AURORA: [1, 2, 3, 4, 5, 6]\n"
    )


def test_knockout_with_seed(capsys):
    out = _run(
        "seed(42);"
        "say random_knockout([1, 2, 3, 4, 5]);"
        'say random_knockout(["x"]);',
        capsys,
    )

    assert out == "AURORA: 4\nAURORA: x\n"


def test_list_transform_errors():
    assert "random_shuffle_blocks" in _error(
        "say random_shuffle_blocks([1], 0);"
    )
    assert "random_reverse_blocks" in _error(
        "say random_reverse_blocks(1, 2);"
    )
    assert "random_rotate_blocks" in _error(
        "say random_rotate_blocks([1], 0);"
    )
    assert "random_shuffle_triples" in _error(
        'say random_shuffle_triples("abc");'
    )
    assert "random_knockout" in _error("say random_knockout([]);")
    assert "random_knockout" in _error("say random_knockout(1);")


# 📌 共通（受け止め・引数の個数・対話モード・サンプル）
def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_knockout([]); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_argument_count_errors():
    assert "random_circular_uniform" in _error(
        "say random_circular_uniform(1);"
    )
    assert "random_beta_geometric" in _error(
        "say random_beta_geometric(2);"
    )
    assert "random_delaporte" in _error(
        "say random_delaporte(2, 3);"
    )
    assert "random_shuffle_blocks" in _error(
        "say random_shuffle_blocks([1]);"
    )
    assert "random_knockout" in _error("say random_knockout();")


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "random_circular_uniform" in out
    assert "random_galton_watson" in out
    assert "random_knockout" in out


def test_cli_runs_bracket_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/bracket.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "空のリストからは選べません" in result.stdout
