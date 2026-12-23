"""Phase 45 乱数の拡充 2 のテスト（#45）。

weighted_choice / random_choices（抽選）、random_chance
（確率判定）、random_normal / random_triangular /
random_exponential / random_poisson / random_binomial /
random_geometric（分布）、roll_dice / random_lottery /
random_walk を、種を固定して確認する。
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


# 📌 重み付き抽選（weighted_choice）
def test_weighted_choice_with_seed(capsys):
    out = _run(
        'seed(42); say weighted_choice(["a", "b", "c"], [1, 2, 1]);',
        capsys,
    )

    assert out == "AURORA: b\n"


def test_weighted_choice_zero_weight_never_wins(capsys):
    out = _run(
        'seed(1); add picked = ""; repeat 200 {'
        ' picked = weighted_choice(["a", "b"], [1, 0]);'
        ' if picked != "a" { say picked; } } say "done";',
        capsys,
    )

    assert out == "AURORA: done\n"


def test_weighted_choice_returns_the_element_itself(capsys):
    out = _run(
        "seed(42); add boxes = [[1]];"
        " add picked = weighted_choice(boxes, [1]);"
        " push(picked, 2); say boxes;",
        capsys,
    )

    assert out == "AURORA: [[1, 2]]\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say weighted_choice([], []);",
            "空のリストからは選べません",
        ),
        (
            'say weighted_choice(["a"], [1, 2]);',
            "重みは候補と同じ個数で",
        ),
        (
            'say weighted_choice(["a"], [-1]);',
            "重みは0 以上で",
        ),
        (
            'say weighted_choice(["a", "b"], [0, 0]);',
            "重みの合計は正の有限の数値で",
        ),
        (
            'say weighted_choice(["a"], ["1"]);',
            "重みは数値で",
        ),
        (
            'say weighted_choice("a", [1]);',
            "weighted_choice に渡せるのはリストだけです",
        ),
        (
            'say weighted_choice(["a"], 1);',
            "weighted_choice に渡せるのはリストだけです",
        ),
    ],
)
def test_weighted_choice_errors(source, message):
    assert message in _error(source)


# 📌 復元抽出（random_choices）
def test_random_choices_with_seed(capsys):
    out = _run(
        'seed(42); say random_choices(["a", "b"], 5);',
        capsys,
    )

    assert out == 'AURORA: ["b", "b", "a", "a", "a"]\n'


def test_random_choices_zero(capsys):
    out = _run("seed(42); say random_choices([], 0);", capsys)

    assert out == "AURORA: []\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say random_choices([], 1);", "空のリストからは選べません"),
        (
            'say random_choices(["a"], -1);',
            "個数は 0 から 1000000 までで",
        ),
        (
            'say random_choices(["a"], 1000001);',
            "個数は 0 から 1000000 までで",
        ),
        (
            'say random_choices(["a"], 1.5);',
            "個数は整数で",
        ),
    ],
)
def test_random_choices_errors(source, message):
    assert message in _error(source)


# 📌 確率判定（random_chance）
def test_random_chance_with_seed(capsys):
    out = _run(
        "seed(42); say random_chance(0.5); say random_chance(0);"
        " say random_chance(1);",
        capsys,
    )

    assert out == "AURORA: false\nAURORA: false\nAURORA: true\n"


@pytest.mark.parametrize(
    "source",
    [
        "say random_chance(-0.1);",
        "say random_chance(1.1);",
        'say random_chance("0.5");',
        "say random_chance(true);",
    ],
)
def test_random_chance_errors(source):
    assert "random_chance" in _error(source)


# 📌 分布（random_normal ほか）
def test_distributions_with_seed(capsys):
    out = _run(
        "seed(42);"
        " say random_normal(10, 2);"
        " say random_triangular(0, 10);"
        " say random_triangular(0, 10, 2);"
        " say random_exponential(3);"
        " say random_poisson(4);"
        " say random_binomial(10, 0.5);"
        " say random_geometric(0.5);",
        capsys,
    )

    assert out == (
        "AURORA: 11.764497812444537\n"
        "AURORA: 3.732299092082109\n"
        "AURORA: 2.756745021876629\n"
        "AURORA: 0.11631656711135696\n"
        "AURORA: 5\n"
        "AURORA: 5\n"
        "AURORA: 1\n"
    )


def test_distribution_ranges(capsys):
    out = _run(
        "seed(7); add inside = true; add value = 0;"
        " repeat 500 {"
        "   value = random_triangular(2, 5, 3);"
        "   if value < 2 { inside = false; }"
        "   if value > 5 { inside = false; }"
        "   if random_exponential(1) < 0 { inside = false; }"
        "   if random_poisson(3) < 0 { inside = false; }"
        "   value = random_binomial(10, 0.3);"
        "   if value < 0 { inside = false; }"
        "   if value > 10 { inside = false; }"
        "   if random_geometric(0.3) < 1 { inside = false; }"
        " }"
        " say inside;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_distribution_degenerate_cases(capsys):
    out = _run(
        "seed(42);"
        " say random_normal(5, 0);"
        " say random_triangular(3, 3);"
        " say random_poisson(0);"
        " say random_binomial(0, 0.5);"
        " say random_geometric(1);",
        capsys,
    )

    assert out == (
        "AURORA: 5.0\n"
        "AURORA: 3.0\n"
        "AURORA: 0\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say random_normal(0, -1);",
            "標準偏差は0 以上で",
        ),
        (
            'say random_normal("0", 1);',
            "平均は数値で",
        ),
        (
            "say random_triangular(5, 2);",
            "下限 <= 最頻値 <= 上限で",
        ),
        (
            "say random_triangular(0, 10, 11);",
            "下限 <= 最頻値 <= 上限で",
        ),
        (
            "say random_exponential(0);",
            "平均は正の数値で",
        ),
        (
            "say random_poisson(-1);",
            "平均は 0 から 100 までで",
        ),
        (
            "say random_poisson(101);",
            "平均は 0 から 100 までで",
        ),
        (
            "say random_binomial(-1, 0.5);",
            "回数は 0 から 1000000 までで",
        ),
        (
            "say random_binomial(10, 2);",
            "確率は 0 から 1 までで",
        ),
        (
            "say random_geometric(0);",
            "確率は0 より大きく",
        ),
        (
            "say random_geometric(2);",
            "確率は 0 から 1 までで",
        ),
    ],
)
def test_distribution_errors(source, message):
    assert message in _error(source)


# 📌 サイコロ・宝くじ・ランダムウォーク
def test_dice_lottery_walk_with_seed(capsys):
    out = _run(
        "seed(42); say roll_dice(3, 6);"
        " say random_lottery(6, 43); say random_walk(8);",
        capsys,
    )

    assert out == (
        "AURORA: [2, 2, 1]\n"
        "AURORA: [4, 9, 11, 15, 36, 43]\n"
        "AURORA: [-1, 0, 1, 0, -1, -2, -1, 0]\n"
    )


def test_lottery_is_sorted_and_unique(capsys):
    out = _run(
        "seed(9); add numbers = random_lottery(10, 20);"
        " say count(numbers); say count(unique(numbers));"
        " say numbers == sort(numbers);",
        capsys,
    )

    assert out == "AURORA: 10\nAURORA: 10\nAURORA: true\n"


def test_walk_steps_are_one(capsys):
    out = _run(
        "seed(9); add walk = random_walk(100);"
        " add previous = 0; add ok = true; add index = 0;"
        " repeat 100 {"
        "   if abs(walk[index] - previous) != 1 { ok = false; }"
        "   previous = walk[index]; index = index + 1;"
        " }"
        " say ok; say random_walk(0); say roll_dice(0, 6);",
        capsys,
    )

    assert out == "AURORA: true\nAURORA: []\nAURORA: []\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say roll_dice(-1, 6);", "個数は 0 から 10000 までで"),
        ("say roll_dice(1, 0);", "面数は 1 以上で"),
        (
            "say random_lottery(7, 6);",
            "個数を 0 から最大値までで",
        ),
        ("say random_lottery(1, 0);", "最大値を 1 以上"),
        (
            "say random_lottery(1, 1000001);",
            "最大値は 1000000 までで",
        ),
        (
            "say random_walk(-1);",
            "歩数は 0 から 1000000 までで",
        ),
    ],
)
def test_dice_lottery_walk_errors(source, message):
    assert message in _error(source)


# 📌 共通の規則
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe random_chance(probability) { serve true; }"
        " say random_chance(0);",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_arity_errors():
    assert "weighted_choice" in _error('say weighted_choice(["a"]);')
    assert "random_triangular" in _error(
        "say random_triangular(0, 1, 0.5, 2);"
    )


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_poisson(101); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "weighted_choice" in out
    assert "random_normal" in out
    assert "random_lottery" in out


def test_cli_runs_raffle_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/raffle.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 参加賞\n" in result.stdout
