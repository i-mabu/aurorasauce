"""Phase 65 符号化とハッシュの拡充 3 のテスト（#65）。

hash_sha3_224 / hash_sha3_384 / hash_blake2s /
hash_blake2b、encode_base85 / decode_base85 /
is_valid_base85、encode_base32_hex / decode_base32_hex /
is_valid_base32_hex、base32_to_hex / hex_to_base32、
is_valid_hash と、hash_matches の方式追加を確認する。
文字列は UTF-8 として扱う。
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


# 📌 SHA3-224 / SHA3-384 と BLAKE2
def test_sha3_and_blake2(capsys):
    out = _run(
        'say hash_sha3_224("abc");'
        ' say count(hash_sha3_384("abc"));'
        ' say hash_blake2s("abc");'
        ' say count(hash_blake2b("abc"));'
        ' say hash_blake2s("abc") == hash_sha256("abc");',
        capsys,
    )

    assert out == (
        "AURORA: e642824c3f8cf24ad09234ee7d3c766f"
        "c9a3a5168d0c94ad73b46fdf\n"
        "AURORA: 96\n"
        "AURORA: 508c5e8c327c14e2e1a72ba34eeb452f"
        "37458b209ed63a294d999b4c86675982\n"
        "AURORA: 128\nAURORA: false\n"
    )


# 📌 方式を指定した照合とハッシュ値の形の検証
def test_hash_matches_and_is_valid_hash(capsys):
    out = _run(
        'say hash_matches("abc", hash_sha3_224("abc"), "sha3_224");'
        ' say hash_matches("abc", hash_sha3_384("abc"), "sha3_384");'
        ' say hash_matches("abc", hash_blake2s("abc"), "blake2s");'
        ' say hash_matches("abc", hash_blake2b("abc"), "blake2b");'
        ' say hash_matches("abc", hash_sha256("abc"), "blake2s");'
        ' say is_valid_hash(hash_sha3_224("abc"));'
        ' say is_valid_hash(hash_sha3_224("abc"), "sha3_224");'
        ' say is_valid_hash(hash_sha3_224("abc"), "sha256");'
        ' say is_valid_hash("ABCDEF");'
        ' say is_valid_hash("");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: false\nAURORA: false\n"
        "AURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say hash_matches("abc", hash_sha256("abc"), "md5");',
        'say is_valid_hash(hash_sha256("abc"), "md5");',
        'say is_valid_hash(hash_sha256("abc"), 1);',
        "say is_valid_hash(1);",
        'say is_valid_hash("abc", "sha256", "extra");',
        "say hash_sha3_224(1);",
        "say hash_blake2b(1);",
    ],
)
def test_hash_errors(source):
    assert "line 1" in _error(source)


# 📌 Base85
def test_base85_round_trip(capsys):
    out = _run(
        'say encode_base85("f");'
        ' say encode_base85("fo");'
        ' say encode_base85("foobar");'
        ' say encode_base85("卵");'
        ' say decode_base85("W^Zp|VR8");'
        ' say decode_base85("<&Cu");'
        ' say encode_base85("");'
        ' say decode_base85("");'
        ' say is_valid_base85("W&");'
        ' say is_valid_base85("W~");'
        ' say is_valid_base85("~~~~~");'
        ' say is_valid_base85("a");',
        capsys,
    )

    assert out == (
        "AURORA: W&\nAURORA: W^V\nAURORA: W^Zp|VR8\n"
        "AURORA: <&Cu\nAURORA: foobar\nAURORA: 卵\n"
        "AURORA: \nAURORA: \nAURORA: true\n"
        "AURORA: false\nAURORA: false\nAURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_base85("W~");',
        'say decode_base85("~~~~~");',
        'say decode_base85("卵");',
        "say encode_base85(1);",
        "say is_valid_base85(1);",
    ],
)
def test_base85_errors(source):
    assert "line 1" in _error(source)


# 📌 Base32hex
def test_base32_hex_round_trip(capsys):
    out = _run(
        'say encode_base32_hex("f");'
        ' say encode_base32_hex("foobar");'
        ' say encode_base32_hex("卵");'
        ' say decode_base32_hex("CO======");'
        ' say decode_base32_hex("co");'
        ' say decode_base32_hex("SM6RA===");'
        ' say encode_base32_hex("");'
        ' say is_valid_base32_hex("CO======");'
        ' say is_valid_base32_hex("CP======");'
        ' say is_valid_base32_hex("W");',
        capsys,
    )

    assert out == (
        "AURORA: CO======\nAURORA: CPNMUOJ1E8======\n"
        "AURORA: SM6RA===\nAURORA: f\nAURORA: f\n"
        "AURORA: 卵\nAURORA: \nAURORA: true\n"
        "AURORA: false\nAURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_base32_hex("CP======");',
        'say decode_base32_hex("CO=====");',
        'say decode_base32_hex("卵");',
        "say encode_base32_hex(1);",
        "say is_valid_base32_hex(1);",
    ],
)
def test_base32_hex_errors(source):
    assert "line 1" in _error(source)


# 📌 Base32 と 16 進数の相互変換
def test_base32_hex_conversions(capsys):
    out = _run(
        'say base32_to_hex("4WG3K===");'
        ' say hex_to_base32("e58db5");'
        ' say base32_to_hex("");'
        ' say hex_to_base32("");',
        capsys,
    )

    assert out == (
        "AURORA: e58db5\nAURORA: 4WG3K===\n"
        "AURORA: \nAURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say base32_to_hex("MZ======");',
        'say hex_to_base32("f");',
    ],
)
def test_base32_hex_conversion_errors(source):
    assert "line 1" in _error(source)


# 📌 同名レシピの優先と対話モード
def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe encode_base85(text) { serve "自前"; }'
        ' say encode_base85("f");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_encoding_expansion3(capsys):
    lines = iter([":help", ":quit"])
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "hash_blake2s" in out
    assert "encode_base85" in out
    assert "is_valid_hash" in out


def test_cli_runs_binding_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/binding.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 方式の名前が違います\n" in result.stdout
