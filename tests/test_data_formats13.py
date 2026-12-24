"""Phase 151 データ形式の拡充 13 のテスト（#151）。

key_values_to_toml / toml_to_key_values /
query_string_to_toml / toml_to_query_string /
ini_section_values / toml_section_values /
query_string_values / key_values_values /
first_third_json_lines / middle_third_json_lines /
last_third_json_lines / reverse_sort_range_json_lines /
adjacent_json_line_length_differences を、字句解析から
評価・CLI・対話モードまで通して確認する。
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import run_repl
from asl.evaluator import AslRuntimeError, Evaluator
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
    # 🧾 データファイルを置く作業フォルダは一時フォルダにする。
    monkeypatch.chdir(tmp_path)


# 📌 キーと値・クエリ文字列と平らな TOML の変換
def test_flat_toml_conversions(capsys):
    out = _run(
        'say key_values_to_toml("egg=3\nname=aurora\n");'
        ' say toml_to_key_values("egg = 3\nfresh = true\n");'
        ' say query_string_to_toml("egg=3&name=a+b");'
        " say toml_to_query_string(\"egg = 3\nname = 'a b'\n\");"
        ' say key_values_to_toml("");'
        ' say toml_to_key_values("");'
        ' say query_string_to_toml("");'
        ' say toml_to_query_string("");',
        capsys,
    )

    assert out == (
        'AURORA: egg = "3"\n'
        'name = "aurora"\n'
        "\n"
        "AURORA: egg=3\n"
        "fresh=true\n"
        "\n"
        'AURORA: egg = "3"\n'
        'name = "a b"\n'
        "\n"
        "AURORA: egg=3&name=a+b\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
    )


def test_flat_toml_round_trip(capsys):
    out = _run(
        'say toml_to_key_values(key_values_to_toml("egg=3\n"));'
        " say toml_to_query_string("
        'query_string_to_toml("egg=3&name=a+b"));',
        capsys,
    )

    assert out == "AURORA: egg=3\n\nAURORA: egg=3&name=a+b\n"


def test_flat_toml_errors(capsys):
    with pytest.raises(AslRuntimeError, match="真偽値だけ"):
        _run(
            'say toml_to_key_values("[pantry]\negg = 3\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="真偽値だけ"):
        _run(
            'say toml_to_query_string("tags = [1, 2]\n");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="重なって"):
        _run(
            'say key_values_to_toml("egg=3\negg=2\n");', capsys
        )
    with pytest.raises(AslRuntimeError, match="空にできません"):
        _run('say query_string_to_toml("=3");', capsys)
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run("say key_values_to_toml(2);", capsys)


# 📌 値の取り出し
def test_values_extraction(capsys):
    out = _run(
        'say ini_section_values("[pantry]\negg=3\nmilk=2\n",'
        ' "pantry");'
        ' say ini_section_values("[fridge]\n", "fridge");'
        ' say toml_section_values("[pantry]\negg = 3\n'
        'fresh = true\n", "pantry");'
        ' say query_string_values("a=1&b=2");'
        ' say key_values_values("a=1\nb=2\n");'
        ' say query_string_values("");'
        ' say key_values_values("");',
        capsys,
    )

    assert out == (
        'AURORA: ["3", "2"]\n'
        "AURORA: []\n"
        "AURORA: [3, true]\n"
        'AURORA: ["1", "2"]\n'
        'AURORA: ["1", "2"]\n'
        "AURORA: []\n"
        "AURORA: []\n"
    )


def test_values_extraction_errors(capsys):
    with pytest.raises(
        AslRuntimeError, match="セクション .* はありません"
    ):
        _run(
            'say ini_section_values("[pantry]\n", "fridge");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="表 .* はありません"):
        _run(
            'say toml_section_values("egg = 3\n", "egg");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="表 .* はありません"):
        _run(
            'say toml_section_values("[pantry]\n", "fridge");',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="文字列だけ"):
        _run('say ini_section_values("[pantry]\n", 2);', capsys)


# 📌 JSON Lines の 3 等分・範囲の降順・長さの差
def test_json_lines_thirds(capsys):
    out = _run(
        'say first_third_json_lines("1\n2\n3\n4\n5\n6\n7\n");'
        ' say middle_third_json_lines("1\n2\n3\n4\n5\n6\n7\n");'
        ' say last_third_json_lines("1\n2\n3\n4\n5\n6\n7\n");'
        ' say first_third_json_lines("1\n");'
        ' say middle_third_json_lines("1\n");'
        ' say last_third_json_lines("1\n");'
        ' say first_third_json_lines("");',
        capsys,
    )

    assert out == (
        "AURORA: 1\n2\n3\n\n"
        "AURORA: 4\n5\n\n"
        "AURORA: 6\n7\n\n"
        "AURORA: 1\n\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: \n"
    )


def test_json_lines_range_and_differences(capsys):
    out = _run(
        'say reverse_sort_range_json_lines("2\n10\n1\n", 0, 2);'
        ' say reverse_sort_range_json_lines("1\n3\n2\n", 1, 3);'
        ' say reverse_sort_range_json_lines("1\n2\n", 1, 1);'
        ' say adjacent_json_line_length_differences('
        '"1\n22\n333\n");'
        ' say adjacent_json_line_length_differences("1\n");'
        ' say adjacent_json_line_length_differences("");',
        capsys,
    )

    assert out == (
        "AURORA: 2\n10\n1\n\n"
        "AURORA: 1\n3\n2\n\n"
        "AURORA: 1\n2\n\n"
        "AURORA: [1, 1]\n"
        "AURORA: []\n"
        "AURORA: []\n"
    )


def test_json_lines_errors(capsys):
    with pytest.raises(AslRuntimeError, match="範囲外"):
        _run(
            'say reverse_sort_range_json_lines("1\n", 0, 2);',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="0 以上"):
        _run(
            'say reverse_sort_range_json_lines("1\n", -1, 1);',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="終了位置以下"):
        _run(
            'say reverse_sort_range_json_lines("1\n2\n", 2, 1);',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="整数で"):
        _run(
            'say reverse_sort_range_json_lines("1\n", 0.5, 1);',
            capsys,
        )
    with pytest.raises(AslRuntimeError, match="JSON Lines"):
        _run('say first_third_json_lines("x\n");', capsys)


def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe key_values_values(text) {\n  serve 99;\n}\n"
        'say key_values_values("a=1\n");',
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_repl_can_use_data_formats13(capsys):
    lines = iter(
        [
            'key_values_values("a=1")',
            'first_third_json_lines("1")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out

    assert "key_values_to_toml" in out
    assert "adjacent_json_line_length_differences" in out


def test_cli_e2e_recording(tmp_path):
    program = tmp_path / "main.asl"
    program.write_text(
        'say toml_to_query_string(query_string_to_toml("a=1"));\n'
        'say key_values_values("a=1\n");\n',
        encoding="utf-8",
    )
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src")

    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        capture_output=True,
        text=True,
        env=env,
        cwd=tmp_path,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout == 'AURORA: a=1\nAURORA: ["1"]\n'
