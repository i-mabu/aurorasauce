"""言語仕様の境界ケースをソース文字列から通しで検証するテスト。

Lexer → Parser → Evaluator を実際のプログラムで動かし、
表示形式・型の扱い・エラー文言が仕様どおりであることを固定する。
"""

import pytest

from asl.cli import main


def _run(tmp_path, capsys, source: str) -> tuple[int, str, str]:
    target = tmp_path / "edge.asl"
    target.write_text(source, encoding="utf-8")
    code = main(["run", str(target)])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_mixed_concatenation_formats_each_type(tmp_path, capsys):
    code, out, _ = _run(
        tmp_path, capsys, 'say "n=" + 42 + ", f=" + 2.5 + ", b=" + true;'
    )

    assert code == 0
    assert out == "AURORA: n=42, f=2.5, b=true\n"


def test_precedence_and_unary_minus(tmp_path, capsys):
    code, out, _ = _run(
        tmp_path,
        capsys,
        "say 2 + 3 * 4 - 10 / 5; say (2 + 3) * 4; say -2 * 3; say --5;",
    )

    assert code == 0
    assert out == "AURORA: 12.0\nAURORA: 20\nAURORA: -6\nAURORA: 5\n"


def test_float_display_uses_python_str(tmp_path, capsys):
    code, out, _ = _run(
        tmp_path, capsys, "say 1 / 3; say 2.0; say 100 / 10; say 0.1 + 0.2;"
    )

    assert code == 0
    assert out == (
        "AURORA: 0.3333333333333333\n"
        "AURORA: 2.0\n"
        "AURORA: 10.0\n"
        "AURORA: 0.30000000000000004\n"
    )


def test_comparison_chain_evaluates_left_to_right(tmp_path, capsys):
    # 💡 (1 < 2) == true は真。続く 3 > 2 > 1 は (3 > 2) が true になり、
    # true > 1 は「比べられるのは数値だけです」エラーになる。
    code, out, err = _run(tmp_path, capsys, "say 1 < 2 == true; say 3 > 2 > 1;")

    assert code == 1
    assert out == "AURORA: true\n"
    assert "比べられるのは数値だけです" in err


def test_string_may_contain_newline(tmp_path, capsys):
    code, out, _ = _run(tmp_path, capsys, 'say "a\nb";')

    assert code == 0
    assert out == "AURORA: a\nb\n"


def test_empty_and_comment_only_programs(tmp_path, capsys):
    for source in ("", "# just a comment"):
        code, out, err = _run(tmp_path, capsys, source)
        assert code == 0
        assert out == ""
        assert err == ""


def test_unicode_identifier(tmp_path, capsys):
    code, out, _ = _run(tmp_path, capsys, "add さとう = 5; say さとう;")

    assert code == 0
    assert out == "AURORA: 5\n"


def test_repeat_count_from_expression(tmp_path, capsys):
    code, out, _ = _run(
        tmp_path, capsys, 'add n = 1 + 2; repeat n * 2 { say "x"; }'
    )

    assert code == 0
    assert out == "AURORA: x\n" * 6


def test_nested_repeat_and_if(tmp_path, capsys):
    code, out, _ = _run(
        tmp_path, capsys, 'repeat 2 { if true { repeat 2 { say "n"; } } }'
    )

    assert code == 0
    assert out == "AURORA: n\n" * 4


def test_error_line_points_into_block(tmp_path, capsys):
    code, _, err = _run(
        tmp_path, capsys, 'add x = 1;\nif true {\n  say y;\n}\n'
    )

    assert code == 1
    assert "line 3" in err
    assert "変数 'y' は定義されていません" in err


@pytest.mark.parametrize(
    "source, fragment",
    [
        ('say "a" - "b";', "計算できるのは数値だけです"),
        ("say true + 1;", "計算できるのは数値だけです"),
        ("say 1 / 0;", "0 で割ることはできません"),
        ("say 5 @ 2;", "構文エラー"),
        ('repeat "3" { say "a"; }', "repeat の回数は数値で書いてください"),
        ("add x = 1; add x = 2;", "変数 'x' はすでに定義されています"),
        ("x = 5;", "変数 'x' は定義されていません"),
    ],
)
def test_error_cases(tmp_path, capsys, source, fragment):
    code, _, err = _run(tmp_path, capsys, source)

    assert code == 1
    assert fragment in err
    assert "Traceback" not in err
