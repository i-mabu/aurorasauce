"""Phase 100 乱数の拡充 7 のテスト（#100）。

random_kumaraswamy / random_arcsine /
random_wigner_semicircle / random_yule_simon /
random_borel / random_beta_binomial /
random_zero_inflated_poisson / random_truncated_normal
（分布）、random_window / random_chunks /
random_replace / random_duplicate /
random_shuffle_segment（抽出・並び替え）を、
種を固定して確認する。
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


# 📌 分布（クマラスワミ・逆正弦・ウィグナー半円）
def test_random_kumaraswamy_with_seed(capsys):
    out = _run("seed(42); say random_kumaraswamy(2, 3);", capsys)

    assert out == "AURORA: 0.6025219006354479\n"


def test_random_arcsine_with_seed(capsys):
    out = _run("seed(42); say random_arcsine(0, 10);", capsys)

    assert out.startswith("AURORA: 8.440612915569")


def test_random_arcsine_same_bounds(capsys):
    out = _run("seed(42); say random_arcsine(5, 5);", capsys)

    assert out == "AURORA: 5.0\n"


def test_random_wigner_semicircle_with_seed(capsys):
    out = _run(
        "seed(42); say random_wigner_semicircle(2);", capsys
    )

    assert out == "AURORA: 0.9662595150872932\n"


def test_random_wigner_semicircle_zero_radius(capsys):
    out = _run(
        "seed(42); say random_wigner_semicircle(0);", capsys
    )

    assert out == "AURORA: 0.0\n"


def test_continuous_distribution_errors():
    assert "random_kumaraswamy" in _error(
        "say random_kumaraswamy(0, 3);"
    )
    assert "random_kumaraswamy" in _error(
        "say random_kumaraswamy(2, -1);"
    )
    assert "random_arcsine" in _error(
        "say random_arcsine(10, 0);"
    )
    assert "random_arcsine" in _error(
        'say random_arcsine("0", 10);'
    )
    assert "random_wigner_semicircle" in _error(
        "say random_wigner_semicircle(-1);"
    )
    assert "random_wigner_semicircle" in _error(
        "say random_wigner_semicircle(true);"
    )


# 📌 分布（ユール・サイモン・ボレル）
def test_random_yule_simon_with_seed(capsys):
    out = _run("seed(42); say random_yule_simon(1);", capsys)

    assert out == "AURORA: 3\n"


def test_random_borel_with_seed(capsys):
    out = _run("seed(42); say random_borel(0.5);", capsys)

    assert out == "AURORA: 2\n"


def test_random_borel_zero_mean(capsys):
    out = _run("seed(42); say random_borel(0);", capsys)

    assert out == "AURORA: 1\n"


def test_discrete_distribution_errors():
    assert "random_yule_simon" in _error(
        "say random_yule_simon(0);"
    )
    assert "random_yule_simon" in _error(
        'say random_yule_simon("1");'
    )
    assert "random_borel" in _error("say random_borel(1);")
    assert "random_borel" in _error("say random_borel(-0.5);")


# 📌 分布（ベータ二項・ゼロ過剰ポアソン・切断正規）
def test_random_beta_binomial_with_seed(capsys):
    out = _run(
        "seed(42); say random_beta_binomial(10, 2, 3);", capsys
    )

    assert out == "AURORA: 4\n"


def test_random_beta_binomial_zero_trials(capsys):
    out = _run(
        "seed(42); say random_beta_binomial(0, 2, 3);", capsys
    )

    assert out == "AURORA: 0\n"


def test_random_zero_inflated_poisson_with_seed(capsys):
    out = _run(
        "seed(42); say random_zero_inflated_poisson(0.5, 3);",
        capsys,
    )

    assert out == "AURORA: 1\n"


def test_random_zero_inflated_poisson_always_zero(capsys):
    out = _run(
        "seed(42); say random_zero_inflated_poisson(1, 3);",
        capsys,
    )

    assert out == "AURORA: 0\n"


def test_random_truncated_normal_with_seed(capsys):
    out = _run(
        "seed(42); say random_truncated_normal(0, 1, -1, 1);",
        capsys,
    )

    assert out == "AURORA: 0.42591142267680926\n"


def test_random_truncated_normal_stays_in_range(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 {"
        "v = random_truncated_normal(10, 3, 8, 12);"
        "if v < 8 { ok = false; }"
        "if v > 12 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_count_distribution_errors():
    assert "random_beta_binomial" in _error(
        "say random_beta_binomial(-1, 2, 3);"
    )
    assert "random_beta_binomial" in _error(
        "say random_beta_binomial(10, 0, 3);"
    )
    assert "random_beta_binomial" in _error(
        "say random_beta_binomial(10, 2, -3);"
    )
    assert "random_zero_inflated_poisson" in _error(
        "say random_zero_inflated_poisson(1.5, 3);"
    )
    assert "random_zero_inflated_poisson" in _error(
        "say random_zero_inflated_poisson(0.5, 101);"
    )
    assert "random_truncated_normal" in _error(
        "say random_truncated_normal(0, 0, -1, 1);"
    )
    assert "random_truncated_normal" in _error(
        "say random_truncated_normal(0, 1, 1, 1);"
    )
    assert "random_truncated_normal" in _error(
        "say random_truncated_normal(0, 1, 2, -2);"
    )


# 📌 抽出・並び替え
def test_random_window_with_seed(capsys):
    out = _run(
        "seed(42); say random_window([1, 2, 3, 4, 5], 2);",
        capsys,
    )

    assert out == "AURORA: [2, 3]\n"


def test_random_window_zero_and_full(capsys):
    out = _run(
        "seed(42); say random_window([1, 2, 3], 0);"
        "say random_window([1, 2, 3], 3);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [1, 2, 3]\n"


def test_random_chunks_with_seed(capsys):
    out = _run(
        "seed(42); say random_chunks([1, 2, 3, 4, 5], 3);",
        capsys,
    )

    assert out == "AURORA: [[1], [], [2, 3, 4, 5]]\n"


def test_random_chunks_one_and_empty(capsys):
    out = _run(
        "seed(42); say random_chunks([1, 2, 3], 1);"
        "say random_chunks([], 2);",
        capsys,
    )

    assert out == "AURORA: [[1, 2, 3]]\nAURORA: [[], []]\n"


def test_random_replace_with_seed(capsys):
    out = _run(
        "seed(42); say random_replace([1, 2, 3], 9);", capsys
    )

    assert out == "AURORA: [1, 9, 3]\n"


def test_random_replace_empty_error():
    assert "random_replace" in _error(
        "say random_replace([], 9);"
    )


def test_random_duplicate_with_seed(capsys):
    out = _run(
        "seed(42); say random_duplicate([1, 2, 3]);", capsys
    )

    assert out == "AURORA: [1, 2, 2, 3]\n"


def test_random_duplicate_empty_error():
    assert "random_duplicate" in _error(
        "say random_duplicate([]);"
    )


def test_random_shuffle_segment_with_seed(capsys):
    out = _run(
        "seed(42); say random_shuffle_segment([1, 2, 3, 4, 5]);",
        capsys,
    )

    assert out == "AURORA: [1, 2, 3, 5, 4]\n"


def test_random_shuffle_segment_short_list(capsys):
    out = _run(
        "seed(42); say random_shuffle_segment([]);"
        "say random_shuffle_segment([1]);",
        capsys,
    )

    assert out == "AURORA: []\nAURORA: [1]\n"


def test_extraction_errors():
    assert "random_window" in _error(
        "say random_window([1, 2], 3);"
    )
    assert "random_window" in _error(
        "say random_window([1, 2], -1);"
    )
    assert "random_window" in _error(
        "say random_window([1, 2], 1.5);"
    )
    assert "random_chunks" in _error(
        "say random_chunks([1, 2], 0);"
    )
    assert "random_chunks" in _error(
        "say random_chunks([1, 2], 10001);"
    )
    assert "random_window" in _error(
        'say random_window("あ", 1);'
    )
    assert "random_chunks" in _error("say random_chunks(1, 2);")
    assert "random_replace" in _error("say random_replace(1, 9);")
    assert "random_duplicate" in _error(
        "say random_duplicate(1);"
    )
    assert "random_shuffle_segment" in _error(
        "say random_shuffle_segment(1);"
    )


def test_original_list_is_not_changed(capsys):
    out = _run(
        'seed(42); add members = ["あお", "そら", "うみ"];'
        "say random_window(members, 2);"
        "say random_chunks(members, 2);"
        'say random_replace(members, "つき");'
        "say random_duplicate(members);"
        "say random_shuffle_segment(members);"
        "say members;",
        capsys,
    )

    assert out.endswith('AURORA: ["あお", "そら", "うみ"]\n')


def test_same_name_recipe_takes_priority(capsys):
    out = _run(
        "recipe random_borel(mean) { serve 99; }"
        "say random_borel(0.5);",
        capsys,
    )

    assert out == "AURORA: 99\n"


def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_borel(1); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_argument_count_errors():
    assert "random_kumaraswamy" in _error(
        "say random_kumaraswamy(2);"
    )
    assert "random_truncated_normal" in _error(
        "say random_truncated_normal(0, 1, -1);"
    )
    assert "random_window" in _error(
        "say random_window([1]);"
    )
    assert "random_duplicate" in _error(
        "say random_duplicate([1], [2]);"
    )


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "random_kumaraswamy" in out
    assert "random_truncated_normal" in out
    assert "random_shuffle_segment" in out


def test_cli_runs_tossing_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/tossing.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "置き換えられません" in result.stdout
