r"""Phase 27 正規表現のテスト（#27）。

pattern_matches / pattern_full_matches（一致確認）、
pattern_find / pattern_find_all / pattern_groups（取り出し）、
pattern_replace（置換）、pattern_split（分割）を、字句解析から
評価・CLI・対話モードまで通して確認する。文字列リテラルには
エスケープ処理が無いため、\d などはそのまま書ける。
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


# 📌 一致確認（pattern_matches / pattern_full_matches）
def test_matches_searches_anywhere(capsys):
    out = _run(
        r'say pattern_matches("卵12個", "[0-9]+個");'
        r' say pattern_matches("卵12個", "^[0-9]+個");'
        r' say pattern_matches("卵12個", "牛乳");'
        r' say pattern_matches("卵12個", "\d+");',
        capsys,
    )

    assert out == "AURORA: true\nAURORA: false\nAURORA: false\nAURORA: true\n"


def test_full_matches_requires_whole_text(capsys):
    out = _run(
        r'say pattern_full_matches("2026-12-23", "\d+-\d+-\d+");'
        r' say pattern_full_matches("日付は2026-12-23", "\d+-\d+-\d+");'
        r' say pattern_full_matches("", "a*");',
        capsys,
    )

    assert out == "AURORA: true\nAURORA: false\nAURORA: true\n"


def test_matches_in_condition(capsys):
    out = _run(
        r'add code = "ABC-123";'
        r' if pattern_full_matches(code, "[A-Z]+-[0-9]+") {'
        r' say "形式が合っています"; } else { say "形式が違います"; }',
        capsys,
    )

    assert out == "AURORA: 形式が合っています\n"


# 📌 取り出し（pattern_find / pattern_find_all / pattern_groups）
def test_find_returns_first_match_or_empty(capsys):
    out = _run(
        r'say pattern_find("卵12個、牛乳3本", "\d+");'
        r' say pattern_find("卵、牛乳", "\d+");'
        r' say pattern_find("abc", "x*");',
        capsys,
    )

    assert out == "AURORA: 12\nAURORA: \nAURORA: \n"


def test_find_all_returns_every_match_in_order(capsys):
    out = _run(
        r'say pattern_find_all("卵12個、牛乳3本、小麦粉500g", "\d+");'
        r' say pattern_find_all("卵、牛乳", "\d+");'
        r' say number(pattern_find_all("a1b2", "\d")[1]) + 10;',
        capsys,
    )

    assert out == (
        'AURORA: ["12", "3", "500"]\n'
        "AURORA: []\n"
        "AURORA: 12\n"
    )


def test_groups_returns_whole_and_groups(capsys):
    out = _run(
        r'add parts = pattern_groups('
        r'"2026-12-23", "([0-9]+)-([0-9]+)-([0-9]+)");'
        r' say parts; say parts[1];'
        r' say pattern_groups("卵", "([0-9]+)");'
        r' say pattern_groups("卵", "卵([0-9]+)?");',
        capsys,
    )

    assert out == (
        'AURORA: ["2026-12-23", "2026", "12", "23"]\n'
        "AURORA: 2026\n"
        "AURORA: []\n"
        'AURORA: ["卵", ""]\n'
    )


def test_groups_with_named_group(capsys):
    out = _run(
        r'say pattern_groups("卵12個", "(?P<name>卵)(?P<count>[0-9]+)個");',
        capsys,
    )

    assert out == 'AURORA: ["卵12個", "卵", "12"]\n'


# 📌 置換（pattern_replace）
def test_replace_all_matches(capsys):
    out = _run(
        r'say pattern_replace("卵12個、牛乳3本", "\d+", "たくさん");'
        r' say pattern_replace("卵、牛乳", "\d+", "たくさん");'
        r' say pattern_replace("a1b2", "\d", "[$0]");',
        capsys,
    )

    assert out == (
        "AURORA: 卵たくさん個、牛乳たくさん本\n"
        "AURORA: 卵、牛乳\n"
        "AURORA: a[1]b[2]\n"
    )


def test_replace_with_groups(capsys):
    out = _run(
        r'say pattern_replace('
        r'"2026-12-23", "([0-9]+)-([0-9]+)-([0-9]+)",'
        r' "$1年$2月$3日");'
        r' say pattern_replace("卵12個", "(卵)([0-9]+)個", "${2}個の$1");'
        r' say pattern_replace('
        r'"卵12個", "(?P<name>卵)(?P<count>[0-9]+)個",'
        r' "${count}個の${name}");'
        r' say pattern_replace("卵", "卵", "$$卵");'
        r' say pattern_replace("卵", "(卵)([0-9]+)?", "[$2]");',
        capsys,
    )

    assert out == (
        "AURORA: 2026年12月23日\n"
        "AURORA: 12個の卵\n"
        "AURORA: 12個の卵\n"
        "AURORA: $卵\n"
        "AURORA: []\n"
    )


def test_replace_single_digit_group_then_literal(capsys):
    # 💡 $10 は 1 番目のグループと文字の 0。10 番目は ${10} と書く。
    out = _run(
        r'say pattern_replace("ab", "(a)(b)", "$10");'
        r' say pattern_replace('
        r'"abcdefghij", "(a)(b)(c)(d)(e)(f)(g)(h)(i)(j)", "${10}");',
        capsys,
    )

    assert out == "AURORA: a0\nAURORA: j\n"


@pytest.mark.parametrize(
    "replacement",
    ["$1", "$x", "$", "${1", "${}", "${name}", "${10}"],
)
def test_replace_bad_reference_is_error(replacement):
    message = _error(
        f'say pattern_replace("卵", "卵", "{replacement}");'
    )

    assert message.startswith("line 1: pattern_replace の置き換える文字列")


def test_replace_bad_reference_errors_without_match():
    # 💡 一致が無くても、置き換える文字列の誤りは先に知らせる。
    message = _error(r'say pattern_replace("卵", "牛乳", "$1");')

    assert "対応するグループがありません" in message


# 📌 分割（pattern_split）
def test_split_by_pattern(capsys):
    out = _run(
        r'say pattern_split("卵、牛乳・小麦粉", "[、・]");'
        r' say pattern_split("卵  牛乳  小麦粉", "\s+");'
        r' say pattern_split("、卵、", "、");'
        r' say pattern_split("卵", "、");',
        capsys,
    )

    assert out == (
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        'AURORA: ["", "卵", ""]\n'
        'AURORA: ["卵"]\n'
    )


def test_split_does_not_include_groups(capsys):
    out = _run(
        r'say pattern_split("卵、牛乳・砂糖", "(、|・)");',
        capsys,
    )

    assert out == 'AURORA: ["卵", "牛乳", "砂糖"]\n'


# 📌 指定（i / m / s）
def test_flags(capsys):
    out = _run(
        # 💡 文字列リテラルの中の改行はそのまま改行として書ける。
        'say pattern_matches("Aurora", "aurora", "i");'
        ' say pattern_matches("Aurora", "aurora");'
        ' say pattern_matches("卵\n牛乳", "^牛乳", "m");'
        ' say pattern_matches("卵\n牛乳", "^牛乳");'
        ' say pattern_matches("卵\n牛乳", "卵.牛乳", "s");'
        ' say pattern_matches("卵\n牛乳", "卵.牛乳");'
        ' say pattern_find_all("AaA", "a", "i");'
        ' say pattern_replace("AaA", "a", "b", "i");',
        capsys,
    )

    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        'AURORA: ["A", "a", "A"]\n'
        "AURORA: bbb\n"
    )


@pytest.mark.parametrize("flags", ['"x"', '"ii"', "1"])
def test_bad_flags_are_errors(flags):
    message = _error(f'say pattern_matches("卵", "卵", {flags});')

    assert message.startswith("line 1: pattern_matches の指定")


# 📌 パターンの形の誤り
@pytest.mark.parametrize(
    "pattern",
    ["[0-9", "(卵", "卵)", "*卵", "卵**", "a{2,1}", "\\"],
)
def test_bad_pattern_is_japanese_error(pattern):
    message = _error(f'say pattern_matches("卵", "{pattern}");')

    assert message.startswith(
        "line 1: pattern_matches のパターンが正しくありません"
    )
    assert "文字目付近" in message


def test_empty_pattern_is_error():
    message = _error(r'say pattern_find("卵", "");')

    assert message == "line 1: pattern_find のパターンは空にできません"


def test_pattern_error_can_be_rescued(capsys):
    out = _run(
        r'try { say pattern_matches("卵", "[0-9"); }'
        r' rescue problem { say "パターンの書き方が違います"; }',
        capsys,
    )

    assert out == "AURORA: パターンの書き方が違います\n"


# 📌 重すぎるパターンへの歯止め
@pytest.mark.parametrize(
    "pattern",
    [
        "(a+)+",
        "(a*)*",
        "(a|aa)+",
        "(ab|cd)+",
        "([0-9]+)*",
        "((a+))+",
        "((a|b))+",
        "(a(b+))+",
        "(a?)*",
        "(?:a+)+",
        "(a+){2}",
    ],
)
def test_heavy_pattern_is_rejected(pattern):
    message = _error(
        f'say pattern_matches("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaab", '
        f'"{pattern}");'
    )

    assert "重すぎるため使えません" in message


@pytest.mark.parametrize(
    "pattern",
    [
        "(?:ab)+",
        "(ab)+",
        "(a|b)c",
        "[*|+]+",
        r"\(a\+\)\+",
        "a+?",
        "a*+",
        "a{2,3}",
        "(?i)aurora",
        "(?i:aurora)+",
        "[]a]+",
        "[^]]+",
        "([0-9]+)?",
        "(a+){0,1}",
        "(a+){1}",
    ],
)
def test_reasonable_pattern_is_allowed(pattern, capsys):
    out = _run(
        f'say pattern_matches("abab aurora ]a (a+)+ aaa", "{pattern}");',
        capsys,
    )

    assert out.startswith("AURORA: ")


@pytest.mark.parametrize(
    "pattern",
    [r"(卵)\1", "(?P<name>卵)(?P=name)", "卵(?=個)", "卵(?!個)",
     "(?<=卵)個", "(?<!卵)個", "(?(1)卵|牛乳)"],
)
def test_backreference_and_lookaround_are_rejected(pattern):
    message = _error(f'say pattern_matches("卵個", "{pattern}");')

    assert "使えません" in message


def test_repeat_count_limit():
    message = _error(r'say pattern_matches("aaa", "a{1001}");')

    assert "繰り返し回数は 1000 までです" in message


def test_pattern_length_limit():
    message = _error(
        f'say pattern_matches("卵", "{"a" * 501}");'
    )

    assert "パターンは 500 文字までです" in message


def test_text_length_limit():
    message = _error(
        f'say pattern_matches("{"あ" * 100001}", "あ");'
    )

    assert "文字列は 100000 文字までです" in message


def test_replace_result_limit():
    message = _error(
        f'say pattern_replace("{"あ" * 100000}", "あ", "{"い" * 11}");'
    )

    assert "結果は 1000000 文字までです" in message


# 📌 引数の形の誤り
@pytest.mark.parametrize(
    "source",
    [
        "say pattern_matches(1, \"卵\");",
        "say pattern_matches(\"卵\", 1);",
        "say pattern_find([\"卵\"], \"卵\");",
        "say pattern_replace(\"卵\", \"卵\", 1);",
        "say pattern_matches(\"卵\");",
        "say pattern_matches(\"卵\", \"卵\", \"i\", \"i\");",
        "say pattern_replace(\"卵\", \"卵\");",
    ],
)
def test_bad_arguments_are_errors(source):
    message = _error(source)

    assert message.startswith("line 1: pattern_")


# 📌 同名レシピの優先
def test_user_recipe_takes_priority(capsys):
    out = _run(
        r'recipe pattern_find(text, pattern) { serve "自前"; }'
        r' say pattern_find("卵12個", "\d+");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 CLI と対話モード
def test_cli_runs_pattern_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "pattern.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: そのパターンは使えません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_pattern(capsys):
    lines = iter(
        [
            ":help",
            r'pattern_find_all("卵12個、牛乳3本", "\d+")',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "pattern_matches" in out
    assert '["12", "3"]' in out
