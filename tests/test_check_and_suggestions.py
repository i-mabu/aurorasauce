"""🔍 asl check と「もしかして」候補のテスト。"""

from pathlib import Path

import pytest

from asl.cli import main
from asl.evaluator import AslRuntimeError, Evaluator
from asl.lexer import Lexer
from asl.parser import Parser


def _run(source: str) -> None:
    Evaluator().evaluate(Parser(Lexer(source).tokenize()).parse())


def _write(tmp_path: Path, name: str, source: str) -> str:
    target = tmp_path / name
    target.write_text(source, encoding="utf-8")
    return str(target)


def test_check_accepts_valid_file_without_running_it(tmp_path, capsys):
    path = _write(tmp_path, "ok.asl", 'say "実行されない";\n')

    assert main(["check", path]) == 0

    captured = capsys.readouterr()
    assert "実行されない" not in captured.out
    assert path in captured.out
    assert captured.err == ""


def test_check_reports_every_failure(tmp_path, capsys):
    good = _write(tmp_path, "good.asl", 'say "ok";\n')
    bad = _write(tmp_path, "bad.asl", 'say "閉じていない;\n')
    missing = str(tmp_path / "missing.asl")

    assert main(["check", bad, good, missing]) == 1

    captured = capsys.readouterr()
    assert good in captured.out
    assert bad in captured.err
    assert "構文エラー" in captured.err
    assert "ファイルが見つかりません" in captured.err
    assert "Traceback" not in captured.err


def test_undefined_variable_suggests_close_name():
    with pytest.raises(AslRuntimeError) as caught:
        _run("add sugar = 1;\nsay sugarr;\n")

    assert "変数 'sugarr' は定義されていません" in str(caught.value)
    assert "もしかして 'sugar' ですか" in str(caught.value)


def test_undefined_recipe_suggests_close_builtin():
    with pytest.raises(AslRuntimeError) as caught:
        _run('say upperr("a");\n')

    assert "レシピ 'upperr' は定義されていません" in str(caught.value)
    assert "もしかして 'upper' ですか" in str(caught.value)


def test_undefined_name_without_close_match_keeps_plain_message():
    with pytest.raises(AslRuntimeError) as caught:
        _run("say missing;\n")

    assert str(caught.value) == "line 1: 変数 'missing' は定義されていません"
