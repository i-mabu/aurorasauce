# ==========================================
# ⚙️ 評価器（Evaluator）
# ==========================================
# AST を実行する。変数は Environment（名前→値の辞書）に保持し、
# say は「AURORA: 値」の形で標準出力に書く。
# 値の型は数値（int / float を区別しない）・文字列・真偽値の 3 種。
# Python の bool は int のサブクラスなので、数値として扱う箇所では
# 必ず先に bool を弾く。誤りは行番号付きの日本語 RuntimeError。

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


class Environment:
    """変数の置き場。定義・代入・参照のたびに存在チェックを行う。"""

    def __init__(self) -> None:
        self.bindings: dict[str, object] = {}

    def define(self, name: str, value: object, line: int) -> None:
        if name in self.bindings:
            raise RuntimeError(
                f"line {line}: 変数 '{name}' はすでに定義されています"
            )
        self.bindings[name] = value

    def assign(self, name: str, value: object, line: int) -> None:
        if name not in self.bindings:
            raise RuntimeError(
                f"line {line}: 変数 '{name}' は定義されていません"
            )
        self.bindings[name] = value

    def lookup(self, name: str, line: int) -> object:
        if name not in self.bindings:
            raise RuntimeError(
                f"line {line}: 変数 '{name}' は定義されていません"
            )
        return self.bindings[name]


def _is_number(value: object) -> bool:
    # bool は数値として数えない（True を 1 として計算させない）。
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class Evaluator:
    def __init__(self) -> None:
        self.env = Environment()

    def evaluate(self, statements: list[object]) -> None:
        for statement in statements:
            self._execute(statement)

    def _execute(self, statement: object) -> None:
        if isinstance(statement, SayStatement):
            print(f"AURORA: {self._display(self._value(statement.expression))}")
            return
        if isinstance(statement, AddStatement):
            self.env.define(
                statement.name,
                self._value(statement.expression),
                statement.line,
            )
            return
        if isinstance(statement, AssignStatement):
            self.env.assign(
                statement.name,
                self._value(statement.expression),
                statement.line,
            )
            return
        if isinstance(statement, IfStatement):
            self._execute_if(statement)
            return
        if isinstance(statement, RepeatStatement):
            self._execute_repeat(statement)
            return

        raise RuntimeError("unknown AST node")

    def _execute_if(self, statement: IfStatement) -> None:
        condition = self._value(statement.condition)
        if not isinstance(condition, bool):
            raise RuntimeError(
                f"line {statement.line}: "
                "if の条件は true か false で書いてください"
            )
        if condition:
            self.evaluate(statement.then_branch)
        elif statement.else_branch is not None:
            self.evaluate(statement.else_branch)

    def _execute_repeat(self, statement: RepeatStatement) -> None:
        line = statement.line
        count = self._value(statement.count)
        if not _is_number(count):
            raise RuntimeError(
                f"line {line}: repeat の回数は数値で書いてください"
            )
        # ⚠️ 小数の整数チェックは float.is_integer() で行う。
        # inf / nan は False を返すので「整数で書いてください」に倒れ、
        # int() 変換時の OverflowError / ValueError を避けられる。
        if isinstance(count, float) and not count.is_integer():
            raise RuntimeError(
                f"line {line}: repeat の回数は整数で書いてください"
            )
        if count < 0:
            raise RuntimeError(
                f"line {line}: repeat の回数は 0 以上で書いてください"
            )
        for _ in range(int(count)):
            self.evaluate(statement.body)

    def _value(self, expression: object) -> object:
        if isinstance(expression, StringLiteral):
            return expression.value
        if isinstance(expression, NumberLiteral):
            return expression.value
        if isinstance(expression, BoolLiteral):
            return expression.value
        if isinstance(expression, Identifier):
            return self.env.lookup(expression.name, expression.line)
        if isinstance(expression, BinaryExpr):
            return self._binary(expression)

        raise RuntimeError("unknown AST node")

    def _binary(self, expression: BinaryExpr) -> object:
        left = self._value(expression.left)
        right = self._value(expression.right)
        operator = expression.operator
        line = expression.line

        if operator == "+":
            # 🧵 どちらかが文字列なら、もう一方を表示形式に直して結合する。
            if isinstance(left, str) or isinstance(right, str):
                return self._display(left) + self._display(right)
            return self._arithmetic(left, right, operator, line)

        if operator in ("==", "!="):
            # 🔀 真偽値とそれ以外の型は「別の型」として扱う。
            # Python の素の == では 1 == true が真になってしまうため。
            if isinstance(left, bool) != isinstance(right, bool):
                return operator == "!="
            equal = left == right
            return equal if operator == "==" else not equal

        if operator in ("<", "<=", ">", ">="):
            if not _is_number(left) or not _is_number(right):
                raise RuntimeError(f"line {line}: 比べられるのは数値だけです")
            if operator == "<":
                return left < right
            if operator == "<=":
                return left <= right
            if operator == ">":
                return left > right
            return left >= right

        return self._arithmetic(left, right, operator, line)

    def _arithmetic(
        self, left: object, right: object, operator: str, line: int
    ) -> int | float:
        if not _is_number(left) or not _is_number(right):
            raise RuntimeError(f"line {line}: 計算できるのは数値だけです")
        try:
            if operator == "+":
                return left + right
            if operator == "-":
                return left - right
            if operator == "*":
                return left * right
            if operator == "/":
                if right == 0:
                    raise RuntimeError(
                        f"line {line}: 0 で割ることはできません"
                    )
                return left / right
        except OverflowError:
            # 🔢 巨大な整数と小数の混合演算など、float 化できない計算。
            raise RuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None

        raise RuntimeError(f"line {line}: 知らない演算子 '{operator}' です")

    @staticmethod
    def _display(value: object) -> str:
        # 真偽値は Python の True / False ではなく言語の綴りで出す。
        if isinstance(value, bool):
            return "true" if value else "false"
        return str(value)
