"""Phase 76 符号化とハッシュの拡充 4 のテスト（#76）。

hash_sha512_224 / hash_sha512_256、encode_ascii85 /
decode_ascii85 / is_valid_ascii85、base32_hex_to_hex /
hex_to_base32_hex、base85_to_hex / hex_to_base85、
encode_quoted_printable / decode_quoted_printable、
hmac_sha256 / hmac_sha512 と、hash_matches /
is_valid_hash の方式追加を確認する。文字列は UTF-8 として扱う。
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


# 📌 SHA-512/224 / SHA-512/256
def test_sha512_truncated(capsys):
    out = _run(
        'say hash_sha512_224("abc");'
        ' say hash_sha512_256("abc");'
        ' say hash_sha512_224("abc") == hash_sha224("abc");'
        ' say hash_sha512_256("abc") == hash_sha256("abc");'
        ' say hash_matches("abc", hash_sha512_224("abc"),'
        ' "sha512_224");'
        ' say hash_matches("abc", hash_sha512_256("abc"),'
        ' "sha512_256");'
        ' say is_valid_hash(hash_sha512_224("abc"), "sha512_224");'
        ' say is_valid_hash(hash_sha512_256("abc"), "sha256");',
        capsys,
    )

    assert out == (
        "AURORA: 4634270f707b6a54daae7530460842e20e"
        "37ed265ceee9a43e8924aa\n"
        "AURORA: 53048e2681941ef99b2e29b76b4c7dabe4c2"
        "d0c634fc6d46e0e2f13107e7af23\n"
        "AURORA: false\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: true\nAURORA: true\n"
    )


# 📌 Ascii85
def test_ascii85_round_trip(capsys):
    out = _run(
        'say encode_ascii85("f");'
        ' say encode_ascii85("foobar");'
        ' say encode_ascii85("卵");'
        ' say decode_ascii85("AoDTs@<)");'
        ' say decode_ascii85("jc-Y");'
        ' say encode_ascii85("");'
        ' say decode_ascii85("");'
        ' say is_valid_ascii85("jc-Y");'
        ' say is_valid_ascii85("uuuuu");'
        ' say is_valid_ascii85("z");'
        ' say is_valid_ascii85("a");',
        capsys,
    )

    assert out == (
        "AURORA: Ac\nAURORA: AoDTs@<)\nAURORA: jc-Y\n"
        "AURORA: foobar\nAURORA: 卵\nAURORA: \nAURORA: \n"
        "AURORA: true\nAURORA: false\nAURORA: false\n"
        "AURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_ascii85("uuuuu");',
        'say decode_ascii85("z");',
        'say decode_ascii85("卵");',
        "say encode_ascii85(1);",
        "say is_valid_ascii85(1);",
        "say hash_sha512_224(1);",
    ],
)
def test_ascii85_errors(source):
    assert "line 1" in _error(source)


# 📌 16 進数との相互変換
def test_hex_conversions(capsys):
    out = _run(
        'say base32_hex_to_hex("SM6RA===");'
        ' say hex_to_base32_hex("e58db5");'
        ' say base85_to_hex("<&Cu");'
        ' say hex_to_base85("e58db5");'
        ' say base32_hex_to_hex("");'
        ' say hex_to_base85("");',
        capsys,
    )

    assert out == (
        "AURORA: e58db5\nAURORA: SM6RA===\n"
        "AURORA: e58db5\nAURORA: <&Cu\n"
        "AURORA: \nAURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say base32_hex_to_hex("CP======");',
        'say hex_to_base32_hex("f");',
        'say base85_to_hex("W~");',
        'say hex_to_base85("zz");',
    ],
)
def test_hex_conversion_errors(source):
    assert "line 1" in _error(source)


# 📌 Quoted-Printable
def test_quoted_printable_round_trip(capsys):
    out = _run(
        'say encode_quoted_printable("卵 =");'
        ' say encode_quoted_printable("abc");'
        ' say decode_quoted_printable("=E5=8D=B5=20=3D");'
        ' say decode_quoted_printable("=e5=8d=b5");'
        ' say encode_quoted_printable("");'
        ' say decode_quoted_printable("");',
        capsys,
    )

    assert out == (
        "AURORA: =E5=8D=B5=20=3D\nAURORA: abc\n"
        "AURORA: 卵 =\nAURORA: 卵\nAURORA: \nAURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_quoted_printable("=E5=8D");',
        'say decode_quoted_printable("=ZZ");',
        'say decode_quoted_printable("卵");',
        "say encode_quoted_printable(1);",
    ],
)
def test_quoted_printable_errors(source):
    assert "line 1" in _error(source)


# 📌 HMAC
def test_hmac(capsys):
    out = _run(
        'say hmac_sha256("abc", "key");'
        ' say count(hmac_sha512("abc", "key"));'
        ' say hmac_sha256("abc", "key")'
        ' == hmac_sha256("abc", "別の鍵");'
        ' say hmac_sha256("abc", "key") == hash_sha256("abc");',
        capsys,
    )

    assert out == (
        "AURORA: 9c196e32dc0175f86f4b1cb89289d6619de6"
        "bee699e4c378e68309ed97a1a6ab\n"
        "AURORA: 128\nAURORA: false\nAURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say hmac_sha256("abc", "");',
        'say hmac_sha512("abc", 1);',
        "say hmac_sha256(1, \"key\");",
        'say hmac_sha256("abc");',
    ],
)
def test_hmac_errors(source):
    assert "line 1" in _error(source)


# 📌 同名レシピの優先と対話モード
def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe encode_ascii85(text) { serve "自前"; }'
        ' say encode_ascii85("f");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_encoding_expansion4(capsys):
    lines = iter([":help", ":quit"])
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "hash_sha512_256" in out
    assert "encode_ascii85" in out
    assert "hmac_sha256" in out


def test_cli_runs_signing_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/signing.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 鍵が必要です\n" in result.stdout
