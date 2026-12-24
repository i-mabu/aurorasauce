"""Phase 142 符号化とハッシュの拡充 10 のテスト（#142）。

hmac_md5 / hmac_sha1 と hmac_matches の方式追加、
checksum_jenkins_32 / checksum_bkdr / checksum_crc32c と
checksum_matches の種類追加、encode_xx / decode_xx /
is_valid_xx、xx_to_hex / hex_to_xx、encode_utf7 /
decode_utf7 / is_valid_utf7 を確認する。文字列は UTF-8
として扱う。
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


# 📌 MD5 と SHA-1 の鍵付きハッシュ
def test_hmac_md5_and_sha1(capsys):
    out = _run(
        'say hmac_md5("what do ya want for nothing?", "Jefe");'
        ' say hmac_sha1("what do ya want for nothing?", "Jefe");'
        ' say hmac_md5("", "key");'
        ' say hmac_sha1("卵", "鍵");',
        capsys,
    )

    assert out == (
        "AURORA: 750c783e6ab0b503eaa86e310a5db738\n"
        "AURORA: effcdf6ae5eb2fa2d27416d5f184df9c259a7c79\n"
        "AURORA: 63530468a04e386459855da0063b6596\n"
        "AURORA: 26fad1e981fdf523b54608eb3aa79edc8459259f\n"
    )


def test_hmac_matches_new_kinds(capsys):
    out = _run(
        'say hmac_matches("abc", "key",'
        ' hmac_md5("abc", "key"), "md5");'
        ' say hmac_matches("abc", "key",'
        ' hmac_sha1("abc", "key"), "sha1");'
        ' say hmac_matches("abd", "key",'
        ' hmac_md5("abc", "key"), "md5");',
        capsys,
    )

    assert out == "AURORA: true\nAURORA: true\nAURORA: false\n"


# 📌 Jenkins・BKDR・CRC32C のチェックサム
def test_jenkins_bkdr_crc32c_checksums(capsys):
    out = _run(
        'say checksum_jenkins_32("");'
        ' say checksum_jenkins_32("a");'
        ' say checksum_jenkins_32("foobar");'
        ' say checksum_jenkins_32("卵");'
        ' say checksum_bkdr("");'
        ' say checksum_bkdr("a");'
        ' say checksum_bkdr("foobar");'
        ' say checksum_bkdr("卵");'
        ' say checksum_crc32c("");'
        ' say checksum_crc32c("123456789");'
        ' say checksum_crc32c("foobar");'
        ' say checksum_crc32c("卵");',
        capsys,
    )

    assert out == (
        "AURORA: 0\n"
        "AURORA: 3392050242\n"
        "AURORA: 4182965735\n"
        "AURORA: 2483588834\n"
        "AURORA: 0\n"
        "AURORA: 97\n"
        "AURORA: 3793854125\n"
        "AURORA: 3948521\n"
        "AURORA: 0\n"
        "AURORA: 3808858755\n"
        "AURORA: 224353407\n"
        "AURORA: 1256603567\n"
    )


def test_checksum_matches_new_kinds(capsys):
    out = _run(
        'say checksum_matches('
        '"foobar", checksum_jenkins_32("foobar"), "jenkins32");'
        ' say checksum_matches('
        '"foobar", checksum_bkdr("foobar"), "bkdr");'
        ' say checksum_matches('
        '"foobar", checksum_crc32c("foobar"), "crc32c");'
        ' say checksum_matches("foobar", 0, "crc32c");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: false\n"
    )


# 📌 xxencode との往復
def test_xx_round_trip(capsys):
    out = _run(
        'say encode_xx("");'
        ' say encode_xx("f");'
        ' say encode_xx("foo");'
        ' say encode_xx("foobar");'
        ' say encode_xx("卵");'
        ' say decode_xx("4NaxjMa3m");'
        ' say decode_xx(encode_xx("卵と牛乳"));'
        ' say is_valid_xx("4NaxjMa3m");'
        ' say is_valid_xx("");'
        ' say is_valid_xx("4NaxjMa3");'
        ' say is_valid_xx("4NaxjMa3m\n");'
        ' say xx_to_hex("4NaxjMa3m");'
        ' say hex_to_xx("666f6f626172");',
        capsys,
    )

    assert out == (
        "AURORA: \n"
        "AURORA: -NU++\n"
        "AURORA: 1Naxj\n"
        "AURORA: 4NaxjMa3m\n"
        "AURORA: 1tMqp\n"
        "AURORA: foobar\n"
        "AURORA: 卵と牛乳\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: 666f6f626172\n"
        "AURORA: 4NaxjMa3m\n"
    )


# 📌 UTF-7 との往復
def test_utf7_round_trip(capsys):
    out = _run(
        'say encode_utf7("");'
        ' say encode_utf7("foobar");'
        ' say encode_utf7("+");'
        ' say encode_utf7("卵");'
        ' say encode_utf7("卵と牛乳");'
        ' say decode_utf7("+U3UwaHJbTnM-");'
        ' say decode_utf7(encode_utf7("卵と牛乳"));'
        ' say is_valid_utf7("+U3U-");'
        ' say is_valid_utf7("+-");'
        ' say is_valid_utf7("卵");'
        ' say is_valid_utf7("+U3U");',
        capsys,
    )

    assert out == (
        "AURORA: \n"
        "AURORA: foobar\n"
        "AURORA: +-\n"
        "AURORA: +U3U-\n"
        "AURORA: +U3UwaHJbTnM-\n"
        "AURORA: 卵と牛乳\n"
        "AURORA: 卵と牛乳\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say hmac_md5(1, \"key\");",
        'say hmac_sha1("abc");',
        'say hmac_md5("abc", "");',
        'say hmac_matches("abc", "key", "abc", "md5");',
        'say hmac_matches("abc", "key",'
        ' hmac_md5("abc", "key"), "md4");',
        "say checksum_jenkins_32(1);",
        "say checksum_bkdr();",
        'say checksum_matches("abc", 1, "jenkins");',
        'say checksum_matches("abc", -1, "bkdr");',
        'say checksum_matches("abc", 4294967296, "crc32c");',
        "say encode_xx(1);",
        'say decode_xx("4NaxjMa3");',
        'say decode_xx(" 4NaxjMa3m");',
        'say xx_to_hex("4NaxjMa3");',
        'say hex_to_xx("xyz");',
        "say encode_utf7(1);",
        'say decode_utf7("+");',
        'say decode_utf7("卵");',
        'say decode_utf7("+U3U");',
    ],
)
def test_encoding_expansion10_errors(source):
    assert "line 1" in _error(source)


def test_encoding_expansion10_errors_are_catchable(capsys):
    out = _run(
        'try { say decode_utf7("+"); }'
        ' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe encode_xx(text) { serve "卵"; }'
        ' say encode_xx("foobar");',
        capsys,
    )

    assert out == "AURORA: 卵\n"


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'encode_xx("foobar")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "encode_xx" in out
    assert "encode_utf7" in out


def test_cli_e2e_wrapping(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/wrapping.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "UTF-7 の形ではありません" in result.stdout
