"""Phase 56 乱数の拡充 3 のテスト（#56）。

weighted_choices / weighted_sample（重み付き抽選）、
random_partition / random_derangement / random_order
（並び替え）、random_lognormal / random_beta / random_gamma /
random_weibull / random_cauchy / random_laplace /
random_negative_binomial / random_hypergeometric（分布）を、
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


# 📌 重み付き複数抽選（weighted_choices / weighted_sample）
def test_weighted_choices_with_seed(capsys):
    out = _run(
        'seed(42); say weighted_choices(["金", "銀", "銅"], '
        "[1, 2, 7], 5);",
        capsys,
    )

    assert out == 'AURORA: ["銅", "銀", "銀", "銅", "金"]\n'


def test_weighted_choices_zero_count_and_zero_weight(capsys):
    out = _run(
        'seed(1); say weighted_choices(["金"], [1], 0);'
        'say weighted_choices(["金", "銀"], [0, 1], 3);',
        capsys,
    )

    assert out == 'AURORA: []\nAURORA: ["銀", "銀", "銀"]\n'


def test_weighted_choices_errors():
    assert "weighted_choices" in _error(
        'say weighted_choices([], [], 1);'
    )
    assert "weighted_choices" in _error(
        'say weighted_choices(["金"], [1, 2], 1);'
    )
    assert "weighted_choices" in _error(
        'say weighted_choices(["金"], [-1], 1);'
    )
    assert "weighted_choices" in _error(
        'say weighted_choices(["金"], [0], 1);'
    )
    assert "weighted_choices" in _error(
        'say weighted_choices(["金"], [1], -1);'
    )
    assert "weighted_choices" in _error(
        'say weighted_choices(["金"], [1], 1000001);'
    )
    assert "weighted_choices" in _error(
        'say weighted_choices("金", [1], 1);'
    )


def test_weighted_sample_with_seed(capsys):
    out = _run(
        'seed(42); say weighted_sample(["金", "銀", "銅"], '
        "[1, 2, 7], 2);",
        capsys,
    )

    assert out == 'AURORA: ["銅", "銀"]\n'


def test_weighted_sample_is_without_replacement(capsys):
    out = _run(
        "seed(3); say weighted_sample([1, 2, 3, 4], "
        "[4, 3, 2, 1], 4);",
        capsys,
    )

    values = out.removeprefix("AURORA: [").removesuffix("]\n")
    assert sorted(int(value) for value in values.split(", ")) == [
        1,
        2,
        3,
        4,
    ]


def test_weighted_sample_zero_weight_never_picked(capsys):
    out = _run(
        'seed(5); say weighted_sample(["金", "銀", "銅"], '
        "[0, 1, 1], 2);",
        capsys,
    )

    assert "金" not in out


def test_weighted_sample_errors():
    # 🎲 個数は重みのある候補の数まで。
    assert "weighted_sample" in _error(
        'say weighted_sample(["金", "銀"], [1, 0], 2);'
    )
    assert "weighted_sample" in _error(
        'say weighted_sample(["金"], [1], -1);'
    )
    assert "weighted_sample" in _error(
        'say weighted_sample(["金"], ["重い"], 1);'
    )


# 📌 グループ分け・完全順列・順列
def test_random_partition_with_seed(capsys):
    out = _run(
        "seed(42); say random_partition([1, 2, 3, 4, 5], 2);",
        capsys,
    )

    assert out == "AURORA: [[2, 1, 4], [3, 5]]\n"


def test_random_partition_balances_and_keeps_original(capsys):
    out = _run(
        "seed(9); add xs = [1, 2, 3, 4, 5, 6, 7];"
        "say random_partition(xs, 3); say xs;",
        capsys,
    )

    lines = out.splitlines()
    assert lines[1] == "AURORA: [1, 2, 3, 4, 5, 6, 7]"
    groups = lines[0].removeprefix("AURORA: ")
    assert groups.count("[") == 4


def test_random_partition_more_groups_than_items(capsys):
    out = _run("seed(1); say random_partition([1], 3);", capsys)

    assert out == "AURORA: [[1], [], []]\n"


def test_random_partition_errors():
    assert "random_partition" in _error(
        "say random_partition([1], 0);"
    )
    assert "random_partition" in _error(
        "say random_partition([1], 10001);"
    )
    assert "random_partition" in _error(
        'say random_partition("x", 2);'
    )


def test_random_derangement_with_seed(capsys):
    out = _run(
        "seed(42); say random_derangement([1, 2, 3, 4]);",
        capsys,
    )

    assert out == "AURORA: [3, 1, 4, 2]\n"


def test_random_derangement_never_keeps_position(capsys):
    # 🎲 種を変えても、どの位置も元の要素にならない。
    for seed in range(50):
        out = _run(
            f"seed({seed}); say random_derangement([1, 2, 3, 4, 5]);",
            capsys,
        )
        values = [
            int(value)
            for value in out.removeprefix("AURORA: [")
            .removesuffix("]\n")
            .split(", ")
        ]
        assert sorted(values) == [1, 2, 3, 4, 5]
        assert all(
            value != index + 1
            for index, value in enumerate(values)
        )


def test_random_derangement_empty_and_pair(capsys):
    out = _run(
        "seed(1); say random_derangement([]);"
        "say random_derangement([1, 2]);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [2, 1]\n"


def test_random_derangement_single_is_error():
    assert "random_derangement" in _error(
        "say random_derangement([1]);"
    )


def test_random_order_with_seed(capsys):
    out = _run("seed(42); say random_order(5);", capsys)

    assert out == "AURORA: [1, 2, 0, 4, 3]\n"


def test_random_order_zero(capsys):
    out = _run("seed(1); say random_order(0);", capsys)

    assert out == "AURORA: []\n"


def test_random_order_errors():
    assert "random_order" in _error("say random_order(-1);")
    assert "random_order" in _error("say random_order(1000001);")
    assert "random_order" in _error('say random_order("5");')


# 📌 分布（対数正規・ベータ・ガンマ・ワイブル）
def test_random_lognormal_with_seed(capsys):
    out = _run("seed(42); say random_lognormal(0, 1);", capsys)

    assert out == "AURORA: 2.416327694999179\n"


def test_random_lognormal_zero_deviation(capsys):
    out = _run("seed(1); say random_lognormal(0, 0);", capsys)

    assert out == "AURORA: 1.0\n"


def test_random_lognormal_errors():
    assert "random_lognormal" in _error(
        "say random_lognormal(0, -1);"
    )
    assert "random_lognormal" in _error(
        'say random_lognormal("0", 1);'
    )


def test_random_beta_with_seed(capsys):
    out = _run("seed(42); say random_beta(2, 5);", capsys)

    assert out == "AURORA: 0.3098087413059885\n"


def test_random_beta_stays_in_range(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 { v = random_beta(0.5, 0.5);"
        "if v < 0 { ok = false; }"
        "if v > 1 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_random_beta_errors():
    assert "random_beta" in _error("say random_beta(0, 1);")
    assert "random_beta" in _error("say random_beta(1, -1);")


def test_random_gamma_with_seed(capsys):
    out = _run("seed(42); say random_gamma(2, 3);", capsys)

    assert out == "AURORA: 9.254401041985918\n"


def test_random_gamma_zero_scale(capsys):
    out = _run("seed(1); say random_gamma(2, 0);", capsys)

    assert out == "AURORA: 0.0\n"


def test_random_gamma_errors():
    assert "random_gamma" in _error("say random_gamma(0, 1);")
    assert "random_gamma" in _error("say random_gamma(1, -1);")


def test_random_weibull_with_seed(capsys):
    out = _run("seed(42); say random_weibull(1.5, 2);", capsys)

    assert out == "AURORA: 2.4467270653760638\n"


def test_random_weibull_errors():
    assert "random_weibull" in _error("say random_weibull(0, 1);")
    assert "random_weibull" in _error("say random_weibull(1, -1);")


# 📌 分布（コーシー・ラプラス・負の二項・超幾何）
def test_random_cauchy_with_seed(capsys):
    out = _run("seed(42); say random_cauchy(0, 1);", capsys)

    assert out == "AURORA: 0.9483570057870966\n"


def test_random_cauchy_zero_scale(capsys):
    out = _run("seed(1); say random_cauchy(3, 0);", capsys)

    assert out == "AURORA: 3.0\n"


def test_random_cauchy_errors():
    assert "random_cauchy" in _error("say random_cauchy(0, -1);")


def test_random_laplace_with_seed(capsys):
    out = _run("seed(42); say random_laplace(0, 1);", capsys)

    assert out == "AURORA: 0.6599634176840691\n"


def test_random_laplace_errors():
    assert "random_laplace" in _error("say random_laplace(0, -1);")


def test_random_negative_binomial_with_seed(capsys):
    out = _run(
        "seed(42); say random_negative_binomial(3, 0.5);",
        capsys,
    )

    assert out == "AURORA: 1\n"


def test_random_negative_binomial_degenerate(capsys):
    out = _run(
        "seed(1); say random_negative_binomial(0, 0.5);"
        "say random_negative_binomial(3, 1);",
        capsys,
    )

    assert out == "AURORA: 0\nAURORA: 0\n"


def test_random_negative_binomial_errors():
    assert "random_negative_binomial" in _error(
        "say random_negative_binomial(3, 0);"
    )
    assert "random_negative_binomial" in _error(
        "say random_negative_binomial(-1, 0.5);"
    )
    assert "random_negative_binomial" in _error(
        "say random_negative_binomial(1000001, 0.5);"
    )
    assert "random_negative_binomial" in _error(
        "say random_negative_binomial(3, 1.5);"
    )


def test_random_hypergeometric_with_seed(capsys):
    out = _run(
        "seed(42); say random_hypergeometric(20, 5, 4);",
        capsys,
    )

    assert out == "AURORA: 1\n"


def test_random_hypergeometric_all_drawn(capsys):
    out = _run(
        "seed(1); say random_hypergeometric(10, 3, 10);"
        "say random_hypergeometric(10, 3, 0);",
        capsys,
    )

    assert out == "AURORA: 3\nAURORA: 0\n"


def test_random_hypergeometric_errors():
    assert "random_hypergeometric" in _error(
        "say random_hypergeometric(10, 11, 1);"
    )
    assert "random_hypergeometric" in _error(
        "say random_hypergeometric(10, 3, 11);"
    )
    assert "random_hypergeometric" in _error(
        "say random_hypergeometric(-1, 0, 0);"
    )
    assert "random_hypergeometric" in _error(
        "say random_hypergeometric(2000000, 1, 1000001);"
    )


# 📌 共通の決まり
def test_seed_reproduces_sequence(capsys):
    source = (
        "seed(99); say random_beta(2, 2);"
        "say random_order(4);"
    )

    assert _run(source, capsys) == _run(source, capsys)


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe random_order(count) { serve [9]; }"
        "say random_order(3);",
        capsys,
    )

    assert out == "AURORA: [9]\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_beta(0, 1); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_argument_count_errors():
    assert "random_order" in _error("say random_order();")
    assert "weighted_choices" in _error(
        'say weighted_choices(["金"], [1]);'
    )
    assert "random_hypergeometric" in _error(
        "say random_hypergeometric(10, 3);"
    )


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "weighted_choices" in out
    assert "random_derangement" in out
    assert "random_hypergeometric" in out


def test_cli_runs_teams_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/teams.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert 'AURORA: ["かぜ", "そら", "そら", "うみ"]\n' in result.stdout
