# 🌳 構文解析（Parser）
# トークン列を再帰下降で読み、AST の文の列に変換する。
# 式は優先順位の階層ごとにメソッドを分けている：
#   比較（== != < <= > >=）→ 加減 → 乗除・余り
#   → 因子（リテラル・変数・呼び出し・添字・括弧・単項マイナス）
# 💡 どれも左結合。構文の誤りは行番号付きの日本語 SyntaxError にする。

import math

from .ast import (
    AddStatement,
    AskExpr,
    AssignStatement,
    BinaryExpr,
    BoolLiteral,
    BreakStatement,
    CallExpr,
    CallStatement,
    ContinueStatement,
    DictLiteral,
    ExprStatement,
    Identifier,
    IfStatement,
    ImportStatement,
    IndexAssignStatement,
    IndexExpr,
    ListLiteral,
    NumberLiteral,
    RecipeDef,
    RepeatStatement,
    SayStatement,
    ServeStatement,
    StringLiteral,
    TryStatement,
    WhileStatement,
)
from .suggestions import KEYWORDS, suggestion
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
    def __init__(
        self, tokens: list[Token], *, expression_statements: bool = False
    ):
        self.tokens = tokens
        self.index = 0
        # 💬 対話モードでは式だけの文（値の表示）と、入力の末尾での
        # ';' の省略を認める。ファイル実行では従来どおり厳しくする。
        self.expression_statements = expression_statements
        # 🍳 recipe は一番外側だけ、serve はレシピの中だけで使える。
        # その判定のため、ブロックの深さとレシピ内かどうかを持つ。
        self.block_depth = 0
        self.in_recipe = False
        # 🔁 break / continue は繰り返しの中だけで使える。
        # その判定のため、繰り返しの深さを持つ。
        self.loop_depth = 0

    def parse(self) -> list[object]:
        program: list[object] = []
        while not self._at(TokenType.EOF):
            program.append(self._statement())
        return program

    # 📌 文
    def _statement(self) -> object:
        if self._at(TokenType.SAY):
            return self._say()
        if self._at(TokenType.ADD):
            return self._add()
        if self._at(TokenType.IDENT):
            if self._peek_type() is TokenType.LBRACKET and (
                not self.expression_statements
                or self._is_index_assignment()
            ):
                # 🧺 名前[添字] = 値; は要素の書き換え。対話モードでも
                # 代入の形なら式文ではなくこちらを優先する。
                return self._index_assign()
            if (
                self.expression_statements
                and self._peek_type() is not TokenType.ASSIGN
            ):
                # 💬 対話モードでは変数・計算・呼び出しだけの入力も
                # 式文にする（double(x) + 2 のような続きも書ける）。
                value = self._expression()
                self._semicolon()
                return ExprStatement(value)
            # 🍳 名前の直後が '(' なら呼び出し文、そうでなければ代入。
            if self._peek_type() is TokenType.LPAREN:
                return self._call_statement()
            return self._assign()
        if self._at(TokenType.IF):
            return self._if()
        if self._at(TokenType.REPEAT):
            return self._repeat()
        if self._at(TokenType.RECIPE):
            return self._recipe()
        if self._at(TokenType.SERVE):
            return self._serve()
        if self._at(TokenType.TRY):
            return self._try()
        if self._at(TokenType.WHILE):
            return self._while()
        if self._at(TokenType.BREAK):
            return self._break()
        if self._at(TokenType.CONTINUE):
            return self._continue()
        if self._at(TokenType.IMPORT):
            return self._import()
        if self.expression_statements:
            value = self._expression()
            self._semicolon()
            return ExprStatement(value)

        token = self.tokens[self.index]
        raise SyntaxError(
            f"line {token.line}: 文は say / add / 代入 / 呼び出し / if / "
            "repeat / recipe / serve / try / while / break / continue / "
            "import から始めてください"
        )

    def _say(self) -> SayStatement:
        self._expect(TokenType.SAY, "say の後に式が必要です")
        value = self._expression()
        self._semicolon()
        return SayStatement(value)

    def _add(self) -> AddStatement:
        keyword = self._expect(TokenType.ADD, "add の後に変数名が必要です")
        name = self._expect(TokenType.IDENT, "add の後に変数名が必要です")
        self._expect(TokenType.ASSIGN, "変数名の後に '=' が必要です")
        value = self._expression()
        self._semicolon()
        return AddStatement(name.lexeme, value, keyword.line)

    def _assign(self) -> AssignStatement:
        name = self._expect(TokenType.IDENT, "代入には変数名が必要です")
        if not self._at(TokenType.ASSIGN):
            # 💡 say の打ち間違いのような文頭は、キーワード候補を添える
            hint = suggestion(name.lexeme, KEYWORDS)
            if hint:
                raise SyntaxError(
                    f"line {name.line}: '{name.lexeme}' から始まる文は"
                    f"ありません{hint}"
                )
        self._expect(TokenType.ASSIGN, "変数名の後に '=' が必要です")
        value = self._expression()
        self._semicolon()
        return AssignStatement(name.lexeme, value, name.line)

    def _is_index_assignment(self) -> bool:
        # 🧺 名前[添字][添字]... の後に '=' が続く形かどうかを、
        # トークンを消費せずに先読みする（対話モードの式文と分ける）。
        index = self.index + 1
        while (
            index < len(self.tokens)
            and self.tokens[index].type is TokenType.LBRACKET
        ):
            depth = 0
            while index < len(self.tokens):
                token_type = self.tokens[index].type
                index += 1
                if token_type is TokenType.LBRACKET:
                    depth += 1
                elif token_type is TokenType.RBRACKET:
                    depth -= 1
                    if depth == 0:
                        break
                elif token_type is TokenType.EOF:
                    return False
            else:
                return False
        return (
            index < len(self.tokens)
            and self.tokens[index].type is TokenType.ASSIGN
        )

    def _index_assign(self) -> IndexAssignStatement:
        name = self._expect(TokenType.IDENT, "代入には変数名が必要です")
        target: object = Identifier(name.lexeme, name.line)
        while self._at(TokenType.LBRACKET):
            bracket = self._take()
            index = self._expression()
            self._expect(TokenType.RBRACKET, "']' が必要です")
            target = IndexExpr(target, index, bracket.line)
        self._expect(
            TokenType.ASSIGN, "要素の書き換えには '=' が必要です"
        )
        value = self._expression()
        self._semicolon()
        # 🧺 最後の添字だけを分けて、要素を持つ側の式と位置にする。
        assert isinstance(target, IndexExpr)
        return IndexAssignStatement(
            target.target, target.index, value, target.line
        )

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
        body = self._loop_block()
        return RepeatStatement(count, body, keyword.line)

    def _while(self) -> WhileStatement:
        keyword = self._expect(TokenType.WHILE, "while の後に条件が必要です")
        condition = self._expression()
        self._expect(TokenType.LBRACE, "条件の後に '{' が必要です")
        body = self._loop_block()
        return WhileStatement(condition, body, keyword.line)

    def _loop_block(self) -> list[object]:
        # 🔁 繰り返しの本体では break / continue を認める。
        self.loop_depth += 1
        try:
            return self._block()
        finally:
            self.loop_depth -= 1

    def _break(self) -> BreakStatement:
        keyword = self._expect(TokenType.BREAK, "break の後に ';' が必要です")
        if self.loop_depth == 0:
            raise SyntaxError(
                f"line {keyword.line}: "
                "break は繰り返し（repeat / while）の中で使ってください"
            )
        self._semicolon()
        return BreakStatement(keyword.line)

    def _continue(self) -> ContinueStatement:
        keyword = self._expect(
            TokenType.CONTINUE, "continue の後に ';' が必要です"
        )
        if self.loop_depth == 0:
            raise SyntaxError(
                f"line {keyword.line}: "
                "continue は繰り返し（repeat / while）の中で"
                "使ってください"
            )
        self._semicolon()
        return ContinueStatement(keyword.line)

    def _recipe(self) -> RecipeDef:
        keyword = self._expect(TokenType.RECIPE, "recipe の後に名前が必要です")
        if self.block_depth > 0:
            # 🍳 レシピの入れ子定義はしない。定義は一番外側に並べる。
            raise SyntaxError(
                f"line {keyword.line}: "
                "recipe はプログラムの一番外側で定義してください"
            )
        name = self._expect(TokenType.IDENT, "recipe の後に名前が必要です")
        self._expect(TokenType.LPAREN, "レシピ名の後に '(' が必要です")
        parameters = self._parameters()
        self._expect(TokenType.RPAREN, "')' が必要です")
        self._expect(TokenType.LBRACE, "引数の後に '{' が必要です")
        self.in_recipe = True
        outer_loop_depth = self.loop_depth
        self.loop_depth = 0
        try:
            body = self._block()
        finally:
            self.in_recipe = False
            self.loop_depth = outer_loop_depth
        return RecipeDef(name.lexeme, parameters, body, keyword.line)

    def _parameters(self) -> list[str]:
        parameters: list[str] = []
        if self._at(TokenType.RPAREN):
            return parameters
        while True:
            parameter = self._expect(
                TokenType.IDENT, "引数には名前が必要です"
            )
            if parameter.lexeme in parameters:
                raise SyntaxError(
                    f"line {parameter.line}: "
                    f"引数 '{parameter.lexeme}' が重なっています"
                )
            parameters.append(parameter.lexeme)
            if not self._at(TokenType.COMMA):
                return parameters
            self._take()

    def _serve(self) -> ServeStatement:
        keyword = self._expect(TokenType.SERVE, "serve の後に式が必要です")
        if not self.in_recipe:
            raise SyntaxError(
                f"line {keyword.line}: serve はレシピの中で使ってください"
            )
        value = self._expression()
        self._semicolon()
        return ServeStatement(value, keyword.line)

    def _try(self) -> TryStatement:
        keyword = self._expect(TokenType.TRY, "try の後に '{' が必要です")
        self._expect(TokenType.LBRACE, "try の後に '{' が必要です")
        body = self._block()
        # 🛟 rescue は必須。名前を書くとエラーメッセージを受け取れる。
        self._expect(
            TokenType.RESCUE, "try のブロックの後に rescue が必要です"
        )
        error_name = None
        if self._at(TokenType.IDENT):
            error_name = self._take().lexeme
        self._expect(
            TokenType.LBRACE, "rescue の後に '{' が必要です"
        )
        rescue_body = self._block()
        return TryStatement(body, error_name, rescue_body, keyword.line)

    def _import(self) -> ImportStatement:
        keyword = self._expect(
            TokenType.IMPORT, "import の後にファイル名が必要です"
        )
        if self.block_depth > 0:
            # 📚 取り込みはプログラムの一番外側だけ。条件や繰り返しの
            # 中で読み込む形にはしない（実行順を分かりやすく保つ）。
            raise SyntaxError(
                f"line {keyword.line}: "
                "import はプログラムの一番外側で書いてください"
            )
        path = self._expect(
            TokenType.STRING,
            'import の後にファイル名を文字列で書いてください'
            '（例: import "recipes.asl";）',
        )
        self._semicolon()
        return ImportStatement(path.lexeme, keyword.line)

    def _call_statement(self) -> CallStatement:
        # 🍳 戻り値を使わない呼び出しも文として書ける。
        call = self._call()
        self._semicolon()
        return CallStatement(call)

    def _call(self) -> CallExpr:
        name = self._expect(TokenType.IDENT, "呼び出しにはレシピ名が必要です")
        self._expect(TokenType.LPAREN, "レシピ名の後に '(' が必要です")
        arguments: list[object] = []
        if not self._at(TokenType.RPAREN):
            while True:
                arguments.append(self._expression())
                if not self._at(TokenType.COMMA):
                    break
                self._take()
        self._expect(TokenType.RPAREN, "')' が必要です")
        return CallExpr(name.lexeme, arguments, name.line)

    def _block(self) -> list[object]:
        statements: list[object] = []
        self.block_depth += 1
        try:
            while not self._at(TokenType.RBRACE):
                if self._at(TokenType.EOF):
                    token = self.tokens[self.index]
                    raise SyntaxError(f"line {token.line}: '}}' が必要です")
                statements.append(self._statement())
        finally:
            self.block_depth -= 1
        self._expect(TokenType.RBRACE, "'}' が必要です")
        return statements

    # 📌 式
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
        while (
            self._at(TokenType.STAR)
            or self._at(TokenType.SLASH)
            or self._at(TokenType.PERCENT)
        ):
            operator = self._take()
            right = self._factor()
            node = BinaryExpr(node, operator.lexeme, right, operator.line)
        return node

    def _factor(self) -> object:
        # 🧺 因子の後ろに [添字] が続く場合は要素参照になる。
        # 入れ子（grid[0][1]）や呼び出し結果（make()[0]）も同じ形。
        node = self._primary()
        while self._at(TokenType.LBRACKET):
            bracket = self._take()
            index = self._expression()
            self._expect(TokenType.RBRACKET, "']' が必要です")
            node = IndexExpr(node, index, bracket.line)
        return node

    def _primary(self) -> object:
        if self._at(TokenType.ASK):
            keyword = self._take()
            if self.tokens[self.index].type in (
                TokenType.SEMICOLON,
                TokenType.RPAREN,
                TokenType.RBRACE,
                TokenType.RBRACKET,
                TokenType.COMMA,
                TokenType.EOF,
            ):
                raise SyntaxError(
                    f"line {keyword.line}: ask の後に質問が必要です"
                )
            return AskExpr(self._factor(), keyword.line)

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
            if self._peek_type() is TokenType.LPAREN:
                return self._call()
            token = self._take()
            return Identifier(token.lexeme, token.line)

        if self._at(TokenType.LBRACE):
            # 📖 式の位置の { } は辞書リテラル。文のブロックは
            # if / repeat / recipe の後でだけ読むので衝突しない。
            brace = self._take()
            entries: list[tuple[object, object]] = []
            if not self._at(TokenType.RBRACE):
                while True:
                    key = self._expression()
                    self._expect(
                        TokenType.COLON, "キーの後に ':' が必要です"
                    )
                    entries.append((key, self._expression()))
                    if not self._at(TokenType.COMMA):
                        break
                    self._take()
                    # 📖 末尾のカンマ（{"卵": 2,}）も認める。
                    if self._at(TokenType.RBRACE):
                        break
            self._expect(TokenType.RBRACE, "'}' が必要です")
            return DictLiteral(entries, brace.line)

        if self._at(TokenType.LBRACKET):
            bracket = self._take()
            elements: list[object] = []
            if not self._at(TokenType.RBRACKET):
                while True:
                    elements.append(self._expression())
                    if not self._at(TokenType.COMMA):
                        break
                    self._take()
                    # 🧺 末尾のカンマ（[1, 2,]）も認める。
                    if self._at(TokenType.RBRACKET):
                        break
            self._expect(TokenType.RBRACKET, "']' が必要です")
            return ListLiteral(elements, bracket.line)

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

    def _semicolon(self) -> None:
        if self._at(TokenType.SEMICOLON):
            self._take()
            return
        if self.expression_statements and self._at(TokenType.EOF):
            return
        token = self.tokens[self.index]
        raise SyntaxError(f"line {token.line}: ';' が必要です")

    # 🔐 トークン操作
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

    def _peek_type(self) -> TokenType:
        # 💡 次のトークンの種別。末尾では EOF を返す。
        following = min(self.index + 1, len(self.tokens) - 1)
        return self.tokens[following].type
