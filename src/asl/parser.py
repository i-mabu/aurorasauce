# ==========================================
# 🌳 構文解析（Parser）
# ==========================================
# トークン列を再帰下降で読み、AST の文の列に変換する。
# 式は優先順位の階層ごとにメソッドを分けている：
#   比較（== != < <= > >=）→ 加減 → 乗除 → 因子（リテラル・変数・括弧・単項マイナス）
# どれも左結合。構文の誤りは行番号付きの日本語 SyntaxError にする。

import math

from .ast import (
    AddStatement,
    AssignStatement,
    BinaryExpr,
    BoolLiteral,
    Identifier,
    IfStatement,
    NumberLiteral,
    RepeatStatement,
    SayStatement,
    StringLiteral,
)
from .tokens import Token, TokenType

_COMPARISON_TYPES = frozenset(
    {
        TokenType.EQ,
        TokenType.NEQ,
        TokenType.LT,
        TokenType.LTE,
        TokenType.GT,
        TokenType.GTE,
    }
)


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.index = 0

    def parse(self) -> list[object]:
        program: list[object] = []
        while not self._at(TokenType.EOF):
            program.append(self._statement())
        return program

    # ---------- 文 ----------
    def _statement(self) -> object:
        if self._at(TokenType.SAY):
            return self._say()
        if self._at(TokenType.ADD):
            return self._add()
        if self._at(TokenType.IDENT):
            return self._assign()
        if self._at(TokenType.IF):
            return self._if()
        if self._at(TokenType.REPEAT):
            return self._repeat()

        token = self.tokens[self.index]
        raise SyntaxError(
            f"line {token.line}: 文は say / add / 代入 / if / repeat から始めてください"
        )

    def _say(self) -> SayStatement:
        self._expect(TokenType.SAY, "say の後に式が必要です")
        value = self._expression()
        self._expect(TokenType.SEMICOLON, "';' が必要です")
        return SayStatement(value)

    def _add(self) -> AddStatement:
        keyword = self._expect(TokenType.ADD, "add の後に変数名が必要です")
        name = self._expect(TokenType.IDENT, "add の後に変数名が必要です")
        self._expect(TokenType.ASSIGN, "変数名の後に '=' が必要です")
        value = self._expression()
        self._expect(TokenType.SEMICOLON, "';' が必要です")
        return AddStatement(name.lexeme, value, keyword.line)

    def _assign(self) -> AssignStatement:
        name = self._expect(TokenType.IDENT, "代入には変数名が必要です")
        self._expect(TokenType.ASSIGN, "変数名の後に '=' が必要です")
        value = self._expression()
        self._expect(TokenType.SEMICOLON, "';' が必要です")
        return AssignStatement(name.lexeme, value, name.line)

    def _if(self) -> IfStatement:
        keyword = self._expect(TokenType.IF, "if の後に条件が必要です")
        condition = self._expression()
        self._expect(TokenType.LBRACE, "条件の後に '{' が必要です")
        then_branch = self._block()
        else_branch = None
        if self._at(TokenType.ELSE):
            self._take()
            self._expect(TokenType.LBRACE, "else の後に '{' が必要です")
            else_branch = self._block()
        return IfStatement(condition, then_branch, else_branch, keyword.line)

    def _repeat(self) -> RepeatStatement:
        keyword = self._expect(TokenType.REPEAT, "repeat の後に回数が必要です")
        count = self._expression()
        self._expect(TokenType.LBRACE, "回数の後に '{' が必要です")
        body = self._block()
        return RepeatStatement(count, body, keyword.line)

    def _block(self) -> list[object]:
        statements: list[object] = []
        while not self._at(TokenType.RBRACE):
            if self._at(TokenType.EOF):
                token = self.tokens[self.index]
                raise SyntaxError(f"line {token.line}: '}}' が必要です")
            statements.append(self._statement())
        self._expect(TokenType.RBRACE, "'}' が必要です")
        return statements

    # ---------- 式 ----------
    def _expression(self) -> object:
        return self._comparison()

    def _comparison(self) -> object:
        node = self._additive()
        while self.tokens[self.index].type in _COMPARISON_TYPES:
            operator = self._take()
            right = self._additive()
            node = BinaryExpr(node, operator.lexeme, right, operator.line)
        return node

    def _additive(self) -> object:
        node = self._multiplicative()
        while self._at(TokenType.PLUS) or self._at(TokenType.MINUS):
            operator = self._take()
            right = self._multiplicative()
            node = BinaryExpr(node, operator.lexeme, right, operator.line)
        return node

    def _multiplicative(self) -> object:
        node = self._factor()
        while self._at(TokenType.STAR) or self._at(TokenType.SLASH):
            operator = self._take()
            right = self._factor()
            node = BinaryExpr(node, operator.lexeme, right, operator.line)
        return node

    def _factor(self) -> object:
        if self._at(TokenType.MINUS):
            operator = self._take()
            # 📌 単項マイナスは専用ノードを作らず「0 - 式」に展開する。
            operand = self._factor()
            return BinaryExpr(NumberLiteral(0), "-", operand, operator.line)

        if self._at(TokenType.NUMBER):
            token = self._take()
            return NumberLiteral(self._number_value(token))

        if self._at(TokenType.STRING):
            return StringLiteral(self._take().lexeme)

        if self._at(TokenType.TRUE):
            self._take()
            return BoolLiteral(True)

        if self._at(TokenType.FALSE):
            self._take()
            return BoolLiteral(False)

        if self._at(TokenType.IDENT):
            token = self._take()
            return Identifier(token.lexeme, token.line)

        if self._at(TokenType.LPAREN):
            self._take()
            inner = self._expression()
            self._expect(TokenType.RPAREN, "')' が必要です")
            return inner

        token = self.tokens[self.index]
        raise SyntaxError(f"line {token.line}: 式が必要です")

    @staticmethod
    def _number_value(token: Token) -> int | float:
        try:
            value: int | float = (
                float(token.lexeme) if "." in token.lexeme else int(token.lexeme)
            )
        except ValueError:
            # 🔢 Python の変換上限を超える桁数のリテラルなど。
            raise SyntaxError(
                f"line {token.line}: 数値が大きすぎます"
            ) from None
        if isinstance(value, float) and not math.isfinite(value):
            # 🔢 巨大な小数リテラルが無言で inf にならないように。
            raise SyntaxError(f"line {token.line}: 数値が大きすぎます")
        return value

    # ---------- トークン操作 ----------
    def _expect(self, token_type: TokenType, message: str) -> Token:
        if self._at(token_type):
            return self._take()
        token = self.tokens[self.index]
        raise SyntaxError(f"line {token.line}: {message}")

    def _take(self) -> Token:
        token = self.tokens[self.index]
        self.index += 1
        return token

    def _at(self, token_type: TokenType) -> bool:
        return self.tokens[self.index].type is token_type
