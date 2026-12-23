"""Phase 29 乱数と種の拡充のテスト（#29）。

random_decimal / random_decimal_between（小数の乱数）、
random_choice / random_sample / random_shuffle（リストからの
選択・抽出・並び替え）と、文字列の種 seed("言葉") を、字句解析
から評価・CLI・対話モードまで通して確認する。種を固定して
並びを固定する。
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


# 📌 小数の乱数（random_decimal / random_decimal_between）
def test_random_decimal_with_seed_is_reproducible(capsys):
    out = _run(
        "seed(42); say random_decimal(); say random_decimal();",
        capsys,
    )

    assert out == (
        "AURORA: 0.7415648787718233\n"
        "AURORA: 0.1599103928769201\n"
    )


def test_random_decimal_stays_below_one(capsys):
    out = _run(
        "seed(1); add smallest = 1; add largest = 0; add value = 0;"
        " repeat 1000 {"
        "   value = random_decimal();"
        "   smallest = min(smallest, value);"
        "   largest = max(largest, value);"
        " }"
        " say smallest >= 0; say largest < 1;",
        capsys,
    )

    assert out == "AURORA: true\nAURORA: true\n"


def test_random_decimal_between_with_seed(capsys):
    out = _run(
        "seed(42);"
        " say random_decimal_between(2, 3);"
        " say random_decimal_between(-1.5, 1.5);",
        capsys,
    )

    assert out == (
        "AURORA: 2.741564878771823\n"
        "AURORA: -1.0202688213692397\n"
    )


def test_random_decimal_between_stays_in_range(capsys):
    out = _run(
        "seed(3); add inside = true; add value = 0;"
        " repeat 1000 {"
        "   value = random_decimal_between(-2.5, 0.5);"
        "   if value < -2.5 { inside = false; }"
        "   if value >= 0.5 { inside = false; }"
        " }"
        " say inside;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_random_decimal_between_equal_bounds_consumes_a_draw(capsys):
    # 💡 候補が 1 つでも生成器は 1 手進む（random(5, 5) と同じ）。
    out = _run(
        "seed(42); say random_decimal_between(2, 2);"
        " say random_decimal();",
        capsys,
    )

    assert out == "AURORA: 2.0\nAURORA: 0.1599103928769201\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say random_decimal_between(3, 2);",
            "random_decimal_between の下限は上限以下で",
        ),
        (
            'say random_decimal_between("0", 1);',
            "random_decimal_between の下限は数値で",
        ),
        (
            "say random_decimal_between(0, true);",
            "random_decimal_between の上限は数値で",
        ),
        (
            "say random_decimal_between(0, power(10, 400));",
            "random_decimal_between の上限が大きすぎます",
        ),
        (
            "say random_decimal_between("
            "-power(10, 308), power(10, 308));",
            "random_decimal_between の範囲が大きすぎます",
        ),
    ],
)
def test_random_decimal_between_errors(source, message):
    assert message in _error(source)


# 📌 リストからの選択（random_choice）
def test_random_choice_with_seed(capsys):
    out = _run(
        'seed(42); say random_choice(["卵", "牛乳", "小麦粉"]);',
        capsys,
    )

    assert out == "AURORA: 牛乳\n"


def test_random_choice_single_candidate_consumes_a_draw(capsys):
    out = _run(
        'seed(42); say random_choice(["卵"]); say random_decimal();',
        capsys,
    )

    assert out == "AURORA: 卵\nAURORA: 0.1599103928769201\n"


def test_random_choice_returns_the_element_itself(capsys):
    # 💡 要素は写しではなく参照で渡す（添字で取り出すのと同じ）。
    out = _run(
        "seed(42); add boxes = [[1]];"
        " add picked = random_choice(boxes);"
        " push(picked, 2); say boxes;",
        capsys,
    )

    assert out == "AURORA: [[1, 2]]\n"


def test_random_choice_from_empty_list_is_error():
    message = _error("say random_choice([]);")

    assert "空のリストからは選べません" in message


@pytest.mark.parametrize(
    "source",
    [
        'say random_choice("卵");',
        'say random_choice({"卵": 2});',
        "say random_choice(3);",
    ],
)
def test_random_choice_needs_a_list(source):
    assert "random_choice に渡せるのはリストだけです" in _error(source)


# 📌 重複なしの抽出（random_sample）
def test_random_sample_with_seed(capsys):
    out = _run(
        "seed(42); add xs = [1, 2, 3, 4, 5, 6];"
        " say random_sample(xs, 3); say xs;",
        capsys,
    )

    assert out == "AURORA: [2, 3, 5]\nAURORA: [1, 2, 3, 4, 5, 6]\n"


def test_random_sample_zero_and_all(capsys):
    out = _run(
        "seed(42); say random_sample([1, 2, 3], 0);"
        " say random_decimal();"
        " seed(7); say sort(random_sample([1, 2, 3], 3));",
        capsys,
    )

    # 💡 0 個の抽出は生成器を進めない。
    assert out == (
        "AURORA: []\n"
        "AURORA: 0.7415648787718233\n"
        "AURORA: [1, 2, 3]\n"
    )


def test_random_sample_has_no_duplicates(capsys):
    out = _run(
        "seed(5); add xs = [1, 2, 3, 4, 5, 6, 7, 8];"
        " add ok = true; repeat 100 {"
        "   if count(unique(random_sample(xs, 5))) != 5 {"
        "     ok = false;"
        "   }"
        " }"
        " say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say random_sample([1, 2], -1);",
            "random_sample の個数は 0 から 2 までで",
        ),
        (
            "say random_sample([1, 2], 3);",
            "random_sample の個数は 0 から 2 までで",
        ),
        (
            "say random_sample([], 1);",
            "random_sample の個数は 0 から 0 までで",
        ),
        (
            "say random_sample([1, 2], 1.5);",
            "random_sample の個数は整数で",
        ),
        (
            'say random_sample([1, 2], "1");',
            "random_sample の個数は数値で",
        ),
        (
            "say random_sample([1, 2], true);",
            "random_sample の個数は数値で",
        ),
        (
            'say random_sample("卵", 1);',
            "random_sample に渡せるのはリストだけです",
        ),
    ],
)
def test_random_sample_errors(source, message):
    assert message in _error(source)


def test_random_sample_accepts_integer_valued_decimal(capsys):
    out = _run("seed(42); say count(random_sample([1, 2, 3], 2.0));", capsys)

    assert out == "AURORA: 2\n"


# 📌 並び替え（random_shuffle）
def test_random_shuffle_with_seed(capsys):
    out = _run(
        "seed(42); add xs = [1, 2, 3, 4, 5, 6];"
        " say random_shuffle(xs); say xs;",
        capsys,
    )

    assert out == "AURORA: [5, 4, 1, 3, 6, 2]\nAURORA: [1, 2, 3, 4, 5, 6]\n"


def test_random_shuffle_is_a_permutation(capsys):
    out = _run(
        "seed(9); add xs = [1, 2, 3, 4, 5];"
        " say sort(random_shuffle(xs)); say xs;",
        capsys,
    )

    assert out == "AURORA: [1, 2, 3, 4, 5]\nAURORA: [1, 2, 3, 4, 5]\n"


def test_random_shuffle_empty_and_single_do_not_draw(capsys):
    out = _run(
        "seed(42); say random_shuffle([]); say random_shuffle([9]);"
        " say random_decimal();",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [9]\nAURORA: 0.7415648787718233\n"


def test_random_shuffle_returns_a_new_list(capsys):
    out = _run(
        "seed(42); add xs = [1, 2, 3];"
        " add shuffled = random_shuffle(xs);"
        " push(shuffled, 4); say xs; say count(shuffled);",
        capsys,
    )

    assert out == "AURORA: [1, 2, 3]\nAURORA: 4\n"


@pytest.mark.parametrize(
    "source",
    [
        'say random_shuffle("卵");',
        "say random_shuffle(3);",
        "say random_shuffle(true);",
    ],
)
def test_random_shuffle_needs_a_list(source):
    assert "random_shuffle に渡せるのはリストだけです" in _error(source)


# 📌 文字列の種（seed）
def test_string_seed_is_reproducible(capsys):
    out = _run(
        'seed("オーロラ"); say random(1, 6); say random(1, 6);'
        ' seed("オーロラ"); say random(1, 6);',
        capsys,
    )

    assert out == "AURORA: 1\nAURORA: 2\nAURORA: 1\n"


def test_string_seed_returns_the_seed(capsys):
    out = _run('say seed("卵"); say seed(""); say random(1, 100);', capsys)

    assert out == "AURORA: 卵\nAURORA: \nAURORA: 68\n"


def test_different_string_seeds_give_different_sequences(capsys):
    out = _run(
        'seed("オーロラ"); say random(1, 6);'
        ' seed("牛乳"); say random(1, 6);',
        capsys,
    )

    assert out == "AURORA: 1\nAURORA: 4\n"


def test_integer_seed_sequence_is_unchanged(capsys):
    # 💡 既存の整数の種の並びは Phase 9 のまま変えない。
    out = _run(
        "seed(42); say random(1, 6); say random(1, 6);"
        " say random(1, 6); say random(0, 100);",
        capsys,
    )

    assert out == "AURORA: 2\nAURORA: 2\nAURORA: 1\nAURORA: 5\n"


def test_all_random_builtins_share_one_sequence(capsys):
    out = _run(
        "seed(42); say random(1, 6); say random_decimal();"
        " say random_choice([10, 20, 30]); say random(1, 6);",
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 0.1599103928769201\n"
        "AURORA: 10\n"
        "AURORA: 1\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("seed(1.5);", "seed の種は整数で書いてください"),
        ("seed(true);", "seed の種は整数か文字列で書いてください"),
        ("seed([42]);", "seed の種は整数か文字列で書いてください"),
        ('seed({"種": 42});', "seed の種は整数か文字列で書いてください"),
    ],
)
def test_seed_errors(source, message):
    assert message in _error(source)


# 📌 引数の個数と try / rescue
@pytest.mark.parametrize(
    "source",
    [
        "say random_decimal(1);",
        "say random_decimal_between(1);",
        "say random_decimal_between(1, 2, 3);",
        "say random_choice();",
        "say random_choice([1], [2]);",
        "say random_sample([1]);",
        "say random_sample([1], 1, 2);",
        "say random_shuffle();",
        "say random_shuffle([1], [2]);",
        "seed();",
        "seed(1, 2);",
    ],
)
def test_arity_errors(source):
    assert _error(source).startswith("line 1: ")


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try { say random_choice([]); }"
        ' rescue problem { say problem; }',
        capsys,
    )

    assert out == (
        "AURORA: line 1: random_choice の空のリストからは"
        "選べません\n"
    )


def test_error_line_number():
    message = _error("seed(42);\nsay random_sample([1], 2);")

    assert message.startswith("line 2: ")


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe random_decimal() { serve "自前"; }'
        ' recipe random_choice(xs) { serve "自前"; }'
        ' recipe random_shuffle(xs) { serve "自前"; }'
        ' recipe seed(value) { serve "自前"; }'
        " say random_decimal(); say random_choice([1]);"
        " say random_shuffle([1]); say seed(42);",
        capsys,
    )

    assert out == (
        "AURORA: 自前\nAURORA: 自前\n"
        "AURORA: 自前\nAURORA: 自前\n"
    )


# 📌 CLI と対話モード
def test_cli_runs_drawing_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "drawing.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 選べるものがありません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_random_expansion(capsys):
    lines = iter(
        [
            ":help",
            'seed("オーロラ")',
            'random_choice(["卵", "牛乳", "小麦粉"])',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "random_shuffle" in out
    assert out.endswith("オーロラ\n卵\n")
