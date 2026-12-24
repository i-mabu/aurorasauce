"""Phase 89 乱数の拡充 6 のテスト（#89）。

random_half_normal / random_half_cauchy / random_maxwell /
random_nakagami / random_rice / random_levy /
random_log_series / random_zipf（分布）、random_swap /
random_move / random_insert / random_remove /
random_groups（抽選・並び替え）を、種を固定して確認する。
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


# 📌 分布（半正規・半コーシー・マクスウェル）
def test_random_half_normal_with_seed(capsys):
    out = _run("seed(42); say random_half_normal(2);", capsys)

    assert out == "AURORA: 1.7644978124445376\n"


def test_random_half_cauchy_with_seed(capsys):
    out = _run("seed(42); say random_half_cauchy(2);", capsys)

    assert out == "AURORA: 4.653074663176568\n"


def test_random_maxwell_with_seed(capsys):
    out = _run("seed(42); say random_maxwell(2);", capsys)

    assert out == "AURORA: 2.0170329275889487\n"


def test_scale_zero_returns_zero(capsys):
    out = _run(
        "seed(42); say random_half_normal(0);"
        "say random_half_cauchy(0);"
        "say random_maxwell(0);",
        capsys,
    )

    assert out == "AURORA: 0.0\nAURORA: 0.0\nAURORA: 0.0\n"


def test_scale_errors():
    assert "random_half_normal" in _error(
        "say random_half_normal(-1);"
    )
    assert "random_half_cauchy" in _error(
        'say random_half_cauchy("2");'
    )
    assert "random_maxwell" in _error("say random_maxwell(true);")


# 📌 分布（中上・ライス・レヴィ）
def test_random_nakagami_with_seed(capsys):
    out = _run("seed(42); say random_nakagami(2, 3);", capsys)

    assert out == "AURORA: 3.7258021368530665\n"


def test_random_rice_with_seed(capsys):
    out = _run("seed(42); say random_rice(2, 1);", capsys)

    assert out == "AURORA: 2.917297442472258\n"


def test_random_rice_zero_scale_is_offset(capsys):
    out = _run("seed(42); say random_rice(2, 0);", capsys)

    assert out == "AURORA: 2.0\n"


def test_random_levy_with_seed(capsys):
    out = _run("seed(42); say random_levy(1, 2);", capsys)

    assert out == "AURORA: 3.5694947723155606\n"


def test_random_levy_zero_scale_is_location(capsys):
    out = _run("seed(42); say random_levy(1, 0);", capsys)

    assert out == "AURORA: 1.0\n"


def test_two_argument_distribution_errors():
    assert "random_nakagami" in _error(
        "say random_nakagami(0, 3);"
    )
    assert "random_nakagami" in _error(
        "say random_nakagami(2, -1);"
    )
    assert "random_rice" in _error("say random_rice(-1, 1);")
    assert "random_rice" in _error("say random_rice(2, -1);")
    assert "random_levy" in _error('say random_levy("1", 2);')
    assert "random_levy" in _error("say random_levy(1, -2);")


# 📌 分布（対数級数・ジップ）
def test_random_log_series_with_seed(capsys):
    out = _run("seed(42); say random_log_series(0.5);", capsys)

    assert out == "AURORA: 2\n"


def test_random_log_series_zero_probability(capsys):
    out = _run("seed(42); say random_log_series(0);", capsys)

    assert out == "AURORA: 1\n"


def test_random_log_series_errors():
    assert "random_log_series" in _error(
        "say random_log_series(1);"
    )
    assert "random_log_series" in _error(
        "say random_log_series(-0.5);"
    )
    assert "random_log_series" in _error(
        "say random_log_series(true);"
    )


def test_random_zipf_with_seed(capsys):
    out = _run("seed(42); say random_zipf(2);", capsys)

    assert out == "AURORA: 3\n"


def test_random_zipf_stays_at_least_one(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 { v = random_zipf(1.5);"
        "if v < 1 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_random_zipf_errors():
    assert "random_zipf" in _error("say random_zipf(1);")
    assert "random_zipf" in _error("say random_zipf(0.5);")
    assert "random_zipf" in _error('say random_zipf("2");')


# 📌 抽選・並び替え
def test_random_swap_with_seed(capsys):
    out = _run(
        "seed(42); say random_swap([1, 2, 3, 4, 5]);", capsys
    )

    assert out == "AURORA: [1, 2, 3, 5, 4]\n"


def test_random_swap_short_list(capsys):
    out = _run(
        "seed(42); say random_swap([]); say random_swap([1]);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [1]\n"


def test_random_move_with_seed(capsys):
    out = _run(
        "seed(42); say random_move([1, 2, 3, 4, 5]);", capsys
    )

    assert out == "AURORA: [1, 2, 3, 5, 4]\n"


def test_random_move_keeps_all_elements(capsys):
    out = _run(
        "seed(7); add i = 0; add ok = true; add v = [];"
        "while i < 100 { v = random_move([1, 2, 3, 4]);"
        "if count(v) != 4 { ok = false; }"
        "if sum(v) != 10 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_random_insert_with_seed(capsys):
    out = _run(
        "seed(42); say random_insert([1, 2, 3], 99);", capsys
    )

    assert out == "AURORA: [1, 99, 2, 3]\n"


def test_random_insert_into_empty(capsys):
    out = _run('seed(42); say random_insert([], "あ");', capsys)

    assert out == 'AURORA: ["あ"]\n'


def test_random_remove_with_seed(capsys):
    out = _run(
        "seed(42); say random_remove([1, 2, 3, 4, 5]);", capsys
    )

    assert out == "AURORA: [1, 2, 3, 5]\n"


def test_random_remove_empty_error():
    assert "random_remove" in _error("say random_remove([]);")


def test_random_groups_with_seed(capsys):
    out = _run(
        "seed(42); say random_groups([1, 2, 3, 4, 5, 6], 3);",
        capsys,
    )

    assert out == "AURORA: [[3, 4, 6], [1, 2, 5], []]\n"


def test_random_groups_errors():
    assert "random_groups" in _error(
        "say random_groups([1], 0);"
    )
    assert "random_groups" in _error(
        "say random_groups([1], 10001);"
    )
    assert "random_groups" in _error(
        "say random_groups([1], 1.5);"
    )


def test_list_argument_errors():
    assert "random_swap" in _error('say random_swap("あ");')
    assert "random_move" in _error("say random_move(1);")
    assert "random_insert" in _error("say random_insert(1, 2);")
    assert "random_remove" in _error("say random_remove(1);")
    assert "random_groups" in _error("say random_groups(1, 2);")


def test_original_list_is_not_changed(capsys):
    out = _run(
        'seed(42); add members = ["あお", "そら", "うみ"];'
        "say random_swap(members);"
        "say random_move(members);"
        "say random_insert(members, \"つき\");"
        "say random_remove(members);"
        "say random_groups(members, 2);"
        "say members;",
        capsys,
    )

    assert out.endswith('AURORA: ["あお", "そら", "うみ"]\n')


def test_same_name_recipe_takes_priority(capsys):
    out = _run(
        "recipe random_zipf(exponent) { serve 99; }"
        "say random_zipf(2);",
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_zipf(1); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_argument_count_errors():
    assert "random_half_normal" in _error(
        "say random_half_normal();"
    )
    assert "random_nakagami" in _error(
        "say random_nakagami(2);"
    )
    assert "random_swap" in _error("say random_swap([1], [2]);")
    assert "random_insert" in _error("say random_insert([1]);")
    assert "random_groups" in _error("say random_groups([1]);")


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "random_half_normal" in out
    assert "random_zipf" in out
    assert "random_groups" in out


def test_cli_runs_shuffling_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/shuffling.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert (
        'AURORA: ["あお", "そら", "うみ", "かぜ", "ほし"]\n'
        in result.stdout
    )
