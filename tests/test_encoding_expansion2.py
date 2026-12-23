"""Phase 54 符号化とハッシュの拡充 2 のテスト（#54）。

hash_sha224 / hash_sha3_256 / hash_sha3_512、
is_valid_base64_url / is_valid_base32、encode_base32 /
decode_base32、base64_to_base64_url / base64_url_to_base64 /
hex_to_base64_url / base64_url_to_hex、encode_url_plus /
decode_url_plus、checksum_matches と、hash_matches の
方式指定を確認する。文字列は UTF-8 として扱う。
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


# 📌 SHA-224 と SHA3
def test_sha224_and_sha3(capsys):
    out = _run(
        'say hash_sha224("abc");'
        ' say count(hash_sha3_256("abc"));'
        ' say count(hash_sha3_512("abc"));'
        ' say hash_sha3_256("abc") == hash_sha256("abc");',
        capsys,
    )

    assert out == (
        "AURORA: 23097d223405d8228642a477bda255b32aadbce4bda0b3f7e36c9da7\n"
        "AURORA: 64\nAURORA: 128\nAURORA: false\n"
    )


# 📌 方式を指定したハッシュ照合
def test_hash_matches_with_algorithm(capsys):
    out = _run(
        'say hash_matches("abc", hash_sha224("abc"), "sha224");'
        ' say hash_matches("abc", hash_sha3_256("abc"), "sha3_256");'
        ' say hash_matches("abc", hash_sha3_512("abc"), "sha3_512");'
        ' say hash_matches("abc", hash_sha256("abc"), "sha3_256");'
        ' say hash_matches("abc", hash_sha256("abc"));',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: true\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say hash_matches("abc", hash_sha256("abc"), "md5");',
        'say hash_matches("abc", hash_sha256("abc"), "sha224");',
        'say hash_matches("abc", hash_sha256("abc"), 1);',
        'say hash_sha224(1);',
        'say hash_sha3_256(1);',
        'say hash_sha3_512(1);',
    ],
)
def test_hash_algorithm_errors(source):
    assert "line 1" in _error(source)


# 📌 チェックサム照合
def test_checksum_matches(capsys):
    out = _run(
        'say checksum_matches("abc", checksum_crc32("abc"));'
        ' say checksum_matches("abc", checksum_crc32("abc"), "crc32");'
        ' say checksum_matches("abc", checksum_adler32("abc"),'
        ' "adler32");'
        ' say checksum_matches("abd", checksum_crc32("abc"));'
        ' say checksum_matches("", 0);',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: true\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say checksum_matches("abc", 1, "md5");',
        'say checksum_matches("abc", -1);',
        'say checksum_matches("abc", 4294967296);',
        'say checksum_matches("abc", 1.5);',
        'say checksum_matches("abc", true);',
        'say checksum_matches("abc", "1");',
        'say checksum_matches("abc", 1, 1);',
        'say checksum_matches("abc");',
    ],
)
def test_checksum_matches_errors(source):
    assert "line 1" in _error(source)


# 📌 Base32
def test_base32_round_trip(capsys):
    out = _run(
        'say encode_base32("f");'
        ' say encode_base32("fo");'
        ' say encode_base32("卵");'
        ' say decode_base32("MY======");'
        ' say decode_base32("my");'
        ' say decode_base32("4WG3K===");'
        ' say encode_base32("");'
        ' say decode_base32("");',
        capsys,
    )

    assert out == (
        "AURORA: MY======\nAURORA: MZXQ====\n"
        "AURORA: 4WG3K===\nAURORA: f\nAURORA: f\n"
        "AURORA: 卵\nAURORA: \nAURORA: \n"
    )


def test_is_valid_base32_and_base64_url(capsys):
    out = _run(
        'say is_valid_base32("MY======");'
        ' say is_valid_base32("MY");'
        ' say is_valid_base32("MZ======");'
        ' say is_valid_base32("MY=====");'
        ' say is_valid_base32("M");'
        ' say is_valid_base32("MZXW6===");'
        ' say is_valid_base64_url("-_8");'
        ' say is_valid_base64_url("-_8=");'
        ' say is_valid_base64_url("+/8=");'
        ' say is_valid_base64_url("Y");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_base32("MZ======");',
        'say decode_base32("MY=====");',
        'say decode_base32("卵");',
        'say encode_base32(1);',
        'say is_valid_base32(1);',
        'say is_valid_base64_url(1);',
    ],
)
def test_base32_errors(source):
    assert "line 1" in _error(source)


# 📌 Base64 の標準形・URL 用・16 進数の相互変換
def test_base64_form_conversions(capsys):
    out = _run(
        'say base64_to_base64_url("+/8=");'
        ' say base64_url_to_base64("-_8");'
        ' say hex_to_base64_url("fbff");'
        ' say base64_url_to_hex("-_8");'
        ' say base64_to_base64_url("5Y21");'
        ' say base64_url_to_base64("");',
        capsys,
    )

    assert out == (
        "AURORA: -_8\nAURORA: +/8=\nAURORA: -_8\n"
        "AURORA: fbff\nAURORA: 5Y21\nAURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say base64_to_base64_url("-_8");',
        'say base64_url_to_base64("+/8=");',
        'say hex_to_base64_url("f");',
        'say base64_url_to_hex("+/8=");',
    ],
)
def test_base64_form_conversion_errors(source):
    assert "line 1" in _error(source)


# 📌 空白を + にする URL 符号化
def test_url_plus_round_trip(capsys):
    out = _run(
        'say encode_url_plus("卵 2個+牛乳");'
        ' say decode_url_plus("a+b%2Bc");'
        ' say decode_url_plus(encode_url_plus("卵 2個+牛乳"));'
        ' say encode_url("a b");'
        ' say decode_url("a+b");',
        capsys,
    )

    assert out == (
        "AURORA: %E5%8D%B5+2%E5%80%8B%2B%E7%89%9B%E4%B9%B3\n"
        "AURORA: a b+c\nAURORA: 卵 2個+牛乳\n"
        "AURORA: a%20b\nAURORA: a+b\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_url_plus("%E5%8D");',
        'say decode_url_plus("%ZZ");',
        'say encode_url_plus(1);',
    ],
)
def test_url_plus_errors(source):
    assert "line 1" in _error(source)


# 📌 同名レシピの優先と対話モード
def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe encode_base32(text) { serve "自前"; }'
        ' say encode_base32("f");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_encoding_expansion2(capsys):
    lines = iter([":help", ":quit"])
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "hash_sha224" in out
    assert "encode_base32" in out
    assert "checksum_matches" in out


def test_cli_runs_stamping_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/stamping.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 方式の名前が違います\n" in result.stdout
