"""Phase 153 エンコーディングとハッシュの拡充 11 のテスト（#153）。

checksum_elf / checksum_ap / checksum_js（別のチェックサム）、
uu_to_hex / hex_to_uu（uuencode と 16 進数の相互変換）、
encode_caesar / decode_caesar（シーザー暗号）、
encode_atbash / decode_atbash（アトバシュ暗号）、
encode_morse / decode_morse / is_valid_morse（モールス信号）、
checksum_luhn（数字の並びの確認）を確認する。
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


# 📌 ELF・AP・JS のチェックサム
def test_checksums(capsys):
    out = _run(
        'say checksum_elf("aurora");'
        ' say checksum_ap("aurora");'
        ' say checksum_js("aurora");'
        ' say checksum_elf("");'
        ' say checksum_ap("");'
        ' say checksum_js("");'
        ' say checksum_matches("aurora", 109876865, "elf");'
        ' say checksum_matches("aurora", 2033385582, "ap");'
        ' say checksum_matches("aurora", 399163352, "js");'
        ' say checksum_matches("aurora", 0, "elf");',
        capsys,
    )
    assert out == (
        "AURORA: 109876865\n"
        "AURORA: 2033385582\n"
        "AURORA: 399163352\n"
        "AURORA: 0\n"
        "AURORA: 2863311530\n"
        "AURORA: 1315423911\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 uuencode と 16 進数の相互変換
def test_uu_hex(capsys):
    out = _run(
        'say uu_to_hex(encode_uu("aurora"));'
        ' say hex_to_uu("6175726f7261");'
        ' say uu_to_hex("");'
        ' say hex_to_uu("");'
        ' say decode_uu(hex_to_uu("e58db5e381a8e7899be4b9b3"));',
        capsys,
    )
    assert out == (
        "AURORA: 6175726f7261\n"
        "AURORA: &875R;W)A\n"
        "AURORA: \n"
        "AURORA: \n"
        "AURORA: 卵と牛乳\n"
    )


# 📌 シーザー暗号とアトバシュ暗号
def test_caesar_atbash(capsys):
    out = _run(
        'say encode_caesar("Aurora Sauce!", 3);'
        ' say decode_caesar("Dxurud Vdxfh!", 3);'
        ' say encode_caesar("abc XYZ", -1);'
        ' say encode_caesar("abc", 26);'
        ' say encode_caesar("卵abc", 1);'
        ' say encode_atbash("Aurora");'
        ' say decode_atbash("Zfiliz");'
        ' say encode_atbash("卵123");',
        capsys,
    )
    assert out == (
        "AURORA: Dxurud Vdxfh!\n"
        "AURORA: Aurora Sauce!\n"
        "AURORA: zab WXY\n"
        "AURORA: abc\n"
        "AURORA: 卵bcd\n"
        "AURORA: Zfiliz\n"
        "AURORA: Aurora\n"
        "AURORA: 卵123\n"
    )


# 📌 モールス信号
def test_morse(capsys):
    out = _run(
        'say encode_morse("SOS aurora 123");'
        ' say encode_morse("  Hello   World  ");'
        ' say encode_morse("");'
        ' say decode_morse("... --- ... / .- ..- .-. --- .-. .-");'
        ' say decode_morse("");'
        ' say is_valid_morse("... --- ...");'
        ' say is_valid_morse("");'
        ' say is_valid_morse("...  ---");'
        ' say is_valid_morse("... --- ... ");'
        ' say is_valid_morse("abc");',
        capsys,
    )
    assert out == (
        "AURORA: ... --- ... / .- ..- .-. --- .-. .- / "
        ".---- ..--- ...--\n"
        "AURORA: .... . .-.. .-.. --- / .-- --- .-. .-.. -..\n"
        "AURORA: \n"
        "AURORA: sos aurora\n"
        "AURORA: \n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
    )


# 📌 Luhn チェック
def test_luhn(capsys):
    out = _run(
        'say checksum_luhn("4242 4242 4242 4242");'
        ' say checksum_luhn("4242-4242-4242-4241");'
        ' say checksum_luhn("79927398713");'
        ' say checksum_luhn("79927398710");',
        capsys,
    )
    assert out == (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
    )


# 📌 形の違う入力は行番号付き日本語エラー
def test_errors():
    assert "モールス信号にできない文字" in _error(
        'say encode_morse("卵");'
    )
    assert "モールス信号の形ではありません" in _error(
        'say decode_morse("...  ---");'
    )
    assert "数字を 2 つ以上" in _error('say checksum_luhn("4");')
    assert "数字を 2 つ以上" in _error(
        'say checksum_luhn("4242a");'
    )
    assert "uuencode の形ではありません" in _error(
        'say uu_to_hex("abc");'
    )
    assert "ずらす数は整数" in _error(
        'say encode_caesar("abc", 1.5);'
    )
    assert "line 1" in _error('say checksum_elf(1);')


# 📌 同名レシピが優先される
def test_recipe_priority(capsys):
    out = _run(
        "recipe encode_morse(text) { serve \"自作\"; }"
        ' say encode_morse("SOS");',
        capsys,
    )
    assert out == "AURORA: 自作\n"


# 📌 対話モードの :help に表示される
def test_repl_help(capsys):
    lines = iter(['encode_morse("SOS")', ":help", ":quit"])
    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "encode_morse" in out
    assert "checksum_luhn" in out


# 📌 サンプルが動く
def test_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/signaling.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "モールス信号にできない文字です" in result.stdout
