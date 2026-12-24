"""Phase 111 乱数の拡充 8 のテスト（#111）。

random_erlang / random_inverse_gamma / random_lomax /
random_hypsecant / random_half_logistic /
random_reciprocal / random_skellam / random_sibuya
（分布）、random_prefix / random_suffix /
random_extract / random_remove_many /
random_rotate_segment（抽出・並び替え）を、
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


# 📌 分布（アーラン・逆ガンマ・ロマックス）
def test_random_erlang_with_seed(capsys):
    out = _run("seed(42); say random_erlang(3, 2);", capsys)

    assert out == "AURORA: 8.764804749368428\n"


def test_random_erlang_zero_scale(capsys):
    out = _run("seed(42); say random_erlang(1, 0);", capsys)

    assert out == "AURORA: 0.0\n"


def test_random_inverse_gamma_with_seed(capsys):
    out = _run(
        "seed(42); say random_inverse_gamma(2, 3);", capsys
    )

    assert out == "AURORA: 0.9725102639455825\n"


def test_random_lomax_with_seed(capsys):
    out = _run("seed(42); say random_lomax(2, 3);", capsys)

    assert out == "AURORA: 2.901270034257016\n"


def test_positive_distribution_errors():
    assert "random_erlang" in _error("say random_erlang(0, 2);")
    assert "random_erlang" in _error(
        "say random_erlang(1.5, 2);"
    )
    assert "random_erlang" in _error(
        "say random_erlang(10001, 2);"
    )
    assert "random_erlang" in _error("say random_erlang(3, -1);")
    assert "random_inverse_gamma" in _error(
        "say random_inverse_gamma(0, 3);"
    )
    assert "random_inverse_gamma" in _error(
        "say random_inverse_gamma(2, -3);"
    )
    assert "random_lomax" in _error("say random_lomax(0, 3);")
    assert "random_lomax" in _error('say random_lomax("2", 3);')


# 📌 分布（双曲線正割・半ロジスティック・逆数）
def test_random_hypsecant_with_seed(capsys):
    out = _run("seed(42); say random_hypsecant(0, 1);", capsys)

    assert out == "AURORA: 0.5375496644695015\n"


def test_random_half_logistic_with_seed(capsys):
    out = _run("seed(42); say random_half_logistic(2);", capsys)

    assert out == "AURORA: 3.815789325816991\n"


def test_random_reciprocal_with_seed(capsys):
    out = _run("seed(42); say random_reciprocal(1, 100);", capsys)

    assert out == "AURORA: 30.41793710311464\n"


def test_random_reciprocal_same_bounds(capsys):
    out = _run("seed(42); say random_reciprocal(5, 5);", capsys)

    assert out == "AURORA: 5.0\n"


def test_random_reciprocal_stays_in_range(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 {"
        "v = random_reciprocal(2, 8);"
        "if v < 2 { ok = false; }"
        "if v > 8 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_symmetric_distribution_errors():
    assert "random_hypsecant" in _error(
        "say random_hypsecant(0, -1);"
    )
    assert "random_hypsecant" in _error(
        "say random_hypsecant(true, 1);"
    )
    assert "random_half_logistic" in _error(
        "say random_half_logistic(-1);"
    )
    assert "random_reciprocal" in _error(
        "say random_reciprocal(0, 100);"
    )
    assert "random_reciprocal" in _error(
        "say random_reciprocal(100, 1);"
    )


# 📌 分布（スケラム・シブヤ）
def test_random_skellam_with_seed(capsys):
    out = _run("seed(42); say random_skellam(3, 1);", capsys)

    assert out == "AURORA: 2\n"


def test_random_skellam_zero_means(capsys):
    out = _run("seed(42); say random_skellam(0, 0);", capsys)

    assert out == "AURORA: 0\n"


def test_random_sibuya_with_seed(capsys):
    out = _run("seed(42); say random_sibuya(0.5);", capsys)

    assert out == "AURORA: 5\n"


def test_random_sibuya_theta_one(capsys):
    out = _run("seed(42); say random_sibuya(1);", capsys)

    assert out == "AURORA: 1\n"


def test_count_distribution_errors():
    assert "random_skellam" in _error(
        "say random_skellam(-1, 1);"
    )
    assert "random_skellam" in _error(
        "say random_skellam(3, 101);"
    )
    assert "random_sibuya" in _error("say random_sibuya(0);")
    assert "random_sibuya" in _error("say random_sibuya(1.5);")
    assert "random_sibuya" in _error('say random_sibuya("0.5");')


# 📌 抽出・並び替え
def test_random_prefix_with_seed(capsys):
    out = _run(
        "seed(42); say random_prefix([1, 2, 3, 4, 5]);", capsys
    )

    assert out == "AURORA: [1]\n"


def test_random_suffix_with_seed(capsys):
    out = _run(
        "seed(42); say random_suffix([1, 2, 3, 4, 5]);", capsys
    )

    assert out == "AURORA: [5]\n"


def test_random_prefix_and_suffix_empty(capsys):
    out = _run(
        "seed(42); say random_prefix([]);"
        "say random_suffix([]);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: []\n"


def test_random_extract_with_seed(capsys):
    out = _run(
        "seed(42); say random_extract([1, 2, 3, 4, 5], 2);",
        capsys,
    )

    assert out == "AURORA: [[4, 5], [1, 2, 3]]\n"


def test_random_extract_zero_and_all(capsys):
    out = _run(
        "seed(42); say random_extract([1, 2, 3], 0);"
        "say random_extract([1, 2, 3], 3);",
        capsys,
    )

    assert out == "AURORA: [[], [1, 2, 3]]\nAURORA: [[2, 3, 1], []]\n"


def test_random_remove_many_with_seed(capsys):
    out = _run(
        "seed(42); say random_remove_many([1, 2, 3, 4, 5], 2);",
        capsys,
    )

    assert out == "AURORA: [1, 2, 3]\n"


def test_random_remove_many_all(capsys):
    out = _run(
        "seed(42); say random_remove_many([1, 2, 3], 3);", capsys
    )

    assert out == "AURORA: []\n"


def test_random_rotate_segment_with_seed(capsys):
    out = _run(
        "seed(99);"
        "say random_rotate_segment([1, 2, 3, 4, 5, 6, 7, 8]);",
        capsys,
    )

    assert out == "AURORA: [1, 2, 3, 6, 7, 8, 4, 5]\n"


def test_random_rotate_segment_short_list(capsys):
    out = _run(
        "seed(42); say random_rotate_segment([]);"
        "say random_rotate_segment([1]);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [1]\n"


def test_extraction_errors():
    assert "random_extract" in _error(
        "say random_extract([1, 2], 3);"
    )
    assert "random_extract" in _error(
        "say random_extract([1, 2], -1);"
    )
    assert "random_extract" in _error(
        "say random_extract([1, 2], 1.5);"
    )
    assert "random_remove_many" in _error(
        "say random_remove_many([1, 2], 3);"
    )
    assert "random_prefix" in _error('say random_prefix("あ");')
    assert "random_suffix" in _error("say random_suffix(1);")
    assert "random_extract" in _error("say random_extract(1, 1);")
    assert "random_remove_many" in _error(
        "say random_remove_many(1, 1);"
    )
    assert "random_rotate_segment" in _error(
        "say random_rotate_segment(1);"
    )


def test_original_list_is_not_changed(capsys):
    out = _run(
        'seed(42); add members = ["あお", "そら", "うみ"];'
        "say random_prefix(members);"
        "say random_suffix(members);"
        "say random_extract(members, 1);"
        "say random_remove_many(members, 1);"
        "say random_rotate_segment(members);"
        "say members;",
        capsys,
    )

    assert out.endswith('AURORA: ["あお", "そら", "うみ"]\n')


def test_same_name_recipe_takes_priority(capsys):
    out = _run(
        "recipe random_sibuya(theta) { serve 99; }"
        "say random_sibuya(0.5);",
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_sibuya(0); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_argument_count_errors():
    assert "random_erlang" in _error("say random_erlang(3);")
    assert "random_half_logistic" in _error(
        "say random_half_logistic(1, 2);"
    )
    assert "random_extract" in _error(
        "say random_extract([1]);"
    )
    assert "random_prefix" in _error(
        "say random_prefix([1], [2]);"
    )


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "random_erlang" in out
    assert "random_sibuya" in out
    assert "random_rotate_segment" in out


def test_cli_runs_picking_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/picking.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "取り出せません" in result.stdout
