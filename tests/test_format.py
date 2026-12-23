"""Phase 19 文字列の整形のテスト（#19）。

format(書式, 値...) が {} に値を埋め込むこと、{0} の位置指定と
{{ }} の波括弧、{:.2f} などの小数・百分率・整数、幅・寄せ・
符号・0 埋め・桁区切り、書式の誤りが行番号付き日本語エラーに
なること、同名レシピが優先されることを確認する。
"""

import subprocess
import sys
from pathlib import Path

import pytest

from asl.cli import main, run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

ROOT = Path(__file__).resolve().parents[1]


def _run(source: str, capsys) -> str:
    Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())
    return capsys.readouterr().out


# 📌 埋め込みの基本
@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ('say format("卵は{}個", 3);', "卵は3個"),
        ('say format("{}と{}", "卵", "牛乳");', "卵と牛乳"),
        ('say format("そのまま");', "そのまま"),
        ('say format("{}", true);', "true"),
        ('say format("{}", ["卵", 2]);', '["卵", 2]'),
        ('say format("{}", {"卵": 2});', '{"卵": 2}'),
        ('say format("{1}と{0}と{1}", "卵", "牛乳");', "牛乳と卵と牛乳"),
        ('say format("波括弧は{{}}");', "波括弧は{}"),
        ('say format("{{{}}}", "卵");', "{卵}"),
        (
            'add template = "{}個"; add eggs = 3;'
            " say format(template, eggs);",
            "3個",
        ),
        (
            'say format("{}個", count(["卵", "牛乳"]));',
            "2個",
        ),
        (
            'say format("外側[{}]", format("内側{}", 2));',
            "外側[内側2]",
        ),
    ],
)
def test_format_embeds_values(capsys, source, expected):
    assert _run(source, capsys) == f"AURORA: {expected}\n"


# 📌 数値の整形
@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ('say format("{:.2f}", 1.2);', "1.20"),
        ('say format("{:f}", 1.2);', "1.20"),
        ('say format("{:.0f}", 2.5);', "3"),
        ('say format("{:.0f}", -2.5);', "-3"),
        ('say format("{:.2f}", 2.675);', "2.68"),
        ('say format("{:.2f}", -0.001);', "-0.00"),
        ('say format("{:.1%}", 0.875);', "87.5%"),
        ('say format("{:%}", 0.5);', "50.00%"),
        ('say format("{:.1%}", -0.125);', "-12.5%"),
        ('say format("{:,}", 1234567);', "1,234,567"),
        ('say format("{:,.2f}", 1234.5);', "1,234.50"),
        ('say format("{:+}", 3);', "+3"),
        ('say format("{:+}", -3);', "-3"),
        ('say format("{: }", 3);', " 3"),
        ('say format("{:08.2f}", -1.2);', "-0001.20"),
        ('say format("{:09,}", 1234);', "00001,234"),
        ('say format("{:6}", 42);', "    42"),
        ('say format("{:<6}", 42);', "42    "),
        ('say format("{:d}", 3.0);', "3"),
        ('say format("{:04d}", 7);', "0007"),
        ('say format("{:,d}", 12345);', "12,345"),
        (
            'say format("{:,.2f}", power(10, 20));',
            "100,000,000,000,000,000,000.00",
        ),
    ],
)
def test_format_numbers(capsys, source, expected):
    assert _run(source, capsys) == f"AURORA: {expected}\n"


# 📌 文字列と表示形式の整形
@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ('say format("{:6}", "卵");', "卵     "),
        ('say format("{:>6}", "卵");', "     卵"),
        ('say format("{:^6}", "牛乳");', "  牛乳  "),
        ('say format("{:^5}", "卵");', "  卵  "),
        ('say format("{:*^7}", "卵");', "***卵***"),
        ('say format("{:あ>4}", "卵");', "あああ卵"),
        ('say format("{:.2}", "オーロラ");', "オー"),
        ('say format("{:.2s}", "オーロラ");', "オー"),
        ('say format("{:>6.2s}", "オーロラ");', "    オー"),
        ('say format("{:6}", true);', "true  "),
        ('say format("{:.3}", [1, 2]);', "[1,"),
    ],
)
def test_format_text(capsys, source, expected):
    assert _run(source, capsys) == f"AURORA: {expected}\n"


# 📌 書式の誤り
@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say format();", "引数は 1 個以上ですが、0 個"),
        ("say format(123, 1);", "書式は文字列"),
        ('say format("{}と{}", "卵");', "値が足りません"),
        ('say format("{}", "卵", "牛乳");', "値が 1 個余っています"),
        ('say format("そのまま", "卵");', "値が 1 個余っています"),
        ('say format("{}と{0}", "卵", "牛乳");', "混ぜられません"),
        ('say format("{0}と{}", "卵", "牛乳");', "混ぜられません"),
        ('say format("{", "卵");', "波括弧が閉じていません"),
        ('say format("}", "卵");', "波括弧が対応していません"),
        ('say format("{name}", "卵");', "空か、0 から始まる位置"),
        ('say format("{-1}", "卵");', "空か、0 から始まる位置"),
        ('say format("{2}", "卵");', "値が足りません"),
        ('say format("{:.2x}", 1.2);', "書式指定 ':.2x' が正しくありません"),
        (
            'say format("{:..2f}", 1.2);',
            "書式指定 ':..2f' が正しくありません",
        ),
        ('say format("{:1001}", 1);', "幅は 1000 まで"),
        ('say format("{:.101f}", 1.2);', "小数点以下の桁数は 100 まで"),
        ('say format("{:>08}", 1);', "0 埋めは寄せ方"),
        ('say format("{:f}", "卵");', ":f は数値にだけ"),
        ('say format("{:%}", true);', ":% は数値にだけ"),
        ('say format("{:d}", 2.5);', ":d は整数の値にだけ"),
        ('say format("{:.2d}", 2);', ":d に小数点以下の桁数"),
        ('say format("{:+}", "卵");', "符号・0 埋め・桁区切りは数値にだけ"),
        ('say format("{:,}", ["卵"]);', "符号・0 埋め・桁区切りは数値にだけ"),
        ('say format("{:+s}", 3);', "符号・0 埋め・桁区切りは数値にだけ"),
        ('say format("{:.2}", 1.234);', "f か % を付けてください"),
        (
            'say format("{:+}", power(10.0, 308) * 10);',
            "有限の数値だけ",
        ),
    ],
)
def test_format_errors_are_japanese(source, message):
    with pytest.raises(RuntimeError, match=message):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_format_error_has_line_number():
    source = 'say "1行目";\nsay format("{:f}", "卵");'

    with pytest.raises(RuntimeError, match="line 2:"):
        Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def test_format_error_can_be_caught(capsys):
    out = _run(
        'try { say format("{:f}", "卵"); }'
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


# 📌 同名レシピと予約語
def test_user_recipe_takes_precedence(capsys):
    out = _run(
        'recipe format(template, value) { serve "材料"; }'
        ' say format("{}", 2);',
        capsys,
    )

    assert out == "AURORA: 材料\n"


def test_format_name_is_not_reserved_word(capsys):
    out = _run("add format = 3; say format;", capsys)

    assert out == "AURORA: 3\n"


# 📌 対話モードと CLI
def test_repl_format_and_help(capsys):
    answers = iter(
        [":help", 'format("卵は{:.1f}個", 2.5)', ":quit"]
    )
    result = run_repl(input_fn=lambda prompt: next(answers))

    out = capsys.readouterr().out
    assert result == 0
    assert "format(" in out
    assert "卵は2.5個\n" in out


def test_cli_run_format(tmp_path, capsys):
    program = tmp_path / "format.asl"
    program.write_text(
        'say format("合計は{:,.2f}円", 1234.5);\n',
        encoding="utf-8",
    )

    assert main(["run", str(program)]) == 0
    assert capsys.readouterr().out == "AURORA: 合計は1,234.50円\n"


def test_cli_e2e_format(tmp_path):
    program = tmp_path / "format.asl"
    program.write_text(
        'say format("{}は{}個", "卵", 3);\n',
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", str(program)],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"},
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == "AURORA: 卵は3個\n"
