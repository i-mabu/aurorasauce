import pytest

from asl.lexer import Lexer
from asl.tokens import TokenType


def _types(source: str) -> list[TokenType]:
    return [token.type for token in Lexer(source).tokenize()]


def test_say_statement_tokens():
    tokens = Lexer('say "Hello";').tokenize()

    assert [token.type for token in tokens] == [
        TokenType.SAY,
        TokenType.STRING,
        TokenType.SEMICOLON,
        TokenType.EOF,
    ]
    assert tokens[1].lexeme == "Hello"


def test_comments_are_ignored():
    assert Lexer('# comment\nsay "Hello";').tokenize()[0].type is TokenType.SAY


def test_comment_at_end_of_file_without_newline():
    assert _types('say "a"; # trailing')[-1] is TokenType.EOF


def test_add_statement_tokens():
    tokens = Lexer("add sugar = 100;").tokenize()

    assert [token.type for token in tokens] == [
        TokenType.ADD,
        TokenType.IDENT,
        TokenType.ASSIGN,
        TokenType.NUMBER,
        TokenType.SEMICOLON,
        TokenType.EOF,
    ]
    assert tokens[1].lexeme == "sugar"
    assert tokens[3].lexeme == "100"


def test_float_number_lexeme():
    tokens = Lexer("add sugar = 2.5;").tokenize()

    assert tokens[3].type is TokenType.NUMBER
    assert tokens[3].lexeme == "2.5"


def test_trailing_dot_is_not_part_of_number():
    # 💡 「1.」のドットは小数部に取り込まれない（直後に数字が必要）。
    # 数値の後の単独の「.」は使えない文字としてエラーになる。
    with pytest.raises(SyntaxError, match="使えない文字 '.'"):
        Lexer("say 1.;").tokenize()


def test_operators_and_parens_tokens():
    assert _types("say (1 + 2) * 3 - 4 / 2;") == [
        TokenType.SAY,
        TokenType.LPAREN,
        TokenType.NUMBER,
        TokenType.PLUS,
        TokenType.NUMBER,
        TokenType.RPAREN,
        TokenType.STAR,
        TokenType.NUMBER,
        TokenType.MINUS,
        TokenType.NUMBER,
        TokenType.SLASH,
        TokenType.NUMBER,
        TokenType.SEMICOLON,
        TokenType.EOF,
    ]


def test_unknown_word_becomes_identifier():
    tokens = Lexer("foo;").tokenize()

    assert tokens[0].type is TokenType.IDENT
    assert tokens[0].lexeme == "foo"


def test_keyword_prefix_word_is_identifier():
    tokens = Lexer("saying;").tokenize()

    assert tokens[0].type is TokenType.IDENT
    assert tokens[0].lexeme == "saying"


def test_if_statement_tokens():
    source = 'if sugar > 50 { say "甘い！"; } else { say "ちょうどいい"; }'

    assert _types(source) == [
        TokenType.IF,
        TokenType.IDENT,
        TokenType.GT,
        TokenType.NUMBER,
        TokenType.LBRACE,
        TokenType.SAY,
        TokenType.STRING,
        TokenType.SEMICOLON,
        TokenType.RBRACE,
        TokenType.ELSE,
        TokenType.LBRACE,
        TokenType.SAY,
        TokenType.STRING,
        TokenType.SEMICOLON,
        TokenType.RBRACE,
        TokenType.EOF,
    ]


def test_comparison_operator_tokens():
    types = _types("say a == b; say a != b; say a <= b; say a >= b;")

    assert TokenType.EQ in types
    assert TokenType.NEQ in types
    assert TokenType.LTE in types
    assert TokenType.GTE in types


def test_bool_literal_tokens():
    tokens = Lexer("say true; say false;").tokenize()

    assert tokens[1].type is TokenType.TRUE
    assert tokens[4].type is TokenType.FALSE


def test_repeat_statement_tokens():
    assert _types('repeat 3 { say "かき混ぜる"; }') == [
        TokenType.REPEAT,
        TokenType.NUMBER,
        TokenType.LBRACE,
        TokenType.SAY,
        TokenType.STRING,
        TokenType.SEMICOLON,
        TokenType.RBRACE,
        TokenType.EOF,
    ]


def test_line_numbers_advance_with_newlines():
    tokens = Lexer('say "a";\n\nsay "b";').tokenize()

    assert tokens[3].line == 3


def test_lone_exclamation_is_rejected():
    with pytest.raises(SyntaxError, match="使えない文字 '!'"):
        Lexer("say !true;").tokenize()


def test_invalid_character_is_rejected():
    with pytest.raises(SyntaxError, match="使えない文字 '@'"):
        Lexer("say @;").tokenize()


def test_unterminated_string_is_rejected():
    with pytest.raises(SyntaxError, match="unterminated string"):
        Lexer('say "Hello').tokenize()


def test_unterminated_string_reports_opening_line():
    # 📌 複数行にまたがっても、開いた引用符の行を指す。
    with pytest.raises(SyntaxError, match="line 1"):
        Lexer('say "Hello\nWorld').tokenize()


def test_non_ascii_digit_is_rejected():
    # 📌 '²' は str.isdigit() が真でも int() で変換できない。
    # 数値として拾わず「使えない文字」で弾くのが字句解析の責務。
    with pytest.raises(SyntaxError, match="使えない文字"):
        Lexer("say ²;").tokenize()
