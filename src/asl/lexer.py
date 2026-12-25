# ✂️ 字句解析（Lexer）
# ソース文字列を先頭から走査し、トークンの列に変換する。
# 空白とコメント（# から行末まで）は読み飛ばし、改行で
# 行番号を進める。扱えない文字や閉じられていない文字列は
# 行番号付きの SyntaxError にする。

from .tokens import Token, TokenType

# 🔢 数値リテラルに使えるのは ASCII の数字だけ。str.isdigit() は
# 上付き数字（'²' など）まで数字と判定するが、それらは int() /
# float() で変換できず後段で落ちるため、ここで切り分ける。
_ASCII_DIGITS = frozenset("0123456789")

# 💡 1 文字で確定する記号。
_SINGLE = {
    ";": TokenType.SEMICOLON,
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.STAR,
    "/": TokenType.SLASH,
    "%": TokenType.PERCENT,
    "=": TokenType.ASSIGN,
    "<": TokenType.LT,
    ">": TokenType.GT,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    "{": TokenType.LBRACE,
    "}": TokenType.RBRACE,
    "[": TokenType.LBRACKET,
    "]": TokenType.RBRACKET,
    ",": TokenType.COMMA,
    ":": TokenType.COLON,
}

# 🔐 2 文字で 1 トークンになる比較演算子。
_DOUBLE = {
    "==": TokenType.EQ,
    "!=": TokenType.NEQ,
    "<=": TokenType.LTE,
    ">=": TokenType.GTE,
}

# 💡 予約語。ここに無い単語はすべて識別子（変数名）として扱う。
_KEYWORDS = {
    "say": TokenType.SAY,
    "add": TokenType.ADD,
    "if": TokenType.IF,
    "else": TokenType.ELSE,
    "repeat": TokenType.REPEAT,
    "recipe": TokenType.RECIPE,
    "serve": TokenType.SERVE,
    "ask": TokenType.ASK,
    "try": TokenType.TRY,
    "rescue": TokenType.RESCUE,
    "while": TokenType.WHILE,
    "break": TokenType.BREAK,
    "continue": TokenType.CONTINUE,
    "import": TokenType.IMPORT,
    "true": TokenType.TRUE,
    "false": TokenType.FALSE,
}


class Lexer:
    def __init__(self, source: str):
        # ✂️ Windows のメモ帳などが付ける BOM（\ufeff）は
        # 先頭にある場合だけ読み飛ばす（途中の BOM はエラー）。
        self.source = source.removeprefix("\ufeff")
        self.pos = 0
        self.line = 1

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []

        while self.pos < len(self.source):
            char = self.source[self.pos]

            if char.isspace():
                if char in "\n\u2028\u2029\u0085":
                    self.line += 1
                self.pos += 1
                continue

            if char == "#":
                self._skip_to_line_end()
                continue

            if char in "<>=!":
                # 💡 2 文字演算子を先に試し、無ければ 1 文字として読む。
                # '!' は単独では使えないのでエラーにする。
                pair = self.source[self.pos : self.pos + 2]
                if pair in _DOUBLE:
                    tokens.append(Token(_DOUBLE[pair], pair, self.line))
                    self.pos += 2
                    continue
                if char in _SINGLE:
                    tokens.append(Token(_SINGLE[char], char, self.line))
                    self.pos += 1
                    continue
                raise SyntaxError(
                    f"line {self.line}: 使えない文字 '{char}' があります"
                )

            if char in _SINGLE:
                tokens.append(Token(_SINGLE[char], char, self.line))
                self.pos += 1
                continue

            if char == '"':
                tokens.append(self._read_string())
                continue

            if char in _ASCII_DIGITS:
                tokens.append(self._read_number())
                continue

            if char.isalpha() or char == "_":
                word = self._read_word()
                tokens.append(
                    Token(_KEYWORDS.get(word, TokenType.IDENT), word, self.line)
                )
                continue

            raise SyntaxError(
                f"line {self.line}: 使えない文字 '{char}' があります"
            )

        tokens.append(Token(TokenType.EOF, "", self.line))
        return tokens

    def _skip_to_line_end(self) -> None:
        # 🔧 改行そのものは消費しない（行番号の加算を空白処理に任せる）。
        while (
            self.pos < len(self.source)
            and self.source[self.pos] not in "\n\u2028\u2029\u0085"
        ):
            self.pos += 1

    def _read_word(self) -> str:
        start = self.pos
        while self.pos < len(self.source):
            char = self.source[self.pos]
            if not (char.isalnum() or char == "_"):
                break
            self.pos += 1
        return self.source[start : self.pos]

    def _read_number(self) -> Token:
        start = self.pos
        while (
            self.pos < len(self.source)
            and self.source[self.pos] in _ASCII_DIGITS
        ):
            self.pos += 1

        # 💡 小数部は「.」の直後に数字が続くときだけ取り込む。
        if (
            self.pos + 1 < len(self.source)
            and self.source[self.pos] == "."
            and self.source[self.pos + 1] in _ASCII_DIGITS
        ):
            self.pos += 1
            while (
                self.pos < len(self.source)
                and self.source[self.pos] in _ASCII_DIGITS
            ):
                self.pos += 1

        return Token(TokenType.NUMBER, self.source[start : self.pos], self.line)

    def _read_string(self) -> Token:
        start_line = self.line
        self.pos += 1  # 開く引用符を読み飛ばす
        start = self.pos

        while self.pos < len(self.source):
            char = self.source[self.pos]
            if char == '"':
                text = self.source[start : self.pos]
                self.pos += 1
                return Token(TokenType.STRING, text, start_line)
            if char in "\n\u2028\u2029\u0085":
                self.line += 1
            self.pos += 1

        raise SyntaxError(f"line {start_line}: unterminated string")
