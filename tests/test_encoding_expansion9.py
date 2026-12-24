"""Phase 131 符号化とハッシュの拡充 9 のテスト（#131）。

hash_md5 / hash_sha1 と hash_matches・is_valid_hash の方式追加、
checksum_fnv1_32 / checksum_fnv1_64 / checksum_sdbm と
checksum_matches の種類追加、encode_base91 / decode_base91 /
is_valid_base91、base91_to_hex / hex_to_base91、encode_uu /
decode_uu / is_valid_uu を確認する。文字列は UTF-8 として扱う。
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


# 📌 MD5 と SHA-1 のハッシュ
def test_md5_and_sha1_hashes(capsys):
    out = _run(
        'say hash_md5("");'
        ' say hash_sha1("");'
        ' say hash_md5("abc");'
        ' say hash_sha1("abc");'
        ' say hash_md5("卵");'
        ' say hash_sha1("卵");',
        capsys,
    )

    assert out == (
        "AURORA: d41d8cd98f00b204e9800998ecf8427e\n"
        "AURORA: da39a3ee5e6b4b0d3255bfef95601890afd80709\n"
        "AURORA: 900150983cd24fb0d6963f7d28e17f72\n"
        "AURORA: a9993e364706816aba3e25717850c26c9cd0d89d\n"
        "AURORA: 6e750fbf9bb070a2017e68433bf32b3c\n"
        "AURORA: e040c580099df1f46802ba13955b9047a4717f03\n"
    )


def test_hash_matches_and_valid_hash_new_kinds(capsys):
    out = _run(
        'say hash_matches("abc", hash_md5("abc"), "md5");'
        ' say hash_matches("abc", hash_sha1("abc"), "sha1");'
        ' say hash_matches("abd", hash_md5("abc"), "md5");'
        ' say is_valid_hash(hash_md5("abc"), "md5");'
        ' say is_valid_hash(hash_sha1("abc"), "sha1");'
        ' say is_valid_hash(hash_md5("abc"), "sha1");'
        ' say is_valid_hash(hash_md5("abc"));',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: true\nAURORA: true\nAURORA: false\n"
        "AURORA: true\n"
    )


# 📌 FNV-1 と sdbm のチェックサム
def test_fnv1_and_sdbm_checksums(capsys):
    out = _run(
        'say checksum_fnv1_32("");'
        ' say checksum_fnv1_64("");'
        ' say checksum_sdbm("");'
        ' say checksum_fnv1_32("a");'
        ' say checksum_fnv1_32("foobar");'
        ' say checksum_fnv1_64("foobar");'
        ' say checksum_sdbm("abc");'
        ' say checksum_fnv1_32("卵");'
        ' say checksum_fnv1_64("卵");'
        ' say checksum_sdbm("卵");',
        capsys,
    )

    assert out == (
        "AURORA: 2166136261\n"
        "AURORA: 14695981039346656037\n"
        "AURORA: 0\n"
        "AURORA: 84696446\n"
        "AURORA: 837857890\n"
        "AURORA: 3750802935296928194\n"
        "AURORA: 807794786\n"
        "AURORA: 1137628172\n"
        "AURORA: 15500203649223744172\n"
        "AURORA: 1901134285\n"
    )


def test_checksum_matches_new_kinds(capsys):
    out = _run(
        'say checksum_matches('
        '"abc", checksum_fnv1_32("abc"), "fnv132");'
        ' say checksum_matches('
        '"abc", checksum_fnv1_64("abc"), "fnv164");'
        ' say checksum_matches('
        '"abc", checksum_sdbm("abc"), "sdbm");'
        ' say checksum_matches("abd", 807794786, "sdbm");',
        capsys,
    )

    assert out == (
        "AURORA: true\nAURORA: true\nAURORA: true\n"
        "AURORA: false\n"
    )


# 📌 Base91 との往復
def test_base91_round_trip(capsys):
    out = _run(
        'say encode_base91("");'
        ' say encode_base91("f");'
        ' say encode_base91("fo");'
        ' say encode_base91("foo");'
        ' say encode_base91("foobar");'
        ' say encode_base91("卵");'
        ' say encode_base91("Hello, Aurora!");'
        ' say decode_base91("dr/2s)uC");'
        ' say decode_base91(encode_base91("卵と牛乳"));'
        ' say is_valid_base91("dr/2s)uC");'
        ' say is_valid_base91("z");'
        ' say is_valid_base91("dr /2s");'
        ' say base91_to_hex("dr/2s)uC");'
        ' say hex_to_base91("666f6f626172");',
        capsys,
    )

    assert out == (
        "AURORA: \n"
        "AURORA: LB\n"
        "AURORA: drD\n"
        "AURORA: dr.J\n"
        "AURORA: dr/2s)uC\n"
        "AURORA: In|P\n"
        "AURORA: >OwJh>}AVct@#NN!Q\n"
        "AURORA: foobar\n"
        "AURORA: 卵と牛乳\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: 666f6f626172\n"
        "AURORA: dr/2s)uC\n"
    )


# 📌 uuencode との往復
def test_uu_round_trip(capsys):
    out = _run(
        'say encode_uu("");'
        ' say encode_uu("f");'
        ' say encode_uu("foo");'
        ' say encode_uu("foobar");'
        ' say encode_uu("卵");'
        ' say decode_uu("&9F]O8F%R");'
        # 💡 0 の文字は空白で書かれた形も読める。
        ' say decode_uu("!9@  ");'
        ' say decode_uu(encode_uu("卵と牛乳"));'
        ' say is_valid_uu("&9F]O8F%R");'
        ' say is_valid_uu("");'
        ' say is_valid_uu("&9F]O8F%");'
        ' say is_valid_uu("!9@``\n");',
        capsys,
    )

    assert out == (
        "AURORA: \n"
        "AURORA: !9@``\n"
        "AURORA: #9F]O\n"
        "AURORA: &9F]O8F%R\n"
        "AURORA: #Y8VU\n"
        "AURORA: foobar\n"
        "AURORA: f\n"
        "AURORA: 卵と牛乳\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
    )


@pytest.mark.parametrize(
    "source",
    [
        "say hash_md5(1);",
        "say hash_sha1();",
        'say hash_md5("abc", "abc");',
        'say hash_matches("abc", "abc", "md5");',
        'say hash_matches("abc", hash_md5("abc"), "md4");',
        'say is_valid_hash("abc", "md4");',
        "say checksum_fnv1_32(1);",
        "say checksum_sdbm();",
        'say checksum_matches("abc", 1, "fnv1");',
        'say checksum_matches("abc", -1, "sdbm");',
        'say checksum_matches("abc", 4294967296, "fnv132");',
        'say encode_base91(1);',
        'say decode_base91("z");',
        'say decode_base91("dr /2s");',
        'say base91_to_hex("z");',
        'say hex_to_base91("xyz");',
        "say encode_uu(1);",
        'say decode_uu("&9F]O8F%");',
        'say decode_uu(" 9F]O");',
        'say decode_uu("#9F]O\n#9F]O");',
    ],
)
def test_encoding_expansion9_errors(source):
    assert "line 1" in _error(source)


def test_encoding_expansion9_errors_are_catchable(capsys):
    out = _run(
        r'try { say decode_uu("&9F]O8F%"); }'
        r' rescue { say "受け止めた"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めた\n"


# 📌 同名レシピ優先・対話モード・実行例
def test_same_name_recipe_wins(capsys):
    out = _run(
        r'recipe encode_base91(text) { serve "卵"; }'
        r' say encode_base91("foobar");',
        capsys,
    )

    assert out == "AURORA: 卵\n"


def test_repl_help_mentions_new_builtins(capsys):
    lines = iter(
        [
            'encode_base91("foobar")',
            ":help",
            ":quit",
        ]
    )

    assert run_repl(input_fn=lambda prompt="": next(lines)) == 0
    out = capsys.readouterr().out
    assert "encode_base91" in out
    assert "encode_uu" in out


def test_cli_e2e_parceling(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "asl.cli", "run", "examples/parceling.asl"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "Base91 の形ではありません" in result.stdout
