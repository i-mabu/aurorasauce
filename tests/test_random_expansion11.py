"""Phase 144 乱数の拡充 11 のテスト（#144）。

random_lindley / random_pert / random_trapezoidal /
random_benford / random_discrete_weibull /
random_discrete_laplace / random_folded_normal /
random_truncated_laplace（分布）、random_shuffle_even /
random_shuffle_odd / random_shuffle_pairs /
random_permute_blocks / random_tournament（並び替え）を、
種を固定して確認する。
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


# 📌 分布（右へ伸びる・範囲の決まった）
def test_random_lindley_with_seed(capsys):
    out = _run("seed(42); say random_lindley(1.5);", capsys)

    assert out == "AURORA: 1.0227486757097464\n"


def test_random_pert_with_seed(capsys):
    out = _run("seed(42); say random_pert(0, 4, 10);", capsys)

    assert out == "AURORA: 4.408516193021447\n"


def test_random_trapezoidal_with_seed(capsys):
    out = _run(
        "seed(42); say random_trapezoidal(0, 2, 8, 10);", capsys
    )

    assert out == "AURORA: 6.9325190301745865\n"


def test_bounded_distributions_stay_in_range(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 {"
        "v = random_pert(0, 4, 10);"
        "if v < 0 { ok = false; }"
        "if v > 10 { ok = false; }"
        "v = random_trapezoidal(0, 2, 8, 10);"
        "if v < 0 { ok = false; }"
        "if v > 10 { ok = false; }"
        "if random_lindley(1.5) < 0 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_degenerate_distributions(capsys):
    out = _run(
        "seed(3);"
        "say random_pert(5, 5, 5);"
        "say random_trapezoidal(5, 5, 5, 5);",
        capsys,
    )

    assert out == "AURORA: 5.0\nAURORA: 5.0\n"


def test_continuous_distribution_errors():
    assert "random_lindley" in _error("say random_lindley(0);")
    assert "random_lindley" in _error('say random_lindley("1");')
    assert "random_pert" in _error("say random_pert(10, 4, 0);")
    assert "random_pert" in _error("say random_pert(0, 11, 10);")
    assert "random_trapezoidal" in _error(
        "say random_trapezoidal(0, 8, 2, 10);"
    )
    assert "random_trapezoidal" in _error(
        "say random_trapezoidal(0, 2, 8, 1);"
    )


# 📌 分布（先頭の数字・整数）
def test_random_benford_with_seed(capsys):
    out = _run("seed(42); say random_benford();", capsys)

    assert out == "AURORA: 5\n"


def test_random_discrete_weibull_with_seed(capsys):
    out = _run(
        "seed(42); say random_discrete_weibull(0.7, 1.5);",
        capsys,
    )

    assert out == "AURORA: 2\n"


def test_random_discrete_laplace_with_seed(capsys):
    out = _run(
        "seed(42); say random_discrete_laplace(0.4);", capsys
    )

    assert out == "AURORA: 2\n"


def test_integer_distributions_stay_in_range(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 {"
        "v = random_benford();"
        "if v < 1 { ok = false; }"
        "if v > 9 { ok = false; }"
        "if random_discrete_weibull(0.7, 1.5) < 0 {"
        " ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_degenerate_integer_distributions(capsys):
    out = _run(
        "seed(3);"
        "say random_discrete_weibull(0, 1);"
        "say random_discrete_laplace(1);",
        capsys,
    )

    assert out == "AURORA: 0\nAURORA: 0\n"


def test_integer_distribution_errors():
    assert "random_discrete_weibull" in _error(
        "say random_discrete_weibull(1, 1.5);"
    )
    assert "random_discrete_weibull" in _error(
        "say random_discrete_weibull(0.7, 0);"
    )
    assert "random_discrete_laplace" in _error(
        "say random_discrete_laplace(0);"
    )
    assert "random_discrete_laplace" in _error(
        "say random_discrete_laplace(1.5);"
    )


# 📌 分布（折り返し・範囲だけ）
def test_random_folded_normal_with_seed(capsys):
    out = _run(
        "seed(42); say random_folded_normal(1, 2);", capsys
    )

    assert out == "AURORA: 2.764497812444538\n"


def test_random_truncated_laplace_with_seed(capsys):
    out = _run(
        "seed(42);"
        "say random_truncated_laplace(0, 1, -2, 3);",
        capsys,
    )

    assert out == "AURORA: 0.6562075412221963\n"


def test_folded_and_truncated_stay_in_range(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 {"
        "if random_folded_normal(1, 2) < 0 { ok = false; }"
        "v = random_truncated_laplace(0, 1, -2, 3);"
        "if v < -2 { ok = false; }"
        "if v > 3 { ok = false; }"
        "v = random_truncated_laplace(0, 1, 100, 101);"
        "if v < 100 { ok = false; }"
        "if v > 101 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_degenerate_folded_and_truncated(capsys):
    out = _run(
        "seed(3);"
        "say random_folded_normal(-3, 0);"
        "say random_truncated_laplace(10, 0, 0, 5);",
        capsys,
    )

    assert out == "AURORA: 3.0\nAURORA: 5.0\n"


def test_folded_and_truncated_errors():
    assert "random_folded_normal" in _error(
        "say random_folded_normal(1, -2);"
    )
    assert "random_truncated_laplace" in _error(
        "say random_truncated_laplace(0, -1, -2, 3);"
    )
    assert "random_truncated_laplace" in _error(
        "say random_truncated_laplace(0, 1, 3, -2);"
    )


# 📌 並び替え（位置・組・塊・勝ち残り）
def test_shuffle_positions_and_pairs_with_seed(capsys):
    out = _run(
        "seed(7);"
        'add members = ["a", "b", "c", "d", "e", "f"];'
        "say random_shuffle_even(members);"
        "say random_shuffle_odd(members);"
        "say random_shuffle_pairs(members);"
        "say members;",
        capsys,
    )

    assert out == (
        'AURORA: ["c", "b", "e", "d", "a", "f"]\n'
        'AURORA: ["a", "f", "c", "d", "e", "b"]\n'
        'AURORA: ["b", "a", "d", "c", "f", "e"]\n'
        'AURORA: ["a", "b", "c", "d", "e", "f"]\n'
    )


def test_permute_blocks_and_tournament_with_seed(capsys):
    out = _run(
        "seed(7);"
        'add members = ["a", "b", "c", "d", "e", "f"];'
        "say random_shuffle_even(members);"
        "say random_shuffle_odd(members);"
        "say random_shuffle_pairs(members);"
        "say random_permute_blocks(members, 2);"
        "say random_tournament(members);"
        "say members;",
        capsys,
    )

    assert out.endswith(
        'AURORA: ["e", "f", "c", "d", "a", "b"]\n'
        'AURORA: ["c", "a", "f"]\n'
        'AURORA: ["a", "b", "c", "d", "e", "f"]\n'
    )


def test_list_transforms_keep_elements(capsys):
    out = _run(
        "seed(2); add items = [1, 2, 3];"
        "say random_shuffle_even(items);"
        "say random_shuffle_odd([]);"
        "say random_shuffle_pairs(items);"
        "say random_permute_blocks([], 3);"
        "say random_tournament([]);"
        'say random_tournament(["x"]);'
        "say items;",
        capsys,
    )

    assert out.count("AURORA: []\n") == 3
    assert 'AURORA: ["x"]\n' in out
    assert out.endswith("AURORA: [1, 2, 3]\n")


def test_list_transform_errors():
    assert "random_shuffle_even" in _error(
        "say random_shuffle_even(1);"
    )
    assert "random_shuffle_odd" in _error(
        'say random_shuffle_odd("abc");'
    )
    assert "random_shuffle_pairs" in _error(
        "say random_shuffle_pairs(1);"
    )
    assert "random_permute_blocks" in _error(
        "say random_permute_blocks([1], 0);"
    )
    assert "random_permute_blocks" in _error(
        "say random_permute_blocks(1, 2);"
    )
    assert "random_tournament" in _error(
        "say random_tournament(1);"
    )


# 📌 共通（受け止め・引数の個数・対話モード・サンプル）
def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_pert(10, 4, 0); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_argument_count_errors():
    assert "random_lindley" in _error("say random_lindley();")
    assert "random_trapezoidal" in _error(
        "say random_trapezoidal(0, 2, 8);"
    )
    assert "random_benford" in _error("say random_benford(1);")
    assert "random_truncated_laplace" in _error(
        "say random_truncated_laplace(0, 1, -2);"
    )
    assert "random_permute_blocks" in _error(
        "say random_permute_blocks([1]);"
    )
    assert "random_tournament" in _error("say random_tournament();")


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "random_lindley" in out
    assert "random_benford" in out
    assert "random_tournament" in out


def test_cli_runs_competing_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/competing.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "範囲が逆です" in result.stdout
