# 🌳 抽象構文木（AST）のノード
# Parser が組み立てる木の部品。式（値を生むもの）と文（実行される
# もの）を dataclass で表す。すべて不変（frozen）で、テストでは
# 値の等しさで木全体を比較できる。
# 行番号が要るノードは line を持ち、評価時のエラーに使う。

from dataclasses import dataclass


# 📌 式
@dataclass(frozen=True)
class StringLiteral:
    value: str


@dataclass(frozen=True)
class NumberLiteral:
    value: int | float


@dataclass(frozen=True)
class BoolLiteral:
    value: bool


@dataclass(frozen=True)
class Identifier:
    name: str
    line: int


# 🧺 リスト（材料の集まり）。要素は式の列で、空リストも書ける。
@dataclass(frozen=True)
class ListLiteral:
    elements: list[object]
    line: int


# 🧺 添字で要素を取り出す式。対象は変数・リスト・呼び出し結果など。
# 📖 辞書（名前と値の組の集まり）。キーは式で書き、評価時に
# 文字列かどうかを確認する。空の辞書 {} も書ける。
@dataclass(frozen=True)
class DictLiteral:
    entries: list[tuple[object, object]]
    line: int


@dataclass(frozen=True)
class IndexExpr:
    target: object
    index: object
    line: int


@dataclass(frozen=True)
class BinaryExpr:
    left: object
    operator: str
    right: object
    line: int


# 📌 文
@dataclass(frozen=True)
class SayStatement:
    expression: object


@dataclass(frozen=True)
class AddStatement:
    name: str
    expression: object
    line: int


@dataclass(frozen=True)
class AssignStatement:
    name: str
    expression: object
    line: int


# 🧺 要素の書き換え。target は要素を持つ側の式（入れ子の場合は
# 内側のリストを取り出す IndexExpr）、index は書き換える位置。
@dataclass(frozen=True)
class IndexAssignStatement:
    target: object
    index: object
    expression: object
    line: int


@dataclass(frozen=True)
class IfStatement:
    condition: object
    then_branch: list[object]
    else_branch: list[object] | None
    line: int


@dataclass(frozen=True)
class RepeatStatement:
    count: object
    body: list[object]
    line: int


# 🍳 レシピ（関数）の呼び出し。式として値を生むことも、
# 呼び出し文として戻り値を使わずに実行することもできる。
@dataclass(frozen=True)
class CallExpr:
    name: str
    arguments: list[object]
    line: int


@dataclass(frozen=True)
class CallStatement:
    call: CallExpr


@dataclass(frozen=True)
class RecipeDef:
    name: str
    parameters: list[str]
    body: list[object]
    line: int


# 💬 ask は質問を表示して入力を文字列で返す式。質問は因子
# （文字列・変数・括弧など）で書くので、ask "名前は？" + name の
# ように後ろの演算と混ざらない。
@dataclass(frozen=True)
class AskExpr:
    prompt: object
    line: int


# 💬 対話モード（asl repl）だけの文。式の値をそのまま表示する。
@dataclass(frozen=True)
class ExprStatement:
    expression: object


# 📚 別ファイルの取り込み。パスは文字列リテラルで書き、
# 実行した場所でそのファイルの文をそのまま実行する。
@dataclass(frozen=True)
class ImportStatement:
    path: str
    line: int


@dataclass(frozen=True)
class ServeStatement:
    expression: object
    line: int


# 🛟 エラー処理。try の中で実行エラーが起きたら rescue へ進む。
# error_name を書いた場合は、行番号付きのエラーメッセージを
# 文字列としてその名前で受け取れる（rescue の中だけ）。
# 🔁 条件が成り立つ間繰り返す文。条件は毎回評価し、真偽値必須。
@dataclass(frozen=True)
class WhileStatement:
    condition: object
    body: list[object]
    line: int


# 🔁 繰り返しの中断と継続。どちらも一番内側の繰り返し
# （repeat / while）だけに効く。繰り返しの外では構文エラー。
@dataclass(frozen=True)
class BreakStatement:
    line: int


@dataclass(frozen=True)
class ContinueStatement:
    line: int


@dataclass(frozen=True)
class TryStatement:
    body: list[object]
    error_name: str | None
    rescue_body: list[object]
    line: int
