"""Phase 122 乱数の拡充 9 のテスト（#122）。

random_chi / random_log_logistic /
random_birnbaum_saunders / random_raised_cosine /
random_continuous_bernoulli / random_irwin_hall /
random_bates / random_poisson_binomial（分布）、
random_segment / random_drop_segment / random_stride /
random_reverse_prefix / random_reverse_suffix
（抽出・並び替え）を、種を固定して確認する。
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


# 📌 分布（カイ・対数ロジスティック・疲労寿命）
def test_random_chi_with_seed(capsys):
    out = _run("seed(42); say random_chi(3);", capsys)

    assert out == "AURORA: 2.192079291976482\n"


def test_random_log_logistic_with_seed(capsys):
    out = _run(
        "seed(42); say random_log_logistic(2, 3);", capsys
    )

    assert out == "AURORA: 5.081829199925928\n"


def test_random_birnbaum_saunders_with_seed(capsys):
    out = _run(
        "seed(42); say random_birnbaum_saunders(0.5, 2);",
        capsys,
    )

    assert out == "AURORA: 3.0980445480871452\n"


def test_zero_scale_distributions(capsys):
    out = _run(
        "seed(42);"
        "say random_log_logistic(2, 0);"
        "say random_birnbaum_saunders(0.5, 0);",
        capsys,
    )

    assert out == "AURORA: 0.0\nAURORA: 0.0\n"


def test_positive_distribution_errors():
    assert "random_chi" in _error("say random_chi(0);")
    assert "random_chi" in _error('say random_chi("3");')
    assert "random_log_logistic" in _error(
        "say random_log_logistic(0, 3);"
    )
    assert "random_log_logistic" in _error(
        "say random_log_logistic(2, -3);"
    )
    assert "random_birnbaum_saunders" in _error(
        "say random_birnbaum_saunders(0, 2);"
    )
    assert "random_birnbaum_saunders" in _error(
        "say random_birnbaum_saunders(0.5, -2);"
    )


# 📌 分布（余弦・連続ベルヌーイ）
def test_random_raised_cosine_with_seed(capsys):
    out = _run(
        "seed(42); say random_raised_cosine(10, 2);", capsys
    )

    assert out == "AURORA: 10.50946122144436\n"


def test_random_raised_cosine_zero_scale(capsys):
    out = _run(
        "seed(42); say random_raised_cosine(10, 0);", capsys
    )

    assert out == "AURORA: 10.0\n"


def test_random_raised_cosine_stays_in_range(capsys):
    out = _run(
        "seed(2); add i = 0; add ok = true; add v = 0;"
        "while i < 200 {"
        "v = random_raised_cosine(10, 2);"
        "if v < 8 { ok = false; }"
        "if v > 12 { ok = false; }"
        "i = i + 1; }"
        "say ok;",
        capsys,
    )

    assert out == "AURORA: true\n"


def test_random_continuous_bernoulli_with_seed(capsys):
    out = _run(
        "seed(42); say random_continuous_bernoulli(0.75);",
        capsys,
    )

    assert out == "AURORA: 0.827880566161934\n"


def test_random_continuous_bernoulli_edges(capsys):
    out = _run(
        "seed(42);"
        "say random_continuous_bernoulli(0);"
        "say random_continuous_bernoulli(1);"
        "say random_continuous_bernoulli(0.5);",
        capsys,
    )

    assert out == (
        "AURORA: 0.0\n"
        "AURORA: 1.0\n"
        "AURORA: 0.27860113025513866\n"
    )


def test_bounded_distribution_errors():
    assert "random_raised_cosine" in _error(
        "say random_raised_cosine(10, -2);"
    )
    assert "random_continuous_bernoulli" in _error(
        "say random_continuous_bernoulli(-0.1);"
    )
    assert "random_continuous_bernoulli" in _error(
        "say random_continuous_bernoulli(1.1);"
    )


# 📌 分布（合計・平均・成功回数）
def test_random_irwin_hall_with_seed(capsys):
    out = _run("seed(42); say random_irwin_hall(4);", capsys)

    assert out == "AURORA: 1.5242671184275196\n"


def test_random_bates_with_seed(capsys):
    out = _run("seed(42); say random_bates(4);", capsys)

    assert out == "AURORA: 0.3810667796068799\n"


def test_random_poisson_binomial_with_seed(capsys):
    out = _run(
        "seed(42);"
        "say random_poisson_binomial([0.1, 0.5, 0.9]);"
        "say random_poisson_binomial([1, 1, 0]);",
        capsys,
    )

    assert out == "AURORA: 2\nAURORA: 2\n"


def test_count_distribution_errors():
    assert "random_irwin_hall" in _error(
        "say random_irwin_hall(0);"
    )
    assert "random_irwin_hall" in _error(
        "say random_irwin_hall(1.5);"
    )
    assert "random_bates" in _error("say random_bates(10001);")
    assert "random_poisson_binomial" in _error(
        "say random_poisson_binomial([]);"
    )
    assert "random_poisson_binomial" in _error(
        "say random_poisson_binomial([0.5, 1.5]);"
    )
    assert "random_poisson_binomial" in _error(
        "say random_poisson_binomial(0.5);"
    )


# 📌 抽出・並び替え
def test_random_segment_with_seed(capsys):
    out = _run(
        "seed(42); say random_segment([1, 2, 3, 4, 5]);",
        capsys,
    )

    assert out == "AURORA: [2]\n"


def test_random_drop_segment_with_seed(capsys):
    out = _run(
        "seed(42); say random_drop_segment([1, 2, 3, 4, 5]);",
        capsys,
    )

    assert out == "AURORA: [1, 3, 4, 5]\n"


def test_random_stride_with_seed(capsys):
    out = _run(
        "seed(42); say random_stride([1, 2, 3, 4, 5]);", capsys
    )

    assert out == "AURORA: [4]\n"


def test_random_reverse_ends_with_seed(capsys):
    out = _run(
        "seed(1);"
        "say random_reverse_prefix([1, 2, 3, 4, 5]);"
        "seed(1);"
        "say random_reverse_suffix([1, 2, 3, 4, 5]);",
        capsys,
    )

    assert out == (
        "AURORA: [5, 4, 3, 2, 1]\n"
        "AURORA: [5, 4, 3, 2, 1]\n"
    )


def test_extraction_empty_and_original_unchanged(capsys):
    out = _run(
        "seed(42); add items = [1, 2, 3];"
        "say random_segment([]);"
        "say random_drop_segment([]);"
        "say random_stride([]);"
        "say random_reverse_prefix([]);"
        "say random_reverse_suffix([]);"
        "say random_segment(items);"
        "say random_drop_segment(items);"
        "say random_stride(items);"
        "say random_reverse_prefix(items);"
        "say random_reverse_suffix(items);"
        "say items;",
        capsys,
    )

    assert out.endswith("AURORA: [1, 2, 3]\n")
    assert out.count("AURORA: []\n") == 5


def test_extraction_errors():
    assert "random_segment" in _error("say random_segment(1);")
    assert "random_drop_segment" in _error(
        'say random_drop_segment("abc");'
    )
    assert "random_stride" in _error("say random_stride(1);")
    assert "random_reverse_prefix" in _error(
        "say random_reverse_prefix(1);"
    )
    assert "random_reverse_suffix" in _error(
        "say random_reverse_suffix(1);"
    )


# 📌 共通（受け止め・引数の個数・対話モード・サンプル）
def test_errors_are_catchable(capsys):
    out = _run(
        "try { say random_chi(0); }"
        ' rescue problem { say "受け止めました"; }',
        capsys,
    )

    assert out == "AURORA: 受け止めました\n"


def test_argument_count_errors():
    assert "random_chi" in _error("say random_chi();")
    assert "random_log_logistic" in _error(
        "say random_log_logistic(2);"
    )
    assert "random_segment" in _error(
        "say random_segment([1], [2]);"
    )
    assert "random_stride" in _error("say random_stride();")


def test_repl_help_mentions_new_builtins(capsys, monkeypatch):
    inputs = iter([":help", ":quit"])
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": next(inputs)
    )

    run_repl()

    out = capsys.readouterr().out
    assert "random_chi" in out
    assert "random_poisson_binomial" in out
    assert "random_reverse_suffix" in out


def test_cli_runs_sampling_example():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            "examples/sampling.asl",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "確率がありません" in result.stdout
