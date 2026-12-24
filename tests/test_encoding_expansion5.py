"""Phase 87 符号化とハッシュの拡充 5 のテスト（#87）。

hmac_sha224 / hmac_sha384 / hmac_sha3_256 /
hmac_sha3_512 / hmac_matches、ascii85_to_hex /
hex_to_ascii85、quoted_printable_to_hex /
hex_to_quoted_printable / is_valid_quoted_printable、
encode_punycode / decode_punycode /
is_valid_punycode を確認する。文字列は UTF-8 として扱う。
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
        'say hmac_sha224("abc", "key");'
        ' say hmac_sha384("abc", "key");'
        ' say hmac_sha3_256("abc", "key");'
        ' say hmac_sha3_512("abc", "key");'
        ' say hmac_matches("abc", "key",'
        ' hmac_sha256("abc", "key"));'
        ' say hmac_matches("abc", "key",'
        ' hmac_sha224("abc", "key"), "sha224");'
        ' say hmac_matches("abc", "別の鍵",'
        ' hmac_sha384("abc", "key"), "sha384");'
        ' say hmac_matches("abc", "key",'
        ' hmac_sha3_512("abc", "key"), "sha3_512");',
        capsys,
    )

    assert out == (
        "AURORA: f524670b7e34f31467de0aa96593861cf"
        "65117d414fb2d86158d760e\n"
        "AURORA: 30ddb9c8f347cffbfb44e519d814f074cf4047a55d"
        "6f563324f1c6a33920e5edfb2a34bac60bdc96cd33a95623d7d638\n"
        "AURORA: 09b6dbab8d11795ca7c8d82f1cf91682013c7cb980a"
        "bbb25473be4ae7f7b5683\n"
        "AURORA: 085e4e83503f40b82fef38438bc4905a55dbaa8c8878097a"
        "899db0b57ce7da57a368251c34474f60b3ebacb39b2edaca4b290456"
        "411c76ec7ab61944cfe2288e\n"
        "AURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: true\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say hmac_sha224("abc", "");',
        'say hmac_sha3_256("abc", 1);',
        'say hmac_matches("abc", "key", "abc");',
        'say hmac_matches("abc", "key",'
        ' hmac_sha256("abc", "key"), "sha1");',
        'say hmac_matches("abc", "",'
        ' hmac_sha256("abc", "key"));',
        'say hmac_matches("abc", "key");',
    ],
)
def test_hmac_errors(source):
    assert "line 1" in _error(source)


# 📌 16 進数との相互変換と判定
def test_hex_conversions_and_validation(capsys):
    out = _run(
        'say ascii85_to_hex("jc-Y");'
        ' say hex_to_ascii85("e58db5");'
        ' say quoted_printable_to_hex("=E5=8D=B5=20=3D");'
        ' say hex_to_quoted_printable("e58db5203d");'
        ' say is_valid_quoted_printable("=E5=8D=B5");'
        ' say is_valid_quoted_printable("abc =20");'
        ' say is_valid_quoted_printable("=ZZ");'
        ' say is_valid_quoted_printable("卵");'
        ' say ascii85_to_hex("");'
        ' say hex_to_quoted_printable("");',
        capsys,
    )

    assert out == (
        "AURORA: e58db5\nAURORA: jc-Y\n"
        "AURORA: e58db5203d\nAURORA: =E5=8D=B5=20=3D\n"
        "AURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: false\n"
        "AURORA: \nAURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say ascii85_to_hex("uuuuu");',
        'say hex_to_ascii85("f");',
        'say quoted_printable_to_hex("=ZZ");',
        'say hex_to_quoted_printable("zz");',
        "say is_valid_quoted_printable(1);",
    ],
)
def test_hex_conversion_errors(source):
    assert "line 1" in _error(source)


# 📌 Punycode
def test_punycode_round_trip(capsys):
    out = _run(
        'say encode_punycode("卵");'
        ' say encode_punycode("münchen");'
        ' say encode_punycode("abc");'
        ' say encode_punycode("");'
        ' say decode_punycode("1lr");'
        ' say decode_punycode("mnchen-3ya");'
        ' say decode_punycode("abc-");'
        ' say decode_punycode("");'
        ' say is_valid_punycode("1lr");'
        ' say is_valid_punycode("abc-");'
        ' say is_valid_punycode("卵");'
        ' say is_valid_punycode("mnchen-3YA");',
        capsys,
    )

    assert out == (
        "AURORA: 1lr\nAURORA: mnchen-3ya\n"
        "AURORA: abc-\nAURORA: \n"
        "AURORA: 卵\nAURORA: münchen\n"
        "AURORA: abc\nAURORA: \n"
        "AURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_punycode("卵");',
        'say decode_punycode("mnchen-3YA");',
        "say encode_punycode(1);",
        "say is_valid_punycode(1);",
    ],
)
def test_punycode_errors(source):
    assert "line 1" in _error(source)


# 📌 同名レシピの優先と対話モード
def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe encode_punycode(text) { serve "自前"; }'
        ' say encode_punycode("卵");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_encoding_expansion5(capsys):
    lines = iter([":help", ":quit"])
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "hmac_sha3_512" in out
    assert "hmac_matches" in out
    assert "encode_punycode" in out


def test_cli_runs_validating_example():
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/validating.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: 照合できました\n" in result.stdout
