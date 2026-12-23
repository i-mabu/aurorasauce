"""Phase 30 辞書とリストの拡充のテスト（#30）。

merge_dicts / get_or / pick / omit / entries / from_entries
（辞書）と first / last / take / drop / flatten / chunk /
zip_lists / pluck（リスト）を、字句解析から評価・CLI・
対話モードまで通して確認する。どれも元の値を変えない。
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


# 📌 辞書の結合（merge_dicts）
def test_merge_dicts_right_wins_and_keeps_originals(capsys):
    out = _run(
        'add a = {"卵": 2, "牛乳": 1};'
        ' add b = {"牛乳": 3, "砂糖": 1};'
        " add merged = merge_dicts(a, b);"
        " say merged; say a; say b;"
        " say merged == a + b;",
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 2, "牛乳": 3, "砂糖": 1}\n'
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        'AURORA: {"牛乳": 3, "砂糖": 1}\n'
        "AURORA: true\n"
    )


def test_merge_dicts_returns_a_new_dict(capsys):
    out = _run(
        'add a = {"卵": [2]}; add merged = merge_dicts(a, {});'
        ' merged["牛乳"] = 1; push(merged["卵"], 3);'
        " say a; say merged;",
        capsys,
    )

    # 💡 辞書そのものは新しいが、中の値は参照で渡す。
    assert out == (
        'AURORA: {"卵": [2, 3]}\n'
        'AURORA: {"卵": [2, 3], "牛乳": 1}\n'
    )


@pytest.mark.parametrize(
    "source",
    [
        "say merge_dicts([1], {});",
        "say merge_dicts({}, [1]);",
        'say merge_dicts("卵", {});',
    ],
)
def test_merge_dicts_needs_dicts(source):
    assert "merge_dicts に渡せるのは辞書だけです" in _error(source)


# 📌 既定値付きの取り出し（get_or）
def test_get_or_returns_value_or_default(capsys):
    out = _run(
        'add pantry = {"卵": 2, "牛乳": false};'
        ' say get_or(pantry, "卵", 0);'
        ' say get_or(pantry, "牛乳", true);'
        ' say get_or(pantry, "砂糖", 0);'
        ' say get_or({}, "卵", ["なし"]);',
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        "AURORA: false\n"
        "AURORA: 0\n"
        'AURORA: ["なし"]\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say get_or([1], \"卵\", 0);", "get_or に渡せるのは辞書だけです"),
        ("say get_or({}, 1, 0);", "get_or のキーは文字列で"),
        ("say get_or({}, true, 0);", "get_or のキーは文字列で"),
    ],
)
def test_get_or_errors(source, message):
    assert message in _error(source)


# 📌 キーの絞り込み（pick / omit）
def test_pick_keeps_requested_order(capsys):
    out = _run(
        'add pantry = {"卵": 2, "牛乳": 1, "小麦粉": 3};'
        ' say pick(pantry, ["小麦粉", "卵"]);'
        ' say pick(pantry, []);'
        ' say pick(pantry, ["卵", "卵", "牛乳"]);'
        " say pantry;",
        capsys,
    )

    assert out == (
        'AURORA: {"小麦粉": 3, "卵": 2}\n'
        "AURORA: {}\n"
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        'AURORA: {"卵": 2, "牛乳": 1, "小麦粉": 3}\n'
    )


def test_omit_keeps_original_order(capsys):
    out = _run(
        'add pantry = {"卵": 2, "牛乳": 1, "小麦粉": 3};'
        ' say omit(pantry, ["牛乳"]);'
        ' say omit(pantry, []);'
        ' say omit(pantry, ["卵", "卵", "小麦粉"]);'
        " say pantry;",
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 2, "小麦粉": 3}\n'
        'AURORA: {"卵": 2, "牛乳": 1, "小麦粉": 3}\n'
        'AURORA: {"牛乳": 1}\n'
        'AURORA: {"卵": 2, "牛乳": 1, "小麦粉": 3}\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say pick([1], ["卵"]);', "pick に渡せるのは辞書だけです"),
        ('say omit([1], ["卵"]);', "omit に渡せるのは辞書だけです"),
        (
            'say pick({"卵": 2}, "卵");',
            "pick のキーは文字列のリストで",
        ),
        (
            'say omit({"卵": 2}, "卵");',
            "omit のキーは文字列のリストで",
        ),
        (
            'say pick({"卵": 2}, ["卵", 1]);',
            "pick のキーの 2 番目は文字列で",
        ),
        (
            'say omit({"卵": 2}, [true]);',
            "omit のキーの 1 番目は文字列で",
        ),
        (
            'say pick({"卵": 2}, ["砂糖"]);',
            "キー '砂糖' は辞書にありません",
        ),
        (
            'say omit({"卵": 2}, ["砂糖"]);',
            "キー '砂糖' は辞書にありません",
        ),
    ],
)
def test_pick_and_omit_errors(source, message):
    assert message in _error(source)


# 📌 組のリストとの相互変換（entries / from_entries）
def test_entries_and_from_entries_round_trip(capsys):
    out = _run(
        'add pantry = {"卵": 2, "牛乳": [1]};'
        " say entries(pantry);"
        " say entries({});"
        " say from_entries(entries(pantry)) == pantry;"
        " say from_entries([]);"
        ' say from_entries([{"key": "卵", "value": 2}]);',
        capsys,
    )

    assert out == (
        'AURORA: [{"key": "卵", "value": 2}, '
        '{"key": "牛乳", "value": [1]}]\n'
        "AURORA: []\n"
        "AURORA: true\n"
        "AURORA: {}\n"
        'AURORA: {"卵": 2}\n'
    )


def test_entries_values_are_references(capsys):
    out = _run(
        'add pantry = {"卵": [2]};'
        " add pairs = entries(pantry);"
        ' push(pairs[0]["value"], 3); say pantry;',
        capsys,
    )

    assert out == 'AURORA: {"卵": [2, 3]}\n'


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say entries([1]);", "entries に渡せるのは辞書だけです"),
        (
            "say from_entries({});",
            "from_entries に渡せるのはリストだけです",
        ),
        (
            "say from_entries([1]);",
            "from_entries の 1 番目は辞書で",
        ),
        (
            'say from_entries([{"key": "卵"}]);',
            "key と value だけを持つ辞書で",
        ),
        (
            'say from_entries([{"key": "卵", "value": 2, "x": 1}]);',
            "key と value だけを持つ辞書で",
        ),
        (
            'say from_entries([{"key": 1, "value": 2}]);',
            "from_entries の 1 番目のkey は文字列で",
        ),
        (
            'say from_entries([{"key": "卵", "value": 2},'
            ' {"key": "卵", "value": 3}]);',
            "from_entries のキー '卵' が重なっています",
        ),
    ],
)
def test_entries_errors(source, message):
    assert message in _error(source)


# 📌 先頭と末尾（first / last）
def test_first_and_last(capsys):
    out = _run(
        'add menu = ["卵", "牛乳", "小麦粉"];'
        " say first(menu); say last(menu);"
        " say first([9]); say last([9]); say menu;",
        capsys,
    )

    assert out == (
        "AURORA: 卵\n"
        "AURORA: 小麦粉\n"
        "AURORA: 9\n"
        "AURORA: 9\n"
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say first([]);", "空のリストのfirstは取り出せません"),
        ("say last([]);", "空のリストのlastは取り出せません"),
        ('say first("卵");', "first に渡せるのはリストだけです"),
        ("say last({});", "last に渡せるのはリストだけです"),
    ],
)
def test_first_and_last_errors(source, message):
    assert message in _error(source)


# 📌 切り取り（take / drop）
def test_take_and_drop(capsys):
    out = _run(
        "add xs = [1, 2, 3, 4];"
        " say take(xs, 2); say take(xs, 0); say take(xs, 99);"
        " say drop(xs, 2); say drop(xs, 0); say drop(xs, 99);"
        " say take(xs, 2.0); say xs;",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2]\n"
        "AURORA: []\n"
        "AURORA: [1, 2, 3, 4]\n"
        "AURORA: [3, 4]\n"
        "AURORA: [1, 2, 3, 4]\n"
        "AURORA: []\n"
        "AURORA: [1, 2]\n"
        "AURORA: [1, 2, 3, 4]\n"
    )


def test_take_returns_a_new_list(capsys):
    out = _run(
        "add xs = [1, 2, 3]; add head = take(xs, 2);"
        " push(head, 9); say xs; say head;",
        capsys,
    )

    assert out == "AURORA: [1, 2, 3]\nAURORA: [1, 2, 9]\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say take("卵", 1);', "take に渡せるのはリストだけです"),
        ("say drop({}, 1);", "drop に渡せるのはリストだけです"),
        ("say take([1], -1);", "take の個数は 0 以上で"),
        ("say drop([1], -1);", "drop の個数は 0 以上で"),
        ("say take([1], 0.5);", "take の個数は整数で"),
        ('say drop([1], "1");', "drop の個数は数値で"),
        ("say take([1], true);", "take の個数は数値で"),
    ],
)
def test_take_and_drop_errors(source, message):
    assert message in _error(source)


# 📌 平ら化（flatten）
def test_flatten_one_level(capsys):
    out = _run(
        "add groups = [[1, 2], [], [3, [4]]];"
        " say flatten(groups); say flatten([]); say groups;",
        capsys,
    )

    assert out == (
        "AURORA: [1, 2, 3, [4]]\n"
        "AURORA: []\n"
        "AURORA: [[1, 2], [], [3, [4]]]\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say flatten(1);", "flatten に渡せるのはリストだけです"),
        (
            "say flatten([[1], 2]);",
            "flatten の 2 番目はリストで書いてください",
        ),
        (
            'say flatten([["卵"], "牛乳"]);',
            "flatten の 2 番目はリストで書いてください",
        ),
    ],
)
def test_flatten_errors(source, message):
    assert message in _error(source)


# 📌 分割（chunk）
def test_chunk(capsys):
    out = _run(
        "add xs = [1, 2, 3, 4, 5];"
        " say chunk(xs, 2); say chunk(xs, 5); say chunk(xs, 99);"
        " say chunk([], 2); say xs;",
        capsys,
    )

    assert out == (
        "AURORA: [[1, 2], [3, 4], [5]]\n"
        "AURORA: [[1, 2, 3, 4, 5]]\n"
        "AURORA: [[1, 2, 3, 4, 5]]\n"
        "AURORA: []\n"
        "AURORA: [1, 2, 3, 4, 5]\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('say chunk("卵", 1);', "chunk に渡せるのはリストだけです"),
        ("say chunk([1], 0);", "chunk の大きさは 1 以上で"),
        ("say chunk([1], -2);", "chunk の大きさは 1 以上で"),
        ("say chunk([1], 1.5);", "chunk の大きさは整数で"),
        ('say chunk([1], "2");', "chunk の大きさは数値で"),
    ],
)
def test_chunk_errors(source, message):
    assert message in _error(source)


# 📌 対応付け（zip_lists）
def test_zip_lists(capsys):
    out = _run(
        'say zip_lists(["卵", "牛乳"], [2, 1]);'
        " say zip_lists([], []);",
        capsys,
    )

    assert out == 'AURORA: [["卵", 2], ["牛乳", 1]]\nAURORA: []\n'


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "say zip_lists([1], {});",
            "zip_lists に渡せるのはリストだけです",
        ),
        (
            'say zip_lists("卵", [1]);',
            "zip_lists に渡せるのはリストだけです",
        ),
        (
            "say zip_lists([1, 2], [1]);",
            "zip_lists の 2 つのリストは同じ長さで",
        ),
        (
            "say zip_lists([], [1]);",
            "（0 個と 1 個です）",
        ),
    ],
)
def test_zip_lists_errors(source, message):
    assert message in _error(source)


# 📌 辞書リストからの取り出し（pluck）
def test_pluck(capsys):
    out = _run(
        'add stock = [{"名前": "卵", "個数": 2},'
        ' {"名前": "牛乳", "個数": 1}];'
        ' say pluck(stock, "名前");'
        ' say sum(pluck(stock, "個数"));'
        ' say pluck([], "名前");',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳"]\n'
        "AURORA: 3\n"
        "AURORA: []\n"
    )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            'say pluck({}, "名前");',
            "pluck に渡せるのはリストだけです",
        ),
        (
            "say pluck([{}], 1);",
            "pluck のキーは文字列で",
        ),
        (
            'say pluck([{"名前": "卵"}, 1], "名前");',
            "pluck できるのは辞書だけのリストです",
        ),
        (
            'say pluck([{"名前": "卵"}], "個数");',
            "キー '個数' は辞書にありません",
        ),
    ],
)
def test_pluck_errors(source, message):
    assert message in _error(source)


# 📌 引数の個数と try / rescue
@pytest.mark.parametrize(
    "source",
    [
        "say merge_dicts({});",
        "say merge_dicts({}, {}, {});",
        'say get_or({}, "卵");',
        'say pick({}, ["卵"], []);',
        'say omit({});',
        "say entries();",
        "say from_entries([], []);",
        "say first();",
        "say last([1], [2]);",
        "say take([1]);",
        "say drop([1], 1, 2);",
        "say flatten();",
        "say chunk([1]);",
        "say zip_lists([1]);",
        'say pluck([], "名前", "個数");',
    ],
)
def test_arity_errors(source):
    assert _error(source).startswith("line 1: ")


def test_errors_can_be_rescued(capsys):
    out = _run(
        'try { say pick({"卵": 2}, ["砂糖"]); }'
        " rescue problem { say problem; }",
        capsys,
    )

    assert out == (
        "AURORA: line 1: キー '砂糖' は辞書にありません\n"
    )


def test_error_line_number():
    message = _error("add xs = [1];\nsay chunk(xs, 0);")

    assert message.startswith("line 2: ")


# 📌 同名レシピの優先
def test_user_recipes_take_priority(capsys):
    out = _run(
        'recipe merge_dicts(a, b) { serve "自前"; }'
        ' recipe pick(d, ks) { serve "自前"; }'
        ' recipe first(xs) { serve "自前"; }'
        ' recipe flatten(xs) { serve "自前"; }'
        ' recipe pluck(xs, key) { serve "自前"; }'
        " say merge_dicts({}, {});"
        ' say pick({}, ["卵"]);'
        " say first([1]); say flatten([[1]]);"
        ' say pluck([], "名前");',
        capsys,
    )

    assert out == "AURORA: 自前\n" * 5


# 📌 CLI と対話モード
def test_cli_runs_organizing_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "organizing.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 塩はまだありません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_collection_expansion(capsys):
    lines = iter(
        [
            ":help",
            'pick({"卵": 2, "牛乳": 1}, ["卵"])',
            'pluck([{"名前": "卵"}], "名前")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "merge_dicts" in out
    assert "zip_lists" in out
    assert out.endswith('{"卵": 2}\n["卵"]\n')
