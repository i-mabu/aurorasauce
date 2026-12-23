# 🔤 トークン定義
# 字句解析器がソースを読み取り、Parser が扱う最小単位に切り分けた
# 結果がトークン。このファイルはトークンの種類と、その値を保持する
# 不変のデータクラスを定義する。

from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    # 💡 キーワード
    SAY = auto()
    ADD = auto()
    IF = auto()
    ELSE = auto()
    REPEAT = auto()
    RECIPE = auto()
    SERVE = auto()
    ASK = auto()
    TRY = auto()
    RESCUE = auto()
    WHILE = auto()
    BREAK = auto()
    CONTINUE = auto()
    IMPORT = auto()
    TRUE = auto()
    FALSE = auto()
    # 💡 リテラルと名前
    STRING = auto()
    NUMBER = auto()
    IDENT = auto()
    # 💡 算術演算子
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    PERCENT = auto()
    # 💡 代入と比較
    ASSIGN = auto()
    EQ = auto()
    NEQ = auto()
    LT = auto()
    LTE = auto()
    GT = auto()
    GTE = auto()
    # 💡 記号
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    COMMA = auto()
    COLON = auto()
    SEMICOLON = auto()
    # 💡 入力の終わり
    EOF = auto()


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    line: int
