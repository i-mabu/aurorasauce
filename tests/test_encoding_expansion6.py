"""Phase 98 符号化とハッシュの拡充 6 のテスト（#98）。

hmac_sha3_224 / hmac_sha3_384 / hmac_sha512_224 /
hmac_sha512_256 と hmac_matches の方式追加、encode_base58 /
decode_base58 / is_valid_base58、encode_z85 / decode_z85 /
is_valid_z85、base58_to_hex / hex_to_base58 / z85_to_hex /
hex_to_z85 を確認する。文字列は UTF-8 として扱う。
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


# 📌 HMAC の方式追加と照合
def test_hmac_algorithms_and_matches(capsys):
    out = _run(
        'say hmac_sha3_224("abc", "key");'
        ' say hmac_sha3_384("abc", "key");'
        ' say hmac_sha512_224("abc", "key");'
        ' say hmac_sha512_256("abc", "key");'
        ' say hmac_matches("abc", "key",'
        ' hmac_sha3_224("abc", "key"), "sha3_224");'
        ' say hmac_matches("abc", "key",'
        ' hmac_sha3_384("abc", "key"), "sha3_384");'
        ' say hmac_matches("abc", "別の鍵",'
        ' hmac_sha512_224("abc", "key"), "sha512_224");'
        ' say hmac_matches("abc", "key",'
        ' hmac_sha512_256("abc", "key"), "sha512_256");',
        capsys,
    )

    assert out == (
        "AURORA: 09d9d74e7d761c8f27f07d8d35f95b9d160b6b4d817"
        "5329db68eea6d\n"
        "AURORA: 94f2aa7ae7c4b7b8fa4c612fdb422b3343811b13c"
        "8888257904f543995cdbcba5e49f10f8ed6f7b9ddc1b30b3828815c\n"
        "AURORA: 28bc0433ef684ea9877c2f2437aa0ccfc2e8eb3a9b4"
        "c731606877b4f\n"
        "AURORA: f367b7ca80ab2cf85c23e58b73a8fd525a6fa2c66ff"
        "105804a2d4cf4df06e129\n"
        "AURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: true\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say hmac_sha3_224("abc", "");',
        'say hmac_sha512_256("abc", 1);',
        'say hmac_matches("abc", "key", "abc", "sha3_384");',
        'say hmac_matches("abc", "key",'
        ' hmac_sha256("abc", "key"), "blake2s");',
        'say hmac_sha3_384("abc");',
    ],
)
def test_hmac_errors(source):
    assert "line 1" in _error(source)


# 📌 Base58 との往復・判定・16 進数との相互変換
def test_base58_round_trip_and_validation(capsys):
    out = _run(
        'say encode_base58("卵");'
        ' say encode_base58("hello world");'
        ' say encode_base58("");'
        ' say decode_base58("2L74g");'
        ' say decode_base58(" StV1DL6CwTryKyV ");'
        ' say count(decode_base58("11"));'
        ' say is_valid_base58("2L74g");'
        ' say is_valid_base58("");'
        ' say is_valid_base58("0OIl");'
        ' say is_valid_base58("卵");'
        ' say base58_to_hex("1ZiCa");'
        ' say hex_to_base58("00616263");'
        ' say base58_to_hex("");'
        ' say hex_to_base58("");',
        capsys,
    )

    assert out == (
        "AURORA: 2L74g\nAURORA: StV1DL6CwTryKyV\nAURORA: \n"
        "AURORA: 卵\nAURORA: hello world\nAURORA: 2\n"
        "AURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: false\n"
        "AURORA: 00616263\nAURORA: 1ZiCa\n"
        "AURORA: \nAURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_base58("0OIl");',
        'say decode_base58("2L 74g");',
        'say base58_to_hex("卵");',
        'say hex_to_base58("f");',
        "say encode_base58(1);",
        "say is_valid_base58(1);",
        'say encode_base58(repeat_text("a", 4097));',
        'say hex_to_base58(repeat_text("61", 4097));',
        'say decode_base58(repeat_text("1", 4097));',
    ],
)
def test_base58_errors(source):
    assert "line 1" in _error(source)


# 📌 Z85 との往復・判定・16 進数との相互変換
def test_z85_round_trip_and_validation(capsys):
    out = _run(
        'say encode_z85("卵a");'
        ' say encode_z85("abcd");'
        ' say encode_z85("");'
        ' say decode_z85("<=cVR");'
        ' say decode_z85(" vpA.S ");'
        ' say decode_z85("00000") == decode_hex("00000000");'
        ' say is_valid_z85("vpA.S");'
        ' say is_valid_z85("");'
        ' say is_valid_z85("#####");'
        ' say is_valid_z85("abcd");'
        ' say is_valid_z85(decode_hex("2261626364"));'
        ' say z85_to_hex("vpA.S");'
        ' say hex_to_z85("61626364");'
        ' say z85_to_hex("");'
        ' say hex_to_z85("");',
        capsys,
    )

    assert out == (
        "AURORA: <=cVR\nAURORA: vpA.S\nAURORA: \n"
        "AURORA: 卵a\nAURORA: abcd\nAURORA: true\n"
        "AURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: false\nAURORA: false\n"
        "AURORA: 61626364\nAURORA: vpA.S\n"
        "AURORA: \nAURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say encode_z85("卵");',
        'say decode_z85("#####");',
        'say decode_z85("abcd");',
        'say z85_to_hex(decode_hex("2261626364"));',
        'say hex_to_z85("616263");',
        "say encode_z85(1);",
        "say is_valid_z85(1);",
    ],
)
def test_z85_errors(source):
    assert "line 1" in _error(source)


def test_encoding_expansion6_errors_are_catchable(capsys):
    out = _run(
        'try { say encode_z85("卵"); }'
        ' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピの優先と対話モード
def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe encode_base58(text) { serve "自前"; }'
        ' say encode_base58("卵");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_encoding_expansion6(capsys):
    lines = iter(
        [
            'encode_z85("abcd")',
            ":help",
            ":quit",
        ]
    )
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "hmac_sha3_384" in out
    assert "encode_base58" in out
    assert "hex_to_z85" in out


def test_cli_runs_transcribing_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/transcribing.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 4バイトの倍数ではありません\n" in result.stdout
