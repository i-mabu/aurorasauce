"""Phase 13 JSON の読み書きのテスト（#13）。

parse_json / to_json を、字句解析から評価・CLI・対話モードまで
通して確認する。文字列リテラルには引用符を書けないため、辞書を
含む JSON はファイル経由か to_json の往復で用意する。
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


@pytest.fixture(autouse=True)
def _work_in_tmp(tmp_path, monkeypatch):
    # 🧾 JSON ファイルを置く作業フォルダは一時フォルダにする。
    monkeypatch.chdir(tmp_path)


# 📌 JSON 文字列を値にする
def test_parse_json_scalars(capsys):
    out = _run(
        'say parse_json("2"); say parse_json("2.5");'
        ' say parse_json("true"); say parse_json("false");'
        ' say parse_json("-3");',
        capsys,
    )

    assert out == (
        "AURORA: 2\nAURORA: 2.5\nAURORA: true\n"
        "AURORA: false\nAURORA: -3\n"
    )


def test_parse_json_list(capsys):
    out = _run(
        'add items = parse_json("[1, true, 2.5]");'
        " say items; say items[1]; say count(items);",
        capsys,
    )

    assert out == "AURORA: [1, true, 2.5]\nAURORA: true\nAURORA: 3\n"


def test_parse_json_dict_from_file(capsys, tmp_path):
    (tmp_path / "recipe.json").write_text(
        '{"卵": 2, "材料": ["牛乳", "小麦粉"], "甘い": true}',
        encoding="utf-8",
    )

    out = _run(
        'add data = parse_json(read_file("recipe.json"));'
        ' say data["卵"]; say data["材料"][0]; say keys(data);',
        capsys,
    )

    assert out == (
        'AURORA: 2\nAURORA: 牛乳\nAURORA: ["卵", "材料", "甘い"]\n'
    )


def test_parse_json_string_value_from_file(capsys, tmp_path):
    (tmp_path / "name.json").write_text('"オーロラ"', encoding="utf-8")

    out = _run('say parse_json(read_file("name.json"));', capsys)

    assert out == "AURORA: オーロラ\n"


def test_parse_json_exponent_and_whitespace(capsys):
    out = _run('say parse_json(" 1e3 "); say parse_json("[]");', capsys)

    assert out == "AURORA: 1000.0\nAURORA: []\n"


def test_parse_json_duplicate_keys_last_wins(capsys, tmp_path):
    # 🧾 辞書リテラルと同じく、同じキーは後の値で上書きする。
    (tmp_path / "dup.json").write_text(
        '{"卵": 1, "卵": 5}', encoding="utf-8"
    )

    out = _run('say parse_json(read_file("dup.json"))["卵"];', capsys)

    assert out == "AURORA: 5\n"


def test_parse_json_result_is_mutable_value(capsys):
    out = _run(
        'add items = parse_json("[1, 2]"); push(items, 3); say items;',
        capsys,
    )

    assert out == "AURORA: [1, 2, 3]\n"


# 📌 値を JSON 文字列にする
def test_to_json_dict_and_list(capsys):
    out = _run(
        'say to_json({"卵": 2, "材料": ["牛乳", true, 2.5]});'
        ' say to_json([]); say to_json({});',
        capsys,
    )

    assert out == (
        'AURORA: {"卵": 2, "材料": ["牛乳", true, 2.5]}\n'
        "AURORA: []\nAURORA: {}\n"
    )


def test_to_json_scalars(capsys):
    out = _run(
        'say to_json("卵"); say to_json(2); say to_json(2.5);'
        " say to_json(true); say to_json(false);",
        capsys,
    )

    assert out == (
        'AURORA: "卵"\nAURORA: 2\nAURORA: 2.5\n'
        "AURORA: true\nAURORA: false\n"
    )


def test_to_json_escapes_string_contents(capsys):
    # 🧾 改行を含む文字列は JSON の決まりで逃がして書く。
    out = _run('say to_json("卵\n牛乳");', capsys)

    assert out == 'AURORA: "卵\\n牛乳"\n'


def test_json_round_trip_through_file(capsys, tmp_path):
    out = _run(
        'add data = {"卵": 2, "材料": ["牛乳", true]};'
        ' write_file("recipe.json", to_json(data));'
        ' add loaded = parse_json(read_file("recipe.json"));'
        " say loaded == data; say loaded;",
        capsys,
    )

    assert out == 'AURORA: true\nAURORA: {"卵": 2, "材料": ["牛乳", true]}\n'
    assert (tmp_path / "recipe.json").read_text(encoding="utf-8") == (
        '{"卵": 2, "材料": ["牛乳", true]}'
    )


def test_json_round_trip_nested(capsys):
    out = _run(
        'add data = {"a": [{"b": [1, {"c": "卵"}]}]};'
        " say parse_json(to_json(data)) == data;",
        capsys,
    )

    assert out == "AURORA: true\n"


# 📌 形の違う JSON・言語に無い値
@pytest.mark.parametrize(
    "source",
    [
        'say parse_json("");',
        'say parse_json("{卵}");',
        'say parse_json("[1,");',
        'say parse_json("卵");',
        "say parse_json(\"[1, 2,]\");",
    ],
)
def test_parse_json_invalid_is_japanese_error(source, capsys):
    with pytest.raises(RuntimeError, match="JSON として読めません"):
        _run(source, capsys)


def test_parse_json_error_shows_position(capsys):
    out = _run(
        'try { say parse_json("[1, x]"); }'
        " rescue problem { say problem; }",
        capsys,
    )

    assert out == (
        "AURORA: line 1: JSON として読めません"
        "（JSON の 1 行目 5 列目付近）\n"
    )


def test_parse_json_null_is_error(capsys):
    out = _run(
        'try { say parse_json("null"); }'
        " rescue problem { say problem; }",
        capsys,
    )

    assert out == (
        "AURORA: line 1: JSON の null はこの言語の値にできません\n"
    )


def test_parse_json_nested_null_is_error(capsys):
    with pytest.raises(RuntimeError, match="null"):
        _run('say parse_json("[1, null]");', capsys)


@pytest.mark.parametrize("text", ["NaN", "Infinity", "-Infinity", "1e999"])
def test_parse_json_non_finite_is_error(text, capsys):
    with pytest.raises(RuntimeError, match="JSON として読めません"):
        _run(f'say parse_json("{text}");', capsys)


def test_parse_json_huge_integer_is_error(capsys, tmp_path):
    (tmp_path / "big.json").write_text("9" * 5000, encoding="utf-8")

    with pytest.raises(RuntimeError, match="数値が大きすぎます"):
        _run('say parse_json(read_file("big.json"));', capsys)


def test_parse_json_deeply_nested_is_error(capsys, tmp_path):
    (tmp_path / "deep.json").write_text(
        "[" * 2000 + "]" * 2000, encoding="utf-8"
    )

    with pytest.raises(RuntimeError, match="入れ子が深すぎます"):
        _run('say parse_json(read_file("deep.json"));', capsys)


@pytest.mark.parametrize(
    "source",
    ["say parse_json(2);", "say parse_json([1]);", "say parse_json(true);"],
)
def test_parse_json_requires_string(source, capsys):
    with pytest.raises(
        RuntimeError, match="parse_json に渡せるのは文字列だけです"
    ):
        _run(source, capsys)


def test_to_json_self_reference_is_error(capsys):
    out = _run(
        "add items = [1]; push(items, items);"
        " try { say to_json(items); }"
        " rescue problem { say problem; }",
        capsys,
    )

    assert out == "AURORA: line 1: 自分自身を含む値は JSON にできません\n"


def test_to_json_self_referencing_dict_is_error(capsys):
    with pytest.raises(RuntimeError, match="自分自身を含む値"):
        _run('add data = {}; data["自分"] = data; say to_json(data);', capsys)


def test_to_json_shared_reference_is_allowed(capsys):
    # 🧾 同じリストを 2 か所で使うだけなら、自分自身を含まない。
    out = _run(
        'add items = ["卵"]; say to_json([items, items]);', capsys
    )

    assert out == 'AURORA: [["卵"], ["卵"]]\n'


def test_to_json_non_finite_is_error():
    # 🧾 言語の計算では有限でない数値は作れないため、検査を直接確かめる。
    with pytest.raises(RuntimeError, match="大きすぎる数値"):
        Evaluator._check_json_value(float("inf"), 1, for_write=True)


def test_to_json_huge_integer_is_error(capsys):
    with pytest.raises(RuntimeError, match="大きすぎて JSON にできません"):
        _run("say to_json(power(10, 5000));", capsys)


def test_to_json_deeply_nested_is_error(capsys):
    source = (
        "add value = [1]; repeat 2000 { value = [value]; }"
        " say to_json(value);"
    )

    with pytest.raises(RuntimeError, match="入れ子が深すぎます"):
        _run(source, capsys)


# 📌 同名レシピ優先・引数の数
def test_user_recipe_overrides_builtin(capsys):
    out = _run(
        'recipe to_json(value) { serve "自前"; } say to_json(2);',
        capsys,
    )

    assert out == "AURORA: 自前\n"


@pytest.mark.parametrize(
    "source",
    ["say parse_json();", 'say parse_json("[]", "[]");', "say to_json();"],
)
def test_json_builtin_arity(source, capsys):
    with pytest.raises(RuntimeError, match="引数は 1 個ですが"):
        _run(source, capsys)


# 📌 CLI・対話モード
def test_cli_reports_json_error_in_japanese(tmp_path):
    program = tmp_path / "broken.asl"
    program.write_text('say parse_json("{卵}");\n', encoding="utf-8")

    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"},
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert "JSON として読めません" in result.stderr
    assert "Traceback" not in result.stderr


def test_repl_can_use_json(capsys):
    lines = iter(['to_json({"卵": 2})', 'parse_json("[1, 2]")', ":quit"])

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert '{"卵": 2}' in out
    assert "[1, 2]" in out
