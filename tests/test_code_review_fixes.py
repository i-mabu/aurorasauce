"""コード全体監査（#181）の回帰テスト。

巨大整数のあふれ、ファイル内容の戻り値、import の不正パス、
BOM 付きデータファイル、リンクの扱い、REPL の未完成入力、
CLI のエラー表示の切り分けを確認する。
"""

import importlib.util
import os
from pathlib import Path

import pytest

from asl.cli import main, run_repl
from asl.evaluator import Evaluator
from asl.lexer import Lexer
from asl.parser import Parser

_ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "check_lock", _ROOT / "scripts" / "check_lock.py"
)
assert _spec is not None and _spec.loader is not None
check_lock = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_lock)


def _run(source: str, capsys) -> str:
    program = Parser(Lexer(source).tokenize()).parse()
    Evaluator().evaluate(program)
    return capsys.readouterr().out


# 📌 巨大整数を渡した日付・乱数組み込みは日本語エラーになる
@pytest.mark.parametrize(
    "source",
    [
        "say date(100000000000000000000, 1, 1);",
        "say month_calendar(100000000000000000000, 1);",
        "say business_days_in_year(100000000000000000000);",
        "say random_lognormal(100000000000000000000, 1);",
    ],
)
def test_huge_integer_builtin_is_japanese_error(source, capsys):
    with pytest.raises(RuntimeError, match="大きすぎます"):
        _run(source, capsys)


# 📌 書き込み系の戻り値は書いた内容そのまま
def test_write_file_return_is_content(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    out = _run(
        'say write_file("memo.txt", "a\\b");'
        'say append_file("memo.txt", "c\\d");'
        'say write_lines("lines.txt", ["e\\f"]);'
        'say append_line("lines.txt", "g\\h");',
        capsys,
    )
    assert out == (
        "AURORA: a\\b\n"
        "AURORA: c\\d\n"
        'AURORA: ["e\\f"]\n'
        "AURORA: g\\h\n"
    )


# 📌 BOM 付きデータファイルは BOM を読み飛ばす
def test_read_file_skips_bom(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "memo.txt").write_bytes(b"\xef\xbb\xbf\xe5\x8d\xb5\n")
    out = _run(
        'say read_file("memo.txt"); say read_lines("memo.txt")[0];',
        capsys,
    )
    assert out == "AURORA: 卵\n\nAURORA: 卵\n"


# 📌 import のルート・カレント指定はトレースバックにならない
@pytest.mark.parametrize("path", ["/", ".", ".."])
def test_import_directory_is_japanese_error(path, capsys):
    with pytest.raises(RuntimeError, match="ディレクトリです"):
        _run(f'import "{path}";', capsys)


# 📌 フォルダへのリンクは file_size / copy_file の対象にしない
def test_symlink_to_folder_is_not_a_file(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "folder").mkdir()
    try:
        os.symlink(tmp_path / "folder", tmp_path / "link")
    except (OSError, NotImplementedError):
        pytest.skip("symlink を作れない環境")
    with pytest.raises(RuntimeError, match="フォルダです"):
        _run('say file_size("link");', capsys)
    with pytest.raises(RuntimeError, match="フォルダです"):
        _run('say copy_file("link", "copy.txt");', capsys)
    assert not (tmp_path / "copy.txt").exists()


# 📌 rename_file は移動先があると上書きしない
def test_rename_file_does_not_overwrite(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "b.txt").write_text("b", encoding="utf-8")
    with pytest.raises(RuntimeError, match="すでにあります"):
        _run('say rename_file("a.txt", "b.txt");', capsys)
    assert (tmp_path / "a.txt").read_text(encoding="utf-8") == "a"
    assert (tmp_path / "b.txt").read_text(encoding="utf-8") == "b"
    out = _run('say rename_file("a.txt", "c.txt");', capsys)
    assert out == "AURORA: c.txt\n"
    assert (tmp_path / "c.txt").read_text(encoding="utf-8") == "a"


# 📌 REPL の未完成入力は EOF で黙って捨てない
def test_repl_incomplete_input_at_eof_fails(capsys):
    lines = iter(["if true {", "say 1;"])

    def read_line(prompt: str) -> str:
        try:
            return next(lines)
        except StopIteration:
            raise EOFError from None

    assert run_repl(input_fn=read_line) == 1
    assert "途中で終わりました" in capsys.readouterr().err


# 📌 ask の入力デコード失敗をソースファイルの問題にしない
def test_cli_ask_decode_error_is_input_error(
    tmp_path, monkeypatch, capsys
):
    source = tmp_path / "ask.asl"
    source.write_text('add x = ask "名前は？";\nsay x;\n', encoding="utf-8")

    def broken_input(prompt: str = "") -> str:
        raise UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid")

    monkeypatch.setattr("builtins.input", broken_input)
    assert main(["run", str(source)]) == 1
    err = capsys.readouterr().err
    assert "入力の文字コード" in err
    assert "ファイルの文字コード" not in err


# 📌 ロック検査は PEP 440 の pre 版・~=・!=・==.* を正しく見る
def test_check_lock_pep440():
    assert check_lock.satisfies("2.0a1", ">=2.0") is False
    assert check_lock.satisfies("3.0", "~=2") is True
    assert check_lock.satisfies("3.0", "~=2.2") is False
    assert check_lock.satisfies("2.2", "~=2.2") is True
    assert check_lock.satisfies("1.5", "!=1.5") is False
    assert check_lock.satisfies("1.5.1", "==1.*") is True
    assert check_lock.satisfies("2.0", "==1.*") is False
    locked, problems = check_lock.parse_lock(
        'colorama==0.4.6; sys_platform == "win32"  # Windows 専用\n'
    )
    assert problems == []
    assert locked == {"colorama": "0.4.6"}


# 📌 :help に全組み込み命令の名前が載っている
def test_help_mentions_every_builtin():
    from asl.evaluator import _BUILTIN_ARITY

    help_source = (_ROOT / "src" / "asl" / "cli.py").read_text(
        encoding="utf-8"
    )
    assert [name for name in _BUILTIN_ARITY if name not in help_source] == []


# 📌 import が途中で失敗したら定義を戻し、直して再取り込みできる
def test_failed_import_can_be_retried(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    target = tmp_path / "part.asl"
    target.write_text("add x = 1;\nsay missing;\n", encoding="utf-8")
    evaluator = Evaluator()

    def run(source: str) -> None:
        evaluator.evaluate(Parser(Lexer(source).tokenize()).parse())

    with pytest.raises(RuntimeError, match="missing"):
        run('import "part.asl";')
    target.write_text("add x = 1;\nsay x;\n", encoding="utf-8")
    run('import "part.asl";')
    assert capsys.readouterr().out == "AURORA: 1\n"


# 📌 添字代入の右辺がリストを縮めても日本語エラーで受け止められる
def test_index_assign_after_shrink_is_japanese_error(capsys):
    out = _run(
        "add xs = [1, 2];"
        "recipe shrink() { pop(xs); pop(xs); serve 99; }"
        "try { xs[1] = shrink(); } rescue e { say e; }",
        capsys,
    )
    assert "添字 1 は範囲外です" in out


# 📌 4300 桁を超える整数の表示は日本語エラーになる
def test_huge_integer_display_is_japanese_error(capsys):
    out = _run(
        "add x = 999999999;"
        "repeat 9 { x = x * x; }"
        "try { say x; } rescue e { say e; }"
        "add xs = [1];"
        "try { say xs[x]; } rescue e { say e; }",
        capsys,
    )
    assert "桁数が大きすぎて表示できません" in out
    assert "大きすぎる数" in out


# 📌 平坦な式は項数が多くても計算できる
def test_flat_expression_many_terms(capsys):
    source = "say " + " + ".join(["1"] * 2000) + ";"
    assert _run(source, capsys) == "AURORA: 2000\n"


# 📌 閉じられていない文字列は開いた行を指す
def test_unterminated_string_reports_opening_line():
    with pytest.raises(SyntaxError, match="line 2: unterminated string"):
        Lexer('say 1;\nsay "abc\ndef').tokenize()


# 📌 U+2028 は行区切りとして扱う
def test_line_separator_ends_comment(capsys):
    assert _run("# comment\u2028say 1;", capsys) == "AURORA: 1\n"


# 📌 再宣言・未定義代入は右辺を評価する前に弾く
def test_redeclare_does_not_consume_input(capsys):
    answers = iter(["first"])
    program = Parser(
        Lexer(
            "add x = 1;"
            'try { add x = ask "q?"; } rescue e { say e; }'
            'say ask "q2?";'
        ).tokenize()
    ).parse()
    Evaluator(input_fn=lambda prompt: next(answers)).evaluate(program)
    out = capsys.readouterr().out
    assert "すでに定義されています" in out
    assert "AURORA: first" in out


# 📌 import 先から本体レシピを呼んでもファイル名が化けない
def test_import_calling_main_recipe_error_attribution(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "sub.asl").write_text("say helper();\n", encoding="utf-8")
    (tmp_path / "main.asl").write_text(
        "recipe helper() {\n"
        "  serve 1 / 0;\n"
        "}\n"
        'import "sub.asl";\n',
        encoding="utf-8",
    )
    assert main(["run", "main.asl"]) == 1
    err = capsys.readouterr().err
    assert "sub.asl:2" not in err
    assert "line 2:" in err


# 📌 REPL では else を次の行に書ける
def test_repl_else_on_next_line(capsys):
    lines = iter(
        ["if false { say 1; }", "else { say 2; }", ":quit"]
    )
    assert run_repl(input_fn=lambda prompt: next(lines)) == 0
    assert "AURORA: 2" in capsys.readouterr().out


# 📌 巨大な面数のサイコロでも止まらない
def test_roll_dice_huge_sides(capsys):
    out = _run(
        "seed(1); say roll_dice(1, power(2, 64) + 1)[0] > 0;", capsys
    )
    assert out == "AURORA: true\n"


# 📌 1000 年未満の日時も往復できる
def test_datetime_before_year_1000_round_trips(capsys):
    out = _run(
        "say datetime(1, 1, 1, 0, 0, 0);"
        "say add_days(datetime(1, 1, 1, 0, 0, 0), 1);"
        "say is_valid_datetime(datetime(999, 12, 31, 23, 59, 59));",
        capsys,
    )
    assert out == (
        "AURORA: 0001-01-01 00:00:00\n"
        "AURORA: 0001-01-02 00:00:00\n"
        "AURORA: true\n"
    )


# 📌 type_of は None を辞書と答えない
def test_type_of_none(capsys):
    out = _run(
        "say type_of(prev_prime(2)); say is_dict(prev_prime(2));"
        "say is_integer(power(10, 5000));",
        capsys,
    )
    assert out == "AURORA: なし\nAURORA: false\nAURORA: true\n"


# 📌 巨大整数の組み込みは日本語エラーで受け止められる
@pytest.mark.parametrize(
    "source",
    [
        "try { say digit_count(power(10, 5000)); }"
        " rescue e { say e; }",
        "try { say duration_text(power(10, 5000)); }"
        " rescue e { say e; }",
        "seed(1); try { say random_lognormal(2024, 2); }"
        " rescue e { say e; }",
        "try { say wait(power(10, 5000)); } rescue e { say e; }",
    ],
)
def test_huge_integer_builtin_rescuable(source, capsys):
    out = _run(source, capsys)
    assert "AURORA: line 1:" in out
