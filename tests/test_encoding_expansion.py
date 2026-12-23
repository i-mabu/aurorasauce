"""Phase 43 符号化とハッシュの拡充のテスト（#43）。

hash_sha384、checksum_crc32 / checksum_adler32、
is_valid_base64 / is_valid_hex / is_valid_url_encoded、
encode_base64_url / decode_base64_url、base64_to_hex /
hex_to_base64、encode_html / decode_html、hash_matches を
確認する。文字列は UTF-8 として扱う。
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


# 📌 ハッシュとチェックサム
def test_hash_sha384_and_checksums(capsys):
    out = _run(
        'say count(hash_sha384("abc"));'
        ' say hash_sha384("abc") == hash_sha384("abc");'
        ' say checksum_crc32("abc");'
        ' say checksum_adler32("abc");'
        ' say checksum_crc32("");',
        capsys,
    )

    assert out == (
        "AURORA: 96\nAURORA: true\nAURORA: 891568578\n"
        "AURORA: 38600999\nAURORA: 0\n"
    )


def test_hash_matches(capsys):
    out = _run(
        'say hash_matches("abc", hash_sha256("abc"));'
        ' say hash_matches("abc", hash_sha384("abc"));'
        ' say hash_matches("abc", hash_sha512("abc"));'
        ' say hash_matches("abd", hash_sha256("abc"));',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say hash_matches("abc", "abc");',
        'say hash_matches("abc", 1);',
        "say hash_matches(\"abc\");",
        'say hash_sha384(1);',
        'say checksum_crc32(1);',
    ],
)
def test_hash_errors(source):
    assert "line 1" in _error(source)


# 📌 形の検証
def test_is_valid_forms(capsys):
    out = _run(
        'say is_valid_base64("5Y21");'
        ' say is_valid_base64("YQ");'
        ' say is_valid_base64("");'
        ' say is_valid_hex("e58db5");'
        ' say is_valid_hex("E58DB5");'
        ' say is_valid_hex("e58db");'
        ' say is_valid_url_encoded("%E5%8D%B5");'
        ' say is_valid_url_encoded("%E5%8D");'
        ' say is_valid_url_encoded("卵");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: true\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: true\nAURORA: true\nAURORA: true\n"
    )


def test_is_valid_rejects_non_string():
    assert "line 1" in _error("say is_valid_base64(1);")


# 📌 URL 用 Base64 と形の変換
def test_base64_url_round_trip(capsys):
    out = _run(
        'say encode_base64_url("卵?牛乳");'
        ' say decode_base64_url("5Y21P-eJm-S5sw");'
        ' say decode_base64_url("YQ");'
        ' say decode_base64_url("YQ==");',
        capsys,
    )

    assert out == (
        "AURORA: 5Y21P-eJm-S5sw\nAURORA: 卵?牛乳\n"
        "AURORA: a\nAURORA: a\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_base64_url("Y+Q=");',
        'say decode_base64_url("Y");',
        'say decode_base64_url("Y=Q=");',
        'say decode_base64_url("卵!!");',
    ],
)
def test_bad_base64_url_is_error(source):
    assert "URL 用 Base64" in _error(source)


def test_base64_hex_conversion(capsys):
    out = _run(
        'say base64_to_hex("5Y21");'
        ' say hex_to_base64("e58db5");'
        ' say hex_to_base64(base64_to_hex("5Y21"));',
        capsys,
    )

    assert out == "AURORA: e58db5\nAURORA: 5Y21\nAURORA: 5Y21\n"


@pytest.mark.parametrize(
    "source",
    [
        'say base64_to_hex("YQ");',
        'say hex_to_base64("e58db");',
    ],
)
def test_bad_conversion_is_error(source):
    assert "line 1" in _error(source)


# 📌 HTML の符号化
def test_html_round_trip(capsys):
    out = _run(
        'say encode_html("<卵> & 牛乳");'
        ' say decode_html("&lt;卵&gt; &amp; 牛乳");'
        ' say decode_html(encode_html("<a>"));',
        capsys,
    )

    assert out == (
        "AURORA: &lt;卵&gt; &amp; 牛乳\n"
        "AURORA: <卵> & 牛乳\nAURORA: <a>\n"
    )


# 📌 同名レシピ優先・対話モード・例
def test_same_name_recipe_wins(capsys):
    out = _run(
        "recipe checksum_crc32(note) { serve 1; }"
        ' say checksum_crc32("abc");',
        capsys,
    )

    assert out == "AURORA: 1\n"


def test_repl_help_mentions_encoding_expansion(capsys):
    lines = iter([":help", ":quit"])

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "hash_matches" in out
    assert "is_valid_base64" in out


def test_cli_runs_sealing_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/sealing.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 96" in result.stdout
    assert "ハッシュ値の形が違います" in result.stdout
