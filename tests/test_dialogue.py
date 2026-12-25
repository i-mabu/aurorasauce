"""Phase 3「対話」（ask と asl repl）のテスト。

ask は入力関数を差し込んで固定入力で検証し、repl は行の列を
流し込んで表示・継続・終了を確認する。実プロセスでの E2E は
tests/test_cli_e2e.py を参照。
"""

import pytest

from asl.ast import AskExpr, ExprStatement, StringLiteral
from asl.cli import _is_incomplete, main, run_repl
from asl.evaluator import Evaluator, InputEndedError
from asl.lexer import Lexer
from asl.parser import Parser
from asl.tokens import TokenType


def _parse(source: str, **kwargs):
    return Parser(Lexer(source).tokenize(), **kwargs).parse()


def _run(source: str, answers: list[str]) -> list[str]:
    prompts: list[str] = []
    remaining = iter(answers)

    def _input(prompt: str) -> str:
        prompts.append(prompt)
        try:
            return next(remaining)
        except StopIteration:
            raise EOFError from None

    Evaluator(input_fn=_input).evaluate(_parse(source))
    return prompts


def _repl(lines: list[str]) -> int:
    remaining = iter(lines)

    def _input(prompt: str) -> str:
        print(prompt, end="")
        try:
            return next(remaining)
        except StopIteration:
            raise EOFError from None

    return run_repl(input_fn=_input)


# 📌 ask の字句・構文
def test_ask_is_a_keyword():
    tokens = Lexer('ask "名前は？"').tokenize()

    assert tokens[0].type is TokenType.ASK


def test_ask_parses_as_expression():
    (statement,) = _parse('add name = ask "名前は？";')

    assert statement.expression == AskExpr(StringLiteral("名前は？"), 1)


def test_ask_prompt_is_a_factor():
    # 💬 質問は因子なので、後ろの + は ask の結果への結合になる。
    (statement,) = _parse('say ask "名前は？" + "さん";')

    assert statement.expression.left == AskExpr(StringLiteral("名前は？"), 1)


def test_ask_without_prompt_is_syntax_error():
    with pytest.raises(SyntaxError, match="ask の後に質問が必要です"):
        _parse("add name = ask;")


def test_ask_name_cannot_be_a_variable():
    with pytest.raises(SyntaxError):
        _parse("add ask = 1;")


# 📌 ask の評価
def test_ask_returns_input_as_string(capsys):
    prompts = _run(
        'add name = ask "名前は？";\nsay "こんにちは、" + name;',
        ["まぶ"],
    )

    assert prompts == ["名前は？"]
    assert capsys.readouterr().out == "AURORA: こんにちは、まぶ\n"


def test_ask_keeps_input_verbatim(capsys):
    _run('say ask "入力: ";', ["  100  "])

    assert capsys.readouterr().out == "AURORA:   100  \n"


def test_ask_prompt_can_be_a_variable(capsys):
    prompts = _run('add q = "好きな色は？";\nsay ask q;', ["赤"])

    assert prompts == ["好きな色は？"]
    assert capsys.readouterr().out == "AURORA: 赤\n"


def test_ask_prompt_can_be_parenthesized_expression(capsys):
    prompts = _run('say ask ("名前" + "は？");', ["まぶ"])

    assert prompts == ["名前は？"]


def test_ask_inside_recipe(capsys):
    _run(
        'recipe greet() { add name = ask "名前は？";'
        ' serve "こんにちは、" + name; }\nsay greet();',
        ["まぶ"],
    )

    assert capsys.readouterr().out == "AURORA: こんにちは、まぶ\n"


def test_ask_at_eof_is_japanese_runtime_error():
    with pytest.raises(InputEndedError, match="line 1: 入力が終わりました"):
        _run('add name = ask "名前は？";', [])


def test_ask_eof_is_a_runtime_error_for_the_cli(tmp_path, capsys, monkeypatch):
    path = tmp_path / "chat.asl"
    path.write_text('add name = ask "名前は？";\n', encoding="utf-8")

    def _eof(prompt: str) -> str:
        raise EOFError

    monkeypatch.setattr("builtins.input", _eof)
    assert main(["run", str(path)]) == 1

    captured = capsys.readouterr()
    assert "実行エラー" in captured.err
    assert "入力が終わりました" in captured.err
    assert "Traceback" not in captured.err


def test_cli_run_with_ask_input(tmp_path, capsys, monkeypatch):
    path = tmp_path / "chat.asl"
    path.write_text(
        'add name = ask "名前は？";\nsay "こんにちは、" + name;\n',
        encoding="utf-8",
    )
    monkeypatch.setattr("builtins.input", lambda prompt: "まぶ")

    assert main(["run", str(path)]) == 0
    assert capsys.readouterr().out == "AURORA: こんにちは、まぶ\n"


# 📌 対話モードの構文（式文と ';' の省略）
def test_expression_statement_only_in_repl_mode():
    (statement,) = _parse("1 + 2", expression_statements=True)
    assert isinstance(statement, ExprStatement)

    with pytest.raises(SyntaxError):
        _parse("1 + 2;")


def test_semicolon_can_be_omitted_at_end_in_repl_mode():
    _parse('say "こんにちは"', expression_statements=True)
    _parse("add x = 1", expression_statements=True)

    with pytest.raises(SyntaxError, match="';' が必要です"):
        _parse('say "こんにちは" say "またね"', expression_statements=True)


# 📌 入力の継続判定
@pytest.mark.parametrize(
    "source",
    [
        "if true {",
        "repeat 3 { say 1;",
        "recipe f(n) {",
        "say (1 +",
        "add x =",
        "if true { say 1; } else",
        'say "閉じていない',
        "say 1 +",
    ],
)
def test_incomplete_input_continues(source: str):
    assert _is_incomplete(source)


@pytest.mark.parametrize(
    "source",
    ['say "こんにちは";', "add x = 1", "if true { say 1; } else { say 2; }", "}", ""],
)
def test_complete_input_runs(source: str):
    assert not _is_incomplete(source)


# 📌 repl の実行
def test_repl_quit(capsys):
    assert _repl([":quit"]) == 0

    out = capsys.readouterr().out
    assert "対話モード" in out
    assert "asl> " in out


def test_repl_eof_ends_session(capsys):
    assert _repl([]) == 0
    assert "対話モード" in capsys.readouterr().out


def test_repl_keeps_variables_and_recipes(capsys):
    assert (
        _repl(
            [
                "add x = 40",
                "recipe double(n) {",
                "  serve n * 2;",
                "}",
                "double(x) + 2",
                ":quit",
            ]
        )
        == 0
    )

    assert "82\n" in capsys.readouterr().out


def test_repl_echoes_expression_and_call_result(capsys):
    _repl(
        [
            "1 + 2",
            "recipe greet() { say \"hi\"; }",
            "greet()",
            "recipe double(n) { serve n * 2; }",
            "double(21)",
            '"文字列"',
            "true",
            ":quit",
        ]
    )

    out = capsys.readouterr().out
    assert "3\n" in out
    assert "AURORA: hi\n" in out
    assert "42\n" in out
    assert "文字列\n" in out
    assert "true\n" in out


def test_repl_multiline_block_and_else(capsys):
    _repl(
        [
            "add sugar = 100",
            "if sugar > 50 {",
            '  say "甘い！";',
            "} else {",
            '  say "ちょうどいい";',
            "}",
            "repeat 2 {",
            '  say "かき混ぜる";',
            "}",
            ":quit",
        ]
    )

    out = capsys.readouterr().out
    assert out.count("AURORA: 甘い！") == 1
    assert "ちょうどいい" not in out
    assert out.count("AURORA: かき混ぜる") == 2
    assert "...> " in out


def test_repl_continues_after_errors(capsys):
    assert _repl(["say missing;", 'say "まだ動く";', "1 +", "2", ":quit"]) == 0

    captured = capsys.readouterr()
    assert "実行エラー" in captured.err
    assert "AURORA: まだ動く" in captured.out
    assert "3\n" in captured.out


def test_repl_syntax_error_does_not_end_session(capsys):
    _repl(['say "閉じていない', '文字列";', "say ;", 'say "ok";', ":quit"])

    captured = capsys.readouterr()
    assert "構文エラー" in captured.err
    assert "AURORA: ok" in captured.out


def test_repl_ask_and_eof_inside_ask(capsys):
    assert _repl(['add name = ask "名前は？ "', "まぶ", "name", ":quit"]) == 0
    assert "まぶ\n" in capsys.readouterr().out

    # 💬 ask の途中で入力が尽きたらセッションも終わる。
    assert _repl(['add name = ask "名前は？ "']) == 0
    assert "入力が終わりました" in capsys.readouterr().err


def test_repl_help_and_unknown_command(capsys):
    _repl([":help", ":foo", "", ":quit"])

    captured = capsys.readouterr()
    assert ":quit で終了します" in captured.out
    assert "知らないコマンドです: :foo" in captured.err


def test_repl_keyboard_interrupt(capsys):
    calls = iter(["if true {", KeyboardInterrupt, KeyboardInterrupt])

    def _input(prompt: str) -> str:
        item = next(calls)
        if isinstance(item, type):
            raise item
        return item

    # 💬 入力途中の Ctrl-C は破棄して継続、空の状態では終了。
    assert run_repl(input_fn=_input) == 0


def test_repl_keyboard_interrupt_during_execution(capsys, monkeypatch):
    def _boom(self, statements):
        raise KeyboardInterrupt

    monkeypatch.setattr(Evaluator, "evaluate", _boom)
    assert _repl(['say "hi";', ":quit"]) == 0
    assert "中断しました" in capsys.readouterr().err


def test_main_repl_command(monkeypatch, capsys):
    answers = iter(['say "こんにちは";', ":quit"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    assert main(["repl"]) == 0
    assert "AURORA: こんにちは" in capsys.readouterr().out


def test_ask_non_string_answer_is_stringified(capsys):
    Evaluator(input_fn=lambda prompt: 100).evaluate(
        _parse('say ask "数: ";')
    )

    assert capsys.readouterr().out == "AURORA: 100\n"


def test_repl_recursion_error_does_not_end_session(capsys, monkeypatch):
    def _boom(self, statements):
        raise RecursionError

    monkeypatch.setattr(Evaluator, "evaluate", _boom)
    assert _repl(['say "hi";', ":quit"]) == 0
    assert "入れ子が深すぎます" in capsys.readouterr().err


def test_cli_run_keyboard_interrupt(tmp_path, capsys, monkeypatch):
    path = tmp_path / "chat.asl"
    path.write_text('say ask "名前は？";\n', encoding="utf-8")

    def _interrupt(prompt: str) -> str:
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", _interrupt)
    assert main(["run", str(path)]) == 1
    assert "中断しました" in capsys.readouterr().err
