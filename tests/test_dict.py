"""Phase 6 辞書のテスト（#6）。

リテラル・キー参照・書き換えと追加・組み込みレシピ（keys / values /
has / remove / count）・表示形式・結合・等値・参照の受け渡しと、
学習者に向けた日本語エラーを、字句解析から評価まで通して確認する。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.ast import (
    AddStatement,
    DictLiteral,
    NumberLiteral,
    SayStatement,
    StringLiteral,
)
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser
from asl.tokens import TokenType

ROOT = Path(__file__).resolve().parents[1]


def _parse(source: str) -> list[object]:
    return Parser(Lexer(source).tokenize()).parse()


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(_parse(source))
    return capsys.readouterr().out


def _run_repl(source: str, capsys) -> str:
    from asl.cli import run_repl

    lines = iter(source.splitlines())
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    return capsys.readouterr().out


# 📌 字句解析と構文解析
def test_colon_token():
    types = [token.type for token in Lexer('add d = {"卵": 2};').tokenize()]

    assert TokenType.COLON in types


def test_dict_literal_ast():
    statements = _parse('add d = {"卵": 2}; say d;')

    assert statements[0] == AddStatement(
        "d",
        DictLiteral([(StringLiteral("卵"), NumberLiteral(2))], 1),
        1,
    )
    assert isinstance(statements[1], SayStatement)


def test_empty_dict_and_trailing_comma(capsys):
    out = _run('say {}; say {"卵": 2,};', capsys)

    assert out == 'AURORA: {}\nAURORA: {"卵": 2}\n'


def test_missing_colon_is_syntax_error():
    with pytest.raises(SyntaxError, match="キーの後に ':' が必要です"):
        _parse('say {"卵" 2};')


def test_missing_closing_brace_is_syntax_error():
    with pytest.raises(SyntaxError, match="'}' が必要です"):
        _parse('say {"卵": 2;')


def test_dict_literal_does_not_break_blocks(capsys):
    # 📖 式の位置の { } は辞書、if の後の { } はブロックとして読む。
    out = _run(
        'if {"卵": true}["卵"] { say "ある"; } '
        'repeat count({"卵": 2}) { say "かき混ぜる"; }',
        capsys,
    )

    assert out == "AURORA: ある\nAURORA: かき混ぜる\n"


# 📌 参照・書き換え・基本操作
def test_display_formats_mixed_and_nested(capsys):
    out = _run(
        'say {"卵": 2, "名前": "オーロラ", "味見": true, '
        '"材料": ["卵"], "内側": {"牛乳": 1}};',
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 2, "名前": "オーロラ", "味見": true, '
        '"材料": ["卵"], "内側": {"牛乳": 1}}\n'
    )


def test_read_write_add_and_builtins(capsys):
    out = _run(
        'add pantry = {"卵": 2, "牛乳": 1};'
        'say pantry["卵"];'
        'pantry["小麦粉"] = 3;'
        'pantry["卵"] = 5;'
        "say keys(pantry);"
        "say values(pantry);"
        'say has(pantry, "牛乳");'
        'say has(pantry, "砂糖");'
        'say remove(pantry, "牛乳");'
        "say count(pantry);"
        "say pantry;",
        capsys,
    )

    assert out == (
        "AURORA: 2\n"
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        "AURORA: [5, 1, 3]\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        'AURORA: {"卵": 5, "小麦粉": 3}\n'
    )


def test_keys_and_values_are_new_lists(capsys):
    out = _run(
        'add d = {"卵": 2}; add ks = keys(d); push(ks, "牛乳");'
        'say ks; say keys(d); say has(d, "牛乳");',
        capsys,
    )

    assert out == 'AURORA: ["卵", "牛乳"]\nAURORA: ["卵"]\nAURORA: false\n'


def test_duplicate_keys_last_wins_keeping_first_position(capsys):
    out = _run('say {"卵": 2, "牛乳": 1, "卵": 5};', capsys)

    assert out == 'AURORA: {"卵": 5, "牛乳": 1}\n'


def test_computed_keys(capsys):
    out = _run(
        'add name = "卵"; add d = {name + "の数": 2};'
        'say d["卵の数"]; say d[name + "の数"];',
        capsys,
    )

    assert out == "AURORA: 2\nAURORA: 2\n"


def test_nested_dict_read_and_write(capsys):
    out = _run(
        'add shelf = {"上段": {"卵": 2}};'
        'shelf["上段"]["卵"] = 3;'
        'shelf["上段"]["牛乳"] = 1;'
        'say shelf["上段"]["卵"]; say shelf;',
        capsys,
    )

    assert out == 'AURORA: 3\nAURORA: {"上段": {"卵": 3, "牛乳": 1}}\n'


def test_index_on_literal_and_call_result(capsys):
    out = _run(
        'recipe make() { serve {"卵": 2}; }'
        'say {"牛乳": 1}["牛乳"]; say make()["卵"];',
        capsys,
    )

    assert out == "AURORA: 1\nAURORA: 2\n"


def test_repeat_with_keys_walks_every_entry(capsys):
    out = _run(
        'add pantry = {"卵": 2, "牛乳": 1};'
        "add ks = keys(pantry); add i = 0;"
        "repeat count(ks) { say ks[i]; say pantry[ks[i]]; i = i + 1; }",
        capsys,
    )

    assert out == "AURORA: 卵\nAURORA: 2\nAURORA: 牛乳\nAURORA: 1\n"


# 📌 参照・結合・等値
def test_assignment_aliases_the_same_dict(capsys):
    out = _run(
        'add a = {"卵": 2}; add b = a; b["卵"] = 5; say a;',
        capsys,
    )

    assert out == 'AURORA: {"卵": 5}\n'


def test_recipe_argument_and_return_alias_the_same_dict(capsys):
    out = _run(
        'add pantry = {"卵": 2};'
        'recipe add_egg(d) { d["卵"] = d["卵"] + 1; serve d; }'
        "add same = add_egg(pantry);"
        'same["牛乳"] = 1; say pantry;',
        capsys,
    )

    assert out == 'AURORA: {"卵": 3, "牛乳": 1}\n'


def test_literal_creates_a_fresh_dict_each_time(capsys):
    out = _run(
        "recipe make() { serve {}; }"
        "add a = make(); add b = make();"
        'a["卵"] = 2; say count(b); say a == b;',
        capsys,
    )

    assert out == "AURORA: 0\nAURORA: false\n"


def test_self_referencing_dict_display_and_equality(capsys):
    out = _run(
        'add d = {}; d["自分"] = d; say d; say d == d;'
        'add e = {}; e["自分"] = e; say d == e;',
        capsys,
    )

    assert out == 'AURORA: {"自分": {...}}\nAURORA: true\nAURORA: true\n'


def test_dict_plus_dict_makes_a_new_dict(capsys):
    out = _run(
        'add a = {"卵": 2, "牛乳": 1}; add b = a + {"卵": 5};'
        "say b; say a;",
        capsys,
    )

    assert out == 'AURORA: {"卵": 5, "牛乳": 1}\nAURORA: {"卵": 2, "牛乳": 1}\n'


def test_string_plus_dict_uses_display_form(capsys):
    out = _run('say "在庫: " + {"卵": 2}; say text({"卵": 2});', capsys)

    assert out == 'AURORA: 在庫: {"卵": 2}\nAURORA: {"卵": 2}\n'


def test_dict_equality_compares_contents(capsys):
    out = _run(
        'say {"卵": 2, "牛乳": 1} == {"牛乳": 1, "卵": 2};'
        'say {"卵": 2} == {"卵": 3};'
        'say {"卵": [1, true]} == {"卵": [1, true]};'
        'say {"卵": 1} == {"卵": true};'
        'say {"卵": 2} == [2];'
        'say {"卵": 2} != {};',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: false\nAURORA: false\nAURORA: true\n"
    )


def test_user_recipe_shadows_builtin(capsys):
    out = _run(
        'recipe keys(d) { serve ["全部"]; } say keys({"卵": 2});',
        capsys,
    )

    assert out == 'AURORA: ["全部"]\n'


# 📌 日本語エラー
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ('add d = {}; say d["卵"];', "キー '卵' は辞書にありません"),
        ("add d = {}; say d[0];", "辞書のキーは文字列で書いてください"),
        ("add d = {}; d[0] = 1;", "辞書のキーは文字列で書いてください"),
        ("say {1: 2};", "辞書のキーは文字列で書いてください"),
        ("say {true: 2};", "辞書のキーは文字列で書いてください"),
        ('say remove({}, "卵");', "キー '卵' は辞書にありません"),
        ("say keys([1]);", "keys に渡せるのは辞書だけです"),
        ("say values(1);", "values に渡せるのは辞書だけです"),
        ('say has([1], "卵");', "has に渡せるのは辞書だけです"),
        ("say has({}, 1);", "has のキーは文字列で書いてください"),
        ("say remove({}, 1);", "remove のキーは文字列で書いてください"),
        ("say keys();", "keys の引数は 1 個ですが、0 個渡されています"),
        ('say has({});', "has の引数は 2 個ですが、1 個渡されています"),
        ("say count(true);", "count に渡せるのはリストか文字列か辞書だけです"),
        ("say {} + 1;", "辞書に足せるのは辞書か文字列だけです"),
        ("say 1 + {};", "辞書に足せるのは辞書か文字列だけです"),
        ("say {} - {};", "計算できるのは数値だけです"),
        ("say {} < {};", "比べられるのは数値だけです"),
        ("if {} { say 1; }", "if の条件は true か false で書いてください"),
    ],
)
def test_dict_errors_are_japanese_with_line(source, message):
    with pytest.raises(RuntimeError, match="line 1: "):
        Evaluator().evaluate(_parse(source))
    try:
        Evaluator().evaluate(_parse(source))
    except RuntimeError as error:
        assert message in str(error)


def test_index_assign_validates_key_before_evaluating_value():
    # 📖 キーの型が合わなければ右辺の ask は実行されない。
    evaluator = Evaluator(
        input_fn=lambda prompt: pytest.fail("ask が実行された")
    )
    with pytest.raises(RuntimeError, match="辞書のキーは文字列"):
        evaluator.evaluate(_parse('add d = {}; d[0] = ask "値？";'))


# 📌 対話モードと E2E
def test_repl_multiline_dict_and_index_assign(capsys):
    out = _run_repl(
        'add d = {"卵":\n2}\nd["牛乳"] = 1\nd\n:quit', capsys
    )

    assert '{"卵": 2, "牛乳": 1}' in out


def test_repl_dict_expression_displays_value(capsys):
    out = _run_repl('{"卵": 2}\n:quit', capsys)

    assert '{"卵": 2}' in out


def test_e2e_dict_program(tmp_path):
    program = tmp_path / "dict.asl"
    program.write_text(
        'add pantry = {"卵": 2};\npantry["牛乳"] = 1;\nsay pantry;\n',
        encoding="utf-8",
    )
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == 'AURORA: {"卵": 2, "牛乳": 1}\n'
    assert result.stderr == ""


def test_e2e_missing_key_error_has_no_traceback(tmp_path):
    program = tmp_path / "bad.asl"
    program.write_text('add d = {};\nsay d["卵"];\n', encoding="utf-8")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert "キー '卵' は辞書にありません" in result.stderr
    assert "Traceback" not in result.stderr
