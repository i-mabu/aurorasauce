"""Phase 133 乱数の拡充 10 のテスト（#133）。

random_exponential_power / random_moyal /
random_asymmetric_laplace / random_hermite /
random_polya_aeppli / random_neyman_type_a /
random_discrete_uniform / random_truncated_exponential
（分布・抽選）、random_shuffle_prefix /
random_shuffle_suffix / random_rotate_prefix /
random_rotate_suffix / random_interleave_halves
（並び替え）を、種を固定して確認する。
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


# 📌 分布（指数べき・モヤル・非対称ラプラス）
def test_random_exponential_power_with_seed(capsys):
    out = _run(
        "seed(42); say random_exponential_power(1.5, 2);", capsys
    )

    assert out == "AURORA: -2.5013144785057\n"


def test_random_moyal_with_seed(capsys):
    out = _run("seed(42); say random_moyal(10, 2);", capsys)

    assert out == "AURORA: 11.028378384625512\n"


def test_random_asymmetric_laplace_with_seed(capsys):
    out = _run(
        "seed(42); say random_asymmetric_laplace(0, 1, 2);",
        capsys,
    )

    assert out == "AURORA: 0.32806186374672136\n"


def test_zero_scale_distributions(capsys):
    out = _run(
        "seed(42);"
        "say random_exponential_power(1.5, 0);"
        "say random_asymmetric_laplace(5, 0, 2);",
        capsys,
    )

    assert out == "AURORA: -0.0\nAURORA: 5.0\n"


def test_continuous_distribution_errors():
    assert "random_exponential_power" in _error(
        "say random_exponential_power(0, 2);"
    )
    assert "random_exponential_power" in _error(
        "say random_exponential_power(1.5, -2);"
    )
    assert "random_moyal" in _error("say random_moyal(10, -2);")
    assert "random_moyal" in _error('say random_moyal("10", 2);')
    assert "random_asymmetric_laplace" in _error(
        "say random_asymmetric_laplace(0, 1, 0);"
    )
    assert "random_asymmetric_laplace" in _error(
        "say random_asymmetric_laplace(0, -1, 2);"
    )


# 📌 分布（まとまりで数える）
def test_random_hermite_with_seed(capsys):
    out = _run("seed(42); say random_hermite(2, 1);", capsys)

    assert out == "AURORA: 1\n"


def test_random_polya_aeppli_with_seed(capsys):
    out = _run(
        "seed(42); say random_polya_aeppli(2, 0.5);", capsys
    )

    assert out == "AURORA: 1\n"


def test_random_neyman_type_a_with_seed(capsys):
    out = _run(
        "seed(42); say random_neyman_type_a(2, 1.5);", capsys
    )

    assert out == "AURORA: 1\n"


def test_compound_counts_are_not_negative(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true;"
        "while i < 200 {"
        "if random_hermite(2, 1) < 0 { ok = false; }"
        "if random_polya_aeppli(2, 0.5) < 0 { ok = false; }"
        "if random_neyman_type_a(2, 1.5) < 0 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_compound_distribution_errors():
    assert "random_hermite" in _error(
        "say random_hermite(-1, 1);"
    )
    assert "random_hermite" in _error(
        "say random_hermite(2, 101);"
    )
    assert "random_polya_aeppli" in _error(
        "say random_polya_aeppli(2, 0);"
    )
    assert "random_polya_aeppli" in _error(
        "say random_polya_aeppli(101, 0.5);"
    )
    assert "random_neyman_type_a" in _error(
        "say random_neyman_type_a(2, -1);"
    )
    assert "random_neyman_type_a" in _error(
        "say random_neyman_type_a(101, 1);"
    )


# 📌 抽選（範囲の決まった）
def test_random_discrete_uniform_with_seed(capsys):
    out = _run(
        "seed(42); say random_discrete_uniform(1, 6);", capsys
    )

    assert out == "AURORA: 2\n"


def test_random_discrete_uniform_stays_in_range(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 {"
        "v = random_discrete_uniform(1, 6);"
        "if v < 1 { ok = false; }"
        "if v > 6 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_random_truncated_exponential_with_seed(capsys):
    out = _run(
        "seed(42);"
        "say random_truncated_exponential(0.5, 0, 10);",
        capsys,
    )

    assert out == "AURORA: 2.667921945444678\n"


def test_random_truncated_exponential_stays_in_range(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 {"
        "v = random_truncated_exponential(0.5, 0, 10);"
        "if v < 0 { ok = false; }"
        "if v > 10 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_bounded_distribution_errors():
    assert "random_discrete_uniform" in _error(
        "say random_discrete_uniform(6, 1);"
    )
    assert "random_discrete_uniform" in _error(
        "say random_discrete_uniform(1.5, 6);"
    )
    assert "random_truncated_exponential" in _error(
        "say random_truncated_exponential(-0.5, 0, 10);"
    )
    assert "random_truncated_exponential" in _error(
        "say random_truncated_exponential(0.5, 10, 0);"
    )


# 📌 並び替え（先頭・末尾・前半と後半）
def test_shuffle_and_rotate_with_seed(capsys):
    out = _run(
        "seed(7);"
        'add members = ["a", "b", "c", "d", "e"];'
        "say random_shuffle_prefix(members);"
        "say random_shuffle_suffix(members);"
        "say random_rotate_prefix(members);"
        "say random_rotate_suffix(members);"
        "say members;",
        capsys,
    )

    assert out == (
        'AURORA: ["b", "c", "a", "d", "e"]\n'
        'AURORA: ["a", "b", "c", "e", "d"]\n'
        'AURORA: ["c", "d", "a", "b", "e"]\n'
        'AURORA: ["a", "b", "c", "d", "e"]\n'
        'AURORA: ["a", "b", "c", "d", "e"]\n'
    )


def test_random_interleave_halves_with_seed(capsys):
    out = _run(
        "seed(42);"
        'add members = ["a", "b", "c", "d", "e"];'
        "say random_interleave_halves(members);"
        "say members;",
        capsys,
    )

    assert out == (
        'AURORA: ["d", "a", "e", "b", "c"]\n'
        'AURORA: ["a", "b", "c", "d", "e"]\n'
    )


def test_list_transforms_keep_elements(capsys):
    out = _run(
        "seed(2); add items = [1, 2, 3];"
        "say random_shuffle_prefix(items);"
        "say random_shuffle_suffix([]);"
        "say random_rotate_prefix(items);"
        "say random_rotate_suffix([]);"
        "say random_interleave_halves(items);"
        "say items;",
        capsys,
    )

    assert out.count("AURORA: []\n") == 2
    assert out.endswith("AURORA: [1, 2, 3]\n")


def test_list_transform_errors():
    assert "random_shuffle_prefix" in _error(
        "say random_shuffle_prefix(1);"
    )
    assert "random_shuffle_suffix" in _error(
        'say random_shuffle_suffix("abc");'
    )
    assert "random_rotate_prefix" in _error(
        "say random_rotate_prefix(1);"
    )
    assert "random_rotate_suffix" in _error(
        "say random_rotate_suffix(1);"
    )
    assert "random_interleave_halves" in _error(
        "say random_interleave_halves(1);"
    )


# 📌 共通（受け止め・引数の個数・対話モード・サンプル）
def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_discrete_uniform(6, 1); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_argument_count_errors():
    assert "random_moyal" in _error("say random_moyal(10);")
    assert "random_asymmetric_laplace" in _error(
        "say random_asymmetric_laplace(0, 1);"
    )
    assert "random_truncated_exponential" in _error(
        "say random_truncated_exponential(0.5, 0);"
    )
    assert "random_shuffle_prefix" in _error(
        "say random_shuffle_prefix([1], [2]);"
    )
    assert "random_interleave_halves" in _error(
        "say random_interleave_halves();"
    )


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "random_exponential_power" in out
    assert "random_discrete_uniform" in out
    assert "random_interleave_halves" in out


def test_cli_runs_dealing_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/dealing.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "範囲が逆です" in result.stdout
