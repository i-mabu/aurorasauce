"""Phase 28 ハッシュと符号化のテスト（#28）。

hash_sha256 / hash_sha512（ハッシュ）、encode_base64 /
decode_base64、encode_hex / decode_hex、encode_url /
decode_url（符号化）を、字句解析から評価・CLI・対話モードまで
通して確認する。文字列は UTF-8 として扱う。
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


# 📌 ハッシュ（hash_sha256 / hash_sha512）
def test_hash_sha256_known_values(capsys):
    out = _run(
        'say hash_sha256("");'
        ' say hash_sha256("abc");'
        ' say hash_sha256("卵");',
        capsys,
    )

    assert out == (
        "AURORA: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855\n"
        "AURORA: ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad\n"
        "AURORA: d9ac2c62ddd765e253c7f9d73bdd636603d5d8424551a1bb90d73a2c6e1ddd71\n"
    )


def test_hash_sha512_known_value(capsys):
    out = _run('say hash_sha512("abc");', capsys)

    assert out == (
        "AURORA: ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a"
        "2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f\n"
    )


def test_hash_is_stable_and_sensitive(capsys):
    out = _run(
        'say hash_sha256("卵 2個") == hash_sha256("卵 2個");'
        ' say hash_sha256("卵 2個") == hash_sha256("卵 3個");'
        ' say count(hash_sha256("卵"));'
        ' say count(hash_sha512("卵"));',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: false\nAURORA: 64\nAURORA: 128\n"
    )


# 📌 Base64（encode_base64 / decode_base64）
def test_base64_round_trip(capsys):
    out = _run(
        'say encode_base64("");'
        ' say encode_base64("abc");'
        ' say encode_base64("卵");'
        ' say decode_base64("");'
        ' say decode_base64("YWJj");'
        ' say decode_base64(encode_base64("卵 2個、牛乳 3本"));',
        capsys,
    )

    assert out == (
        "AURORA: \n"
        "AURORA: YWJj\n"
        "AURORA: 5Y21\n"
        "AURORA: \n"
        "AURORA: abc\n"
        "AURORA: 卵 2個、牛乳 3本\n"
    )


def test_base64_padding_and_surrounding_space(capsys):
    out = _run(
        'say encode_base64("a");'
        ' say encode_base64("ab");'
        ' say decode_base64("  YQ==  ");',
        capsys,
    )

    assert out == "AURORA: YQ==\nAURORA: YWI=\nAURORA: a\n"


@pytest.mark.parametrize(
    "source",
    [
        'say decode_base64("YQ");',
        'say decode_base64("Y Q==");',
        'say decode_base64("YQ==YQ==");',
        'say decode_base64("卵!!");',
        'say decode_base64("-_8=");',
    ],
)
def test_bad_base64_is_error(source):
    message = _error(source)

    assert "Base64 の形ではありません" in message


def test_base64_of_non_utf8_is_error():
    # 💡 "/w==" はバイト列 0xFF で、UTF-8 の文字列として読めない。
    message = _error('say decode_base64("/w==");')

    assert "文字列（UTF-8）として読めません" in message


# 📌 16 進数（encode_hex / decode_hex）
def test_hex_round_trip(capsys):
    out = _run(
        'say encode_hex("");'
        ' say encode_hex("abc");'
        ' say encode_hex("卵");'
        ' say decode_hex("");'
        ' say decode_hex("616263");'
        ' say decode_hex("E58DB5");'
        ' say decode_hex("  e58db5  ");'
        ' say decode_hex(encode_hex("卵 2個"));',
        capsys,
    )

    assert out == (
        "AURORA: \n"
        "AURORA: 616263\n"
        "AURORA: e58db5\n"
        "AURORA: \n"
        "AURORA: abc\n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
        "AURORA: 卵 2個\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        'say decode_hex("abc");',
        'say decode_hex("zz");',
        'say decode_hex("61 62");',
        'say decode_hex("0x61");',
    ],
)
def test_bad_hex_is_error(source):
    message = _error(source)

    assert "16 進数の形ではありません" in message


def test_hex_of_non_utf8_is_error():
    message = _error('say decode_hex("ff");')

    assert "文字列（UTF-8）として読めません" in message


# 📌 URL（encode_url / decode_url）
def test_url_round_trip(capsys):
    out = _run(
        'say encode_url("");'
        ' say encode_url("abc-_.~09");'
        ' say encode_url("卵 牛乳");'
        ' say encode_url("a+b&c=d?e");'
        ' say decode_url("");'
        ' say decode_url("%E5%8D%B5%20%E7%89%9B%E4%B9%B3");'
        ' say decode_url("%e5%8d%b5");'
        ' say decode_url(encode_url("卵 + 牛乳 = 朝ごはん"));',
        capsys,
    )

    assert out == (
        "AURORA: \n"
        "AURORA: abc-_.~09\n"
        "AURORA: %E5%8D%B5%20%E7%89%9B%E4%B9%B3\n"
        "AURORA: a%2Bb%26c%3Dd%3Fe\n"
        "AURORA: \n"
        "AURORA: 卵 牛乳\n"
        "AURORA: 卵\n"
        "AURORA: 卵 + 牛乳 = 朝ごはん\n"
    )


def test_url_plus_is_literal_plus(capsys):
    # 💡 空白は %20 なので、+ は + そのものとして読む。
    out = _run('say decode_url("a+b"); say decode_url("a%20b");', capsys)

    assert out == "AURORA: a+b\nAURORA: a b\n"


@pytest.mark.parametrize(
    "source",
    [
        'say decode_url("%");',
        'say decode_url("%1");',
        'say decode_url("%zz");',
        'say decode_url("卵%2");',
    ],
)
def test_bad_url_percent_is_error(source):
    message = _error(source)

    assert "% の後ろには16 進数を 2 桁" in message


def test_url_of_non_utf8_is_error():
    message = _error('say decode_url("%FF");')

    assert "文字列（UTF-8）として読めません" in message


# 📌 上限と try / rescue
def test_input_limit():
    message = _error(f'say hash_sha256("{"あ" * 1000001}");')

    assert "文字列は 1000000 文字までです" in message


def test_encoded_result_limit():
    # 💡 16 進数は 1 バイトが 2 文字になるため、結果側で止まる。
    message = _error(f'say encode_hex("{"a" * 500001}");')

    assert "結果は 1000000 文字までです" in message


def test_errors_can_be_rescued(capsys):
    out = _run(
        'try { say decode_hex("zz"); }'
        ' rescue problem { say "読めません"; }',
        capsys,
    )

    assert out == "AURORA: 読めません\n"


# 📌 引数の形の誤り
@pytest.mark.parametrize(
    "source",
    [
        "say hash_sha256(1);",
        "say hash_sha512(true);",
        'say encode_base64(["卵"]);',
        "say decode_base64();",
        'say encode_hex("卵", "卵");',
        "say decode_hex(1);",
        "say encode_url(1);",
        'say decode_url("卵", "卵");',
    ],
)
def test_bad_arguments_are_errors(source):
    message = _error(source)

    assert message.startswith("line 1: ")


# 📌 同名レシピの優先
def test_user_recipe_takes_priority(capsys):
    out = _run(
        'recipe encode_hex(text) { serve "自前"; }'
        ' say encode_hex("卵");',
        capsys,
    )

    assert out == "AURORA: 自前\n"


# 📌 CLI と対話モード
def test_cli_runs_fingerprint_example(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / "fingerprint.asl"),
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "AURORA: その形は読めません\n" in result.stdout
    assert result.stderr == ""


def test_repl_can_use_encoding(capsys):
    lines = iter(
        [
            ":help",
            'decode_base64(encode_base64("卵"))',
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0

    out = capsys.readouterr().out
    assert "hash_sha256" in out
    assert "卵" in out
