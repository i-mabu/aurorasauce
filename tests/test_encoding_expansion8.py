"""Phase 120 符号化とハッシュの拡充 8 のテスト（#120）。

checksum_fnv1a_32 / checksum_fnv1a_64 / checksum_djb2 と
checksum_matches の種類追加、encode_base32_crockford /
decode_base32_crockford / is_valid_base32_crockford、
encode_base36 / decode_base36 / is_valid_base36、
base32_crockford_to_hex / hex_to_base32_crockford /
base36_to_hex / hex_to_base36 を確認する。文字列は UTF-8 と
して扱う。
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


# 📌 FNV-1a と djb2 のチェックサム
def test_fnv_and_djb2_checksums(capsys):
    out = _run(
        'say checksum_fnv1a_32("");'
        ' say checksum_fnv1a_64("");'
        ' say checksum_djb2("");'
        ' say checksum_fnv1a_32("a");'
        ' say checksum_fnv1a_32("foobar");'
        ' say checksum_fnv1a_64("foobar");'
        ' say checksum_djb2("abc");'
        ' say checksum_fnv1a_32("卵");'
        ' say checksum_fnv1a_64("卵");'
        ' say checksum_djb2("卵");',
        capsys,
    )

    assert out == (
        "AURORA: 2166136261\n"
        "AURORA: 14695981039346656037\n"
        "AURORA: 5381\n"
        "AURORA: 3826002220\n"
        "AURORA: 3214735720\n"
        "AURORA: 9625390261332436968\n"
        "AURORA: 193485963\n"
        "AURORA: 979218182\n"
        "AURORA: 1858372680711826182\n"
        "AURORA: 193631212\n"
    )


def test_checksum_matches_new_kinds(capsys):
    out = _run(
        'say checksum_matches('
        '"abc", checksum_fnv1a_32("abc"), "fnv1a32");'
        ' say checksum_matches('
        '"abc", checksum_fnv1a_64("abc"), "fnv1a64");'
        ' say checksum_matches('
        '"abc", checksum_djb2("abc"), "djb2");'
        ' say checksum_matches("abd", 440920331, "fnv1a32");'
        # 💡 64 ビット版は 32 ビットの上限を超える数も比べられる。
        ' say checksum_matches('
        '"abc", 16654208175385433931, "fnv1a64");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: true\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say checksum_fnv1a_32(1);',
        "say checksum_fnv1a_64();",
        'say checksum_djb2("abc", "abc");',
        'say checksum_matches("abc", 1, "fnv1");',
        'say checksum_matches("abc", -1, "djb2");',
        'say checksum_matches("abc", 4294967296, "fnv1a32");',
        'say checksum_matches("abc", 4294967296, "djb2");',
        "say checksum_matches("
        '"abc", 18446744073709551616, "fnv1a64");',
    ],
)
def test_checksum_errors(source):
    assert "line 1" in _error(source)


# 📌 Crockford Base32 との往復
def test_base32_crockford_round_trip(capsys):
    out = _run(
        'say encode_base32_crockford("");'
        ' say encode_base32_crockford("f");'
        ' say encode_base32_crockford("fo");'
        ' say encode_base32_crockford("foo");'
        ' say encode_base32_crockford("foob");'
        ' say encode_base32_crockford("fooba");'
        ' say encode_base32_crockford("foobar");'
        ' say encode_base32_crockford("卵");'
        ' say decode_base32_crockford("CSQPYRK1E8");'
        ' say decode_base32_crockford("");'
        # 💡 小文字・区切りの -・見間違えやすい文字も読める。
        ' say decode_base32_crockford("csqpy-rk1e8");'
        ' say decode_base32_crockford("WP6VA") == "卵";'
        ' say is_valid_base32_crockford("CSQPYRK1E8");'
        ' say is_valid_base32_crockford("");'
        ' say is_valid_base32_crockford("CS");'
        ' say is_valid_base32_crockford("A");'
        ' say is_valid_base32_crockford("AAA");'
        ' say is_valid_base32_crockford("AAAAAA");'
        ' say is_valid_base32_crockford("U");'
        ' say is_valid_base32_crockford("CR==");'
        ' say is_valid_base32_crockford("C R");',
        capsys,
    )

    assert out == (
        "AURORA: \n"
        "AURORA: CR\n"
        "AURORA: CSQG\n"
        "AURORA: CSQPY\n"
        "AURORA: CSQPYRG\n"
        "AURORA: CSQPYRK1\n"
        "AURORA: CSQPYRK1E8\n"
        "AURORA: WP6VA\n"
        "AURORA: foobar\n"
        "AURORA: \n"
        "AURORA: foobar\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


def test_base32_crockford_aliases_and_hex(capsys):
    out = _run(
        # 💡 I・L は 1、O は 0 として読む。
        'say base32_crockford_to_hex("O1GP4RR");'
        ' say base32_crockford_to_hex("01GP4RR");'
        ' say hex_to_base32_crockford("00616263");'
        ' say hex_to_base32_crockford("");'
        ' say base32_crockford_to_hex("");',
        capsys,
    )

    assert out == (
        "AURORA: 00616263\n"
        "AURORA: 00616263\n"
        "AURORA: 01GP4RR\n"
        "AURORA: \n"
        "AURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_base32_crockford("CS");',
        'say decode_base32_crockford("U");',
        # 💡 中身が UTF-8 として読めない形。
        'say decode_base32_crockford("ZW");',
        "say encode_base32_crockford(1);",
        'say hex_to_base32_crockford("abc");',
    ],
)
def test_base32_crockford_errors(source):
    assert "line 1" in _error(source)


# 📌 Base36 との往復
def test_base36_round_trip(capsys):
    out = _run(
        'say encode_base36("");'
        ' say encode_base36("abc");'
        ' say encode_base36("hello");'
        ' say encode_base36("卵");'
        ' say decode_base36("3ssir");'
        # 💡 大文字・小文字は区別せず、前後の空白は取り除く。
        ' say decode_base36(" 8YG1H ");'
        ' say decode_base36("");'
        ' say is_valid_base36("5pzcszu7");'
        ' say is_valid_base36("");'
        ' say is_valid_base36("卵!");'
        ' say is_valid_base36("a b");'
        ' say base36_to_hex("03ssir");'
        ' say hex_to_base36("00616263");'
        ' say hex_to_base36("");'
        ' say base36_to_hex("");',
        capsys,
    )

    assert out == (
        "AURORA: \n"
        "AURORA: 3ssir\n"
        "AURORA: 5pzcszu7\n"
        "AURORA: 8yg1h\n"
        "AURORA: abc\n"
        "AURORA: 卵\n"
        "AURORA: \n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: 00616263\n"
        "AURORA: 03ssir\n"
        "AURORA: \n"
        "AURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_base36("卵!");',
        # 💡 中身が UTF-8 として読めない形（0xff）。
        'say decode_base36("73");',
        "say encode_base36(1);",
        'say hex_to_base36("abc");',
        # 💡 対象は 4096 バイトまで。
        'say encode_base36("' + "a" * 4097 + '");',
        'say decode_base36("' + "z" * 7000 + '");',
    ],
)
def test_base36_errors(source):
    assert "line 1" in _error(source)


def test_base36_oversized_is_not_valid(capsys):
    out = _run(
        'say is_valid_base36("' + "z" * 7000 + '");',
        capsys,
    )

    assert out == "AURORA: false\n"


def test_encoding_expansion8_errors_are_catchable(capsys):
    out = _run(
        'try { say decode_base32_crockford("U"); }'
        ' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピの優先と対話モード
def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe encode_base36(text) { serve "自前"; }'
        ' say encode_base36("卵");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_encoding_expansion8(capsys):
    lines = iter(
        [
            'encode_base36("卵")',
            ":help",
            ":quit",
        ]
    )
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "checksum_fnv1a_32" in out
    assert "checksum_djb2" in out
    assert "encode_base32_crockford" in out
    assert "hex_to_base36" in out


def test_cli_runs_identifying_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/identifying.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: Base36 の形ではありません\n" in result.stdout
