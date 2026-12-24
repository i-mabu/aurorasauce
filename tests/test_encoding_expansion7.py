"""Phase 109 符号化とハッシュの拡充 7 のテスト（#109）。

hash_shake128 / hash_shake256、hmac_blake2s / hmac_blake2b と
hmac_matches の方式追加、encode_base45 / decode_base45 /
is_valid_base45、encode_base62 / decode_base62 /
is_valid_base62、base45_to_hex / hex_to_base45 /
base62_to_hex / hex_to_base62 を確認する。文字列は UTF-8 と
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


# 📌 長さを指定できるハッシュ
def test_shake_hashes(capsys):
    out = _run(
        'say hash_shake128("abc");'
        ' say hash_shake256("abc");'
        ' say hash_shake128("卵", 16);'
        ' say hash_shake256("卵", 16);'
        ' say count(hash_shake128("abc", 1));'
        ' say count(hash_shake256("abc", 512));'
        # 💡 短い出力は長い出力の先頭と一致する。
        ' say starts_with('
        'hash_shake128("abc", 32), hash_shake128("abc", 8));'
        ' say hash_shake128("abc") == hash_shake256("abc");',
        capsys,
    )

    assert out == (
        "AURORA: 5881092dd818bf5cf8a3ddb793fbcba74097d5c"
        "526a6d35f97b83351940f2cc8\n"
        "AURORA: 483366601360a8771c6863080cc4114d8db44530"
        "f8f1e1ee4f94ea37e78b5739\n"
        "AURORA: ce3990369eb9c0601ee7bf15b05f5ea2\n"
        "AURORA: 976c09203506c1fa8042740bdf4b90b0\n"
        "AURORA: 2\nAURORA: 1024\n"
        "AURORA: true\nAURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say hash_shake128("abc", 0);',
        'say hash_shake256("abc", 513);',
        'say hash_shake128("abc", 1.5);',
        'say hash_shake128("abc", "16");',
        "say hash_shake128(1);",
        "say hash_shake256();",
    ],
)
def test_shake_errors(source):
    assert "line 1" in _error(source)


# 📌 BLAKE2 の HMAC と照合
def test_hmac_blake2_and_matches(capsys):
    out = _run(
        'say hmac_blake2s("abc", "key");'
        ' say hmac_blake2b("abc", "key");'
        ' say hmac_matches("abc", "key",'
        ' hmac_blake2s("abc", "key"), "blake2s");'
        ' say hmac_matches("abc", "別の鍵",'
        ' hmac_blake2b("abc", "key"), "blake2b");',
        capsys,
    )

    assert out == (
        "AURORA: 0018bfddc0c878b3e270c6e59b35af01e164a42"
        "d89499c9447a90b58a4d60eb3\n"
        "AURORA: 05cc4815438d5cfe68fff446b8df57828cc96189"
        "de4b4e928e3f06d815d64e5bc15124a02ffd39859b3e2476da"
        "03bc0235ca86df623af2a5631779809e9fd04a\n"
        "AURORA: true\nAURORA: false\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say hmac_blake2s("abc", "");',
        'say hmac_blake2b("abc", 1);',
        'say hmac_matches("abc", "key", "abc", "blake2b");',
        'say hmac_blake2s("abc");',
    ],
)
def test_hmac_blake2_errors(source):
    assert "line 1" in _error(source)


# 📌 Base45 との往復・判定・16 進数との相互変換
def test_base45_round_trip_and_validation(capsys):
    out = _run(
        'say encode_base45("卵");'
        ' say encode_base45("hello world");'
        ' say encode_base45("AB");'
        ' say encode_base45("A");'
        ' say encode_base45("");'
        ' say decode_base45("+0T14");'
        # 💡 空白も使う文字の 1 つなので取り除かない。
        ' say decode_base45("+8D VD82EK4F.KEA2");'
        ' say is_valid_base45("+0T14");'
        ' say is_valid_base45("");'
        ' say is_valid_base45("GGW");'
        ' say is_valid_base45("::");'
        ' say is_valid_base45("A");'
        ' say is_valid_base45("卵");'
        ' say base45_to_hex("720WJC");'
        ' say hex_to_base45("00616263");'
        ' say base45_to_hex("");'
        ' say hex_to_base45("");',
        capsys,
    )

    assert out == (
        "AURORA: +0T14\nAURORA: +8D VD82EK4F.KEA2\n"
        "AURORA: BB8\nAURORA: K1\nAURORA: \n"
        "AURORA: 卵\nAURORA: hello world\n"
        "AURORA: true\nAURORA: true\n"
        "AURORA: false\nAURORA: false\n"
        "AURORA: false\nAURORA: false\n"
        "AURORA: 00616263\nAURORA: 720WJC\n"
        "AURORA: \nAURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_base45("GGW");',
        'say decode_base45("::");',
        'say decode_base45("A");',
        'say base45_to_hex("卵");',
        'say hex_to_base45("f");',
        "say encode_base45(1);",
        "say is_valid_base45(1);",
    ],
)
def test_base45_errors(source):
    assert "line 1" in _error(source)


# 📌 Base62 との往復・判定・16 進数との相互変換
def test_base62_round_trip_and_validation(capsys):
    out = _run(
        'say encode_base62("卵");'
        ' say encode_base62("hello world");'
        ' say encode_base62("");'
        ' say decode_base62("117dV");'
        ' say decode_base62(" AAwf93rvy4aWQVw ");'
        ' say count(decode_base62("00"));'
        ' say is_valid_base62("117dV");'
        ' say is_valid_base62("");'
        ' say is_valid_base62("卵!");'
        ' say base62_to_hex("0QmIN");'
        ' say hex_to_base62("00616263");'
        ' say base62_to_hex("");'
        ' say hex_to_base62("");',
        capsys,
    )

    assert out == (
        "AURORA: 117dV\nAURORA: AAwf93rvy4aWQVw\nAURORA: \n"
        "AURORA: 卵\nAURORA: hello world\nAURORA: 2\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: 00616263\nAURORA: 0QmIN\n"
        "AURORA: \nAURORA: \n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_base62("卵!");',
        'say base62_to_hex("a b");',
        'say hex_to_base62("f");',
        "say encode_base62(1);",
        "say is_valid_base62(1);",
        'say encode_base62(repeat_text("a", 4097));',
        'say hex_to_base62(repeat_text("61", 4097));',
        'say decode_base62(repeat_text("z", 6000));',
    ],
)
def test_base62_errors(source):
    assert "line 1" in _error(source)


def test_encoding_expansion7_errors_are_catchable(capsys):
    out = _run(
        'try { say hash_shake128("abc", 0); }'
        ' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピの優先と対話モード
def test_same_name_recipe_wins(capsys):
    out = _run(
        'recipe encode_base62(text) { serve "自前"; }'
        ' say encode_base62("卵");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


def test_repl_help_mentions_encoding_expansion7(capsys):
    lines = iter(
        [
            'encode_base62("卵")',
            ":help",
            ":quit",
        ]
    )
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "hash_shake128" in out
    assert "hmac_blake2s" in out
    assert "encode_base45" in out
    assert "hex_to_base62" in out


def test_cli_runs_tagging_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/tagging.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: バイト数が範囲外です\n" in result.stdout
