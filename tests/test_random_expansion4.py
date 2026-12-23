"""Phase 67 乱数の拡充 4 のテスト（#67）。

random_student_t / random_chi_squared / random_f_distribution /
random_pareto / random_rayleigh / random_gumbel /
random_logistic（分布）、random_multinomial /
random_dirichlet（抽選）、weighted_order / random_pairs /
random_rotation / random_interleave（並び替え）を、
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


# 📌 分布（t・カイ二乗・F）
def test_random_student_t_with_seed(capsys):
    out = _run("seed(42); say random_student_t(5);", capsys)

    assert out == "AURORA: 0.7294741306011078\n"


def test_random_student_t_errors():
    assert "random_student_t" in _error("say random_student_t(0);")
    assert "random_student_t" in _error("say random_student_t(-1);")
    assert "random_student_t" in _error('say random_student_t("5");')
    assert "random_student_t" in _error("say random_student_t(true);")


def test_random_chi_squared_with_seed(capsys):
    out = _run("seed(42); say random_chi_squared(4);", capsys)

    assert out == "AURORA: 6.169600694657279\n"


def test_random_chi_squared_is_not_negative(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 { v = random_chi_squared(3);"
        "if v < 0 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_random_chi_squared_errors():
    assert "random_chi_squared" in _error(
        "say random_chi_squared(0);"
    )
    assert "random_chi_squared" in _error(
        'say random_chi_squared("4");'
    )


def test_random_f_distribution_with_seed(capsys):
    out = _run(
        "seed(42); say random_f_distribution(3, 10);", capsys
    )

    assert out == "AURORA: 1.1653554725749848\n"


def test_random_f_distribution_errors():
    assert "random_f_distribution" in _error(
        "say random_f_distribution(0, 10);"
    )
    assert "random_f_distribution" in _error(
        "say random_f_distribution(3, -1);"
    )
    assert "random_f_distribution" in _error(
        'say random_f_distribution(3, "10");'
    )


# 📌 分布（パレート・レイリー・ガンベル・ロジスティック）
def test_random_pareto_with_seed(capsys):
    out = _run("seed(42); say random_pareto(2, 1);", capsys)

    assert out == "AURORA: 1.9670900114190053\n"


def test_random_pareto_zero_scale(capsys):
    out = _run("seed(1); say random_pareto(2, 0);", capsys)

    assert out == "AURORA: 0.0\n"


def test_random_pareto_errors():
    assert "random_pareto" in _error("say random_pareto(0, 1);")
    assert "random_pareto" in _error("say random_pareto(2, -1);")
    assert "random_pareto" in _error('say random_pareto("2", 1);')


def test_random_rayleigh_with_seed(capsys):
    out = _run("seed(42); say random_rayleigh(2);", capsys)

    assert out == "AURORA: 3.2901192662200125\n"


def test_random_rayleigh_zero_scale(capsys):
    out = _run("seed(1); say random_rayleigh(0);", capsys)

    assert out == "AURORA: 0.0\n"


def test_random_rayleigh_errors():
    assert "random_rayleigh" in _error("say random_rayleigh(-1);")
    assert "random_rayleigh" in _error('say random_rayleigh("2");')


def test_random_gumbel_with_seed(capsys):
    out = _run("seed(42); say random_gumbel(0, 1);", capsys)

    assert out == "AURORA: 1.2073363728727007\n"


def test_random_gumbel_zero_scale(capsys):
    out = _run("seed(1); say random_gumbel(3, 0);", capsys)

    assert out == "AURORA: 3.0\n"


def test_random_gumbel_errors():
    assert "random_gumbel" in _error("say random_gumbel(0, -1);")
    assert "random_gumbel" in _error('say random_gumbel("0", 1);')


def test_random_logistic_with_seed(capsys):
    out = _run("seed(42); say random_logistic(0, 1);", capsys)

    assert out == "AURORA: 1.0541179736701418\n"


def test_random_logistic_zero_scale(capsys):
    out = _run("seed(1); say random_logistic(3, 0);", capsys)

    assert out == "AURORA: 3.0\n"


def test_random_logistic_errors():
    assert "random_logistic" in _error("say random_logistic(0, -1);")
    assert "random_logistic" in _error(
        'say random_logistic(0, "1");'
    )


# 📌 抽選（多項分布・ディリクレ分布）
def test_random_multinomial_with_seed(capsys):
    # 🎲 確率は合計で割って割合に直すので、合計が 1 でなくてもよい。
    out = _run(
        "seed(42); say random_multinomial(10, [2, 3, 5]);",
        capsys,
    )

    assert out == "AURORA: [2, 4, 4]\n"


def test_random_multinomial_counts_add_up(capsys):
    out = _run(
        "seed(1); say random_multinomial(0, [0.5, 0.5]);"
        "say random_multinomial(5, [0, 1]);",
        capsys,
    )

    assert out == "AURORA: [0, 0]\nAURORA: [0, 5]\n"


def test_random_multinomial_errors():
    assert "random_multinomial" in _error(
        "say random_multinomial(-1, [1]);"
    )
    assert "random_multinomial" in _error(
        "say random_multinomial(1000001, [1]);"
    )
    assert "random_multinomial" in _error(
        "say random_multinomial(1, []);"
    )
    assert "random_multinomial" in _error(
        "say random_multinomial(1, [0, 0]);"
    )
    assert "random_multinomial" in _error(
        "say random_multinomial(1, [1, -1]);"
    )
    assert "random_multinomial" in _error(
        'say random_multinomial(1, "確率");'
    )
    assert "random_multinomial" in _error(
        'say random_multinomial("10", [1]);'
    )


def test_random_dirichlet_with_seed(capsys):
    out = _run(
        "seed(42); say random_dirichlet([1, 2, 3]);", capsys
    )

    assert out == (
        "AURORA: [0.2144223811099297, 0.3968259856078811, "
        "0.38875163328218926]\n"
    )


def test_random_dirichlet_single(capsys):
    out = _run("seed(1); say random_dirichlet([2]);", capsys)

    assert out == "AURORA: [1.0]\n"


def test_random_dirichlet_errors():
    assert "random_dirichlet" in _error("say random_dirichlet([]);")
    assert "random_dirichlet" in _error(
        "say random_dirichlet([1, 0]);"
    )
    assert "random_dirichlet" in _error(
        "say random_dirichlet([-1]);"
    )
    assert "random_dirichlet" in _error(
        'say random_dirichlet("α");'
    )


# 📌 並び替え（重み付き順列・組分け・回転・混ぜ合わせ）
def test_weighted_order_with_seed(capsys):
    out = _run(
        'seed(42); say weighted_order(["金", "銀", "銅"], '
        "[1, 2, 7]);",
        capsys,
    )

    assert out == 'AURORA: ["銅", "銀", "金"]\n'


def test_weighted_order_zero_weight_goes_last(capsys):
    # 🎲 重み 0 の候補は元の順のまま最後に置く。
    out = _run(
        'seed(42); say weighted_order(["金", "銀", "銅"], '
        "[0, 1, 0]);",
        capsys,
    )

    assert out == 'AURORA: ["銀", "金", "銅"]\n'


def test_weighted_order_keeps_original(capsys):
    out = _run(
        "seed(9); add xs = [1, 2, 3];"
        "say weighted_order(xs, [3, 2, 1]); say xs;",
        capsys,
    )

    assert out.splitlines()[1] == "AURORA: [1, 2, 3]"


def test_weighted_order_errors():
    assert "weighted_order" in _error(
        'say weighted_order([], []);'
    )
    assert "weighted_order" in _error(
        'say weighted_order(["金"], [1, 2]);'
    )
    assert "weighted_order" in _error(
        'say weighted_order(["金"], [-1]);'
    )
    assert "weighted_order" in _error(
        'say weighted_order(["金"], [0]);'
    )


def test_random_pairs_with_seed(capsys):
    out = _run(
        "seed(42); say random_pairs([1, 2, 3, 4, 5]);", capsys
    )

    assert out == "AURORA: [[2, 3], [1, 5], [4]]\n"


def test_random_pairs_empty_and_single(capsys):
    out = _run(
        "seed(1); say random_pairs([]); say random_pairs([1]);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [[1]]\n"


def test_random_pairs_errors():
    assert "random_pairs" in _error('say random_pairs("x");')


def test_random_rotation_with_seed(capsys):
    out = _run(
        "seed(42); say random_rotation([1, 2, 3, 4, 5]);", capsys
    )

    assert out == "AURORA: [4, 5, 1, 2, 3]\n"


def test_random_rotation_empty_and_single(capsys):
    out = _run(
        "seed(1); say random_rotation([]);"
        "say random_rotation([1]);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [1]\n"


def test_random_rotation_errors():
    assert "random_rotation" in _error('say random_rotation("x");')


def test_random_interleave_with_seed(capsys):
    out = _run(
        'seed(42); say random_interleave(["A", "B", "C"], '
        '["1", "2"]);',
        capsys,
    )

    assert out == 'AURORA: ["1", "A", "B", "C", "2"]\n'


def test_random_interleave_keeps_each_order(capsys):
    # 🎲 種を変えても、それぞれの並びの順序は保たれる。
    for seed in range(50):
        out = _run(
            f"seed({seed}); "
            "say random_interleave([1, 2, 3], [4, 5, 6]);",
            capsys,
        )
        values = [
            int(value)
            for value in out.removeprefix("AURORA: [")
            .removesuffix("]\n")
            .split(", ")
        ]
        assert [value for value in values if value <= 3] == [1, 2, 3]
        assert [value for value in values if value >= 4] == [4, 5, 6]


def test_random_interleave_with_empty(capsys):
    out = _run(
        "seed(1); say random_interleave([], [1, 2]);"
        "say random_interleave([1], []);",
        capsys,
    )

    assert out == "AURORA: [1, 2]\nAURORA: [1]\n"


def test_random_interleave_errors():
    assert "random_interleave" in _error(
        'say random_interleave([1], "x");'
    )
    assert "random_interleave" in _error(
        'say random_interleave("x", [1]);'
    )


# 📌 共通の決まり
def test_seed_reproduces_sequence(capsys):
    source = (
        "seed(99); say random_dirichlet([1, 1]);"
        "say random_pairs([1, 2, 3, 4]);"
    )

    assert _run(source, capsys) == _run(source, capsys)


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe random_pairs(items) { serve [[9]]; }"
        "say random_pairs([1, 2]);",
        capsys,
    )

    assert out == "AURORA: [[9]]\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_dirichlet([0]); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_argument_count_errors():
    assert "random_student_t" in _error("say random_student_t();")
    assert "weighted_order" in _error(
        'say weighted_order(["金"]);'
    )
    assert "random_interleave" in _error(
        "say random_interleave([1]);"
    )


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "random_student_t" in out
    assert "random_multinomial" in out
    assert "random_interleave" in out


def test_cli_runs_pairing_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/pairing.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert (
        'AURORA: ["ほし", "そら", "うみ", "かぜ", "あお"]\n'
        in result.stdout
    )
