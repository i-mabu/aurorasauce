"""Phase 36 リストの拡充 2 のテスト（#36）。

range_list / rotate / insert_at / remove_at / replace_at /
swap_at / remove_value / replace_value / count_value /
last_index_of / slice_list / repeat_value を、字句解析から
評価・CLI・対話モードまで通して確認する。どれも元の
リストは変えない。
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


# 📌 範囲生成（range_list）
def test_range_list_includes_both_ends(capsys):
    out = _run(
        "say range_list(1, 5);"
        " say range_list(5, 1);"
        " say range_list(3, 3);"
        " say range_list(-2, 2);"
        " say range_list(1.0, 3.0);",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 3, 4, 5]\n"
        "AURORA: [5, 4, 3, 2, 1]\n"
        "AURORA: [3]\n"
        "AURORA: [-2, -1, 0, 1, 2]\n"
        "AURORA: [1, 2, 3]\n"
    )


def test_range_list_with_step(capsys):
    out = _run(
        "say range_list(0, 10, 3);"
        " say range_list(10, 0, -3);"
        " say range_list(0, 10, 10);"
        " say range_list(5, 5, -2);"
        " say count(range_list(1, 100));",
        capsys,
    )

    # 💡 終了にちょうど届かない刻みでは、超える手前で止まる。
    assert out == (
        "AURORA: [0, 3, 6, 9]\n"
        "AURORA: [10, 7, 4, 1]\n"
        "AURORA: [0, 10]\n"
        "AURORA: [5]\n"
        "AURORA: 100\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say range_list(1);", "range_list の引数は 2 個か 3 個"),
        ("say range_list(1, 5, 1, 1);", "range_list の引数は"),
        ("say range_list(1.5, 5);", "range_list の開始は整数で"),
        ("say range_list(1, 5.5);", "range_list の終了は整数で"),
        ("say range_list(1, 5, 0.5);", "range_list の刻みは整数で"),
        ('say range_list("1", 5);', "range_list の開始は数値で"),
        ("say range_list(true, 5);", "range_list の開始は数値で"),
        ("say range_list(1, 5, 0);", "range_list の刻みは 0 以外で"),
        ("say range_list(1, 5, -1);", "刻みの向きが"),
        ("say range_list(5, 1, 1);", "刻みの向きが"),
        (
            "say range_list(1, 1000001);",
            "range_list の結果は 1000000 個までです",
        ),
        (
            "say range_list(0, 2000000, 1);",
            "range_list の結果は 1000000 個までです",
        ),
    ],
)
def test_range_list_errors(source, message):
    assert message in _error(source)


# 📌 回転（rotate）
def test_rotate_right_and_left(capsys):
    out = _run(
        'add items = ["卵", "牛乳", "小麦粉"];'
        " say rotate(items, 1);"
        " say rotate(items, -1);"
        " say rotate(items, 0);"
        " say rotate(items, 3);"
        " say rotate(items, 4);"
        " say rotate(items, -4);"
        " say rotate([], 5);"
        " say rotate([1], 100);"
        " say items;",
        capsys,
    )

    assert out == (
        'AURORA: ["小麦粉", "卵", "牛乳"]\n'
        'AURORA: ["牛乳", "小麦粉", "卵"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        'AURORA: ["小麦粉", "卵", "牛乳"]\n'
        'AURORA: ["牛乳", "小麦粉", "卵"]\n'
        "AURORA: []\n"
        "AURORA: [1]\n"
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say rotate("卵", 1);', "rotate に渡せるのはリストだけです"),
        ("say rotate([1], 1.5);", "rotate の個数は整数で"),
        ('say rotate([1], "1");', "rotate の個数は数値で"),
        ("say rotate([1], true);", "rotate の個数は数値で"),
        ("say rotate([1]);", "rotate の引数は 2 個"),
    ],
)
def test_rotate_errors(source, message):
    assert message in _error(source)


# 📌 位置を指定した挿入・削除・置換・交換
def test_insert_remove_replace_swap(capsys):
    out = _run(
        'add items = ["卵", "牛乳", "小麦粉"];'
        ' say insert_at(items, 0, "砂糖");'
        ' say insert_at(items, 1, "砂糖");'
        ' say insert_at(items, 3, "砂糖");'
        ' say insert_at([], 0, "卵");'
        " say remove_at(items, 0);"
        " say remove_at(items, 2);"
        ' say replace_at(items, 1, "豆乳");'
        " say swap_at(items, 0, 2);"
        " say swap_at(items, 1, 1);"
        " say items;",
        capsys,
    )

    assert out == (
        'AURORA: ["砂糖", "卵", "牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "砂糖", "牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉", "砂糖"]\n'
        'AURORA: ["卵"]\n'
        'AURORA: ["牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: ["卵", "豆乳", "小麦粉"]\n'
        'AURORA: ["小麦粉", "牛乳", "卵"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
    )


def test_position_operations_return_new_lists(capsys):
    out = _run(
        'add items = [["卵"], "牛乳"];'
        ' add inserted = insert_at(items, 1, "砂糖");'
        ' push(inserted, "塩"); push(inserted[0], "追加");'
        " say items; say inserted;",
        capsys,
    )

    # 💡 リストそのものは新しいが、中の値は参照で渡す。
    assert out == (
        'AURORA: [["卵", "追加"], "牛乳"]\n'
        'AURORA: [["卵", "追加"], "砂糖", "牛乳", "塩"]\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say insert_at("卵", 0, 1);', "insert_at に渡せるのは"),
        ("say remove_at(1, 0);", "remove_at に渡せるのは"),
        ("say replace_at({}, 0, 1);", "replace_at に渡せるのは"),
        ("say swap_at(true, 0, 0);", "swap_at に渡せるのは"),
        ("say insert_at([1], -1, 2);", "insert_at の位置 -1 は範囲外"),
        ("say insert_at([1], 2, 2);", "insert_at の位置 2 は範囲外"),
        ("say remove_at([1], 1);", "remove_at の位置 1 は範囲外"),
        ("say remove_at([], 0);", "空のリストには remove_at"),
        ("say replace_at([], 0, 1);", "空のリストには replace_at"),
        ("say swap_at([], 0, 0);", "空のリストには swap_at"),
        ("say swap_at([1, 2], 0, 2);", "swap_at の位置 2 は範囲外"),
        ("say insert_at([1], 0.5, 2);", "insert_at の位置は整数で"),
        ('say remove_at([1], "0");', "remove_at の位置は数値で"),
        ("say replace_at([1], true, 2);", "replace_at の位置は数値で"),
        ("say insert_at([1], 0);", "insert_at の引数は 3 個"),
        ("say swap_at([1], 0);", "swap_at の引数は 3 個"),
    ],
)
def test_position_operation_errors(source, message):
    assert message in _error(source)


# 📌 値による削除・置換・数え上げ・最後の位置
def test_remove_and_replace_value(capsys):
    out = _run(
        'add items = ["卵", "牛乳", "卵", 1, true, [2]];'
        ' say remove_value(items, "卵");'
        " say remove_value(items, 1.0);"
        " say remove_value(items, true);"
        " say remove_value(items, [2]);"
        ' say replace_value(items, "卵", "うずらの卵");'
        " say replace_value(items, 1, 10);"
        " say items;",
        capsys,
    )

    # 💡 比べ方は == と同じで、1 と true は別物として扱う。
    assert out == (
        'AURORA: ["牛乳", "卵", 1, true, [2]]\n'
        'AURORA: ["卵", "牛乳", "卵", true, [2]]\n'
        'AURORA: ["卵", "牛乳", "卵", 1, [2]]\n'
        'AURORA: ["卵", "牛乳", "卵", 1, true]\n'
        'AURORA: ["うずらの卵", "牛乳", "うずらの卵", 1, true, [2]]\n'
        'AURORA: ["卵", "牛乳", "卵", 10, true, [2]]\n'
        'AURORA: ["卵", "牛乳", "卵", 1, true, [2]]\n'
    )


def test_count_value_and_last_index_of(capsys):
    out = _run(
        'add items = ["卵", "牛乳", "卵", 1, true];'
        ' say count_value(items, "卵");'
        ' say count_value(items, "砂糖");'
        " say count_value(items, 1);"
        " say count_value([], 1);"
        ' say last_index_of(items, "卵");'
        ' say last_index_of(items, "砂糖");'
        " say last_index_of(items, true);"
        " say last_index_of([], 1);",
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        "AURORA: -1\n"
        "AURORA: 4\n"
        "AURORA: -1\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say remove_value([1], 2);', "remove_value の値は"),
        ('say replace_value([1], 2, 3);', "replace_value の値は"),
        ('say remove_value([], 1);', "remove_value の値は"),
        ('say remove_value("卵", 1);', "remove_value に渡せるのは"),
        ("say replace_value(1, 1, 2);", "replace_value に渡せるのは"),
        ("say count_value({}, 1);", "count_value に渡せるのは"),
        ("say last_index_of(true, 1);", "last_index_of に渡せるのは"),
        ("say remove_value([1]);", "remove_value の引数は 2 個"),
        ("say replace_value([1], 1);", "replace_value の引数は 3 個"),
    ],
)
def test_value_operation_errors(source, message):
    assert message in _error(source)


# 📌 部分リスト（slice_list）
def test_slice_list(capsys):
    out = _run(
        'add items = ["卵", "牛乳", "小麦粉", "砂糖"];'
        " say slice_list(items, 1, 3);"
        " say slice_list(items, 0, 4);"
        " say slice_list(items, 2, 2);"
        " say slice_list(items, 0, 0);"
        " say slice_list([], 0, 0);"
        " say items;",
        capsys,
    )

    # 💡 終了位置の要素は含めない（文字列の slice と同じ）。
    assert out == (
        'AURORA: ["牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉", "砂糖"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
        "AURORA: []\n"
        'AURORA: ["卵", "牛乳", "小麦粉", "砂糖"]\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say slice_list("卵", 0, 1);', "slice_list に渡せるのは"),
        ("say slice_list([1], -1, 1);", "開始位置は 0 以上で"),
        ("say slice_list([1, 2], 2, 1);", "開始位置は終了位置以下で"),
        ("say slice_list([1], 0, 2);", "終了位置 2 は範囲外です"),
        ("say slice_list([], 0, 1);", "終了位置 1 は範囲外です"),
        ("say slice_list([1], 0.5, 1);", "開始位置は整数で"),
        ('say slice_list([1], 0, "1");', "終了位置は数値で"),
        ("say slice_list([1], 0);", "slice_list の引数は 3 個"),
    ],
)
def test_slice_list_errors(source, message):
    assert message in _error(source)


# 📌 値の繰り返し（repeat_value）
def test_repeat_value(capsys):
    out = _run(
        'say repeat_value("塩", 3);'
        " say repeat_value(0, 2);"
        ' say repeat_value("塩", 0);'
        " say repeat_value(true, 2);"
        " say count(repeat_value(1, 100));",
        capsys,
    )

    assert out == (
        'AURORA: ["塩", "塩", "塩"]\n'
        "AURORA: [0, 0]\n"
        "AURORA: []\n"
        "AURORA: [true, true]\n"
        "AURORA: 100\n"
    )


def test_repeat_value_shares_references(capsys):
    out = _run(
        'add items = repeat_value(["卵"], 2);'
        ' push(items[0], "追加"); say items;',
        capsys,
    )

    # 💡 中のリストは参照で渡すので、両方に同じ追加が見える。
    assert out == 'AURORA: [["卵", "追加"], ["卵", "追加"]]\n'


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say repeat_value("塩", -1);', "repeat_value の個数は 0 以上で"),
        ('say repeat_value("塩", 1.5);', "repeat_value の個数は整数で"),
        ('say repeat_value("塩", "3");', "repeat_value の個数は数値で"),
        (
            'say repeat_value("塩", 1000001);',
            "repeat_value の結果は 1000000 個までです",
        ),
        ('say repeat_value("塩");', "repeat_value の引数は 2 個"),
    ],
)
def test_repeat_value_errors(source, message):
    assert message in _error(source)


# 📌 共通の約束（同名レシピ優先・try / rescue・行番号）
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe rotate(items, count) { serve \"自前\"; }"
        " say rotate([1, 2], 1);"
        " recipe range_list(start, end) { serve [start, end]; }"
        " say range_list(1, 5);",
        capsys,
    )

    assert out == 'AURORA: 自前\nAURORA: [1, 5]\n'


def test_errors_can_be_rescued(capsys):
    out = _run(
        "try { say remove_at([1], 5); }"
        " rescue problem { say problem; }"
        " try { say range_list(1, 5, 0); }"
        " rescue { say \"刻みが違います\"; }",
        capsys,
    )

    assert out == (
        "AURORA: line 1: remove_at の位置 5 は範囲外です"
        "（要素は 1 個です）\n"
        "AURORA: 刻みが違います\n"
    )


def test_error_line_number(capsys):
    message = _error(
        'add items = ["卵"];\n'
        "say items;\n"
        'say remove_value(items, "牛乳");'
    )

    assert message.startswith("line 3: remove_value の値は")


# 📌 CLI と対話モード
def test_cli_runs_lineup_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "lineup.asl"),
        ],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout.startswith("AURORA: [1, 2, 3, 4, 5]\n")
    assert result.stdout.endswith("AURORA: その材料はありません\n")


def test_repl_help_and_evaluation(capsys, monkeypatch):
    inputs = iter([":help", "range_list(1, 3)", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    assert run_repl() == 0
    out = capsys.readouterr().out
    assert "range_list(開始, 終了)" in out
    assert "repeat_value(値, 個数)" in out
    assert "[1, 2, 3]" in out
