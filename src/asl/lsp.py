"""🧭 標準ライブラリだけの言語サーバー（LSP）。

Discord へは接続せず、秘密値も読み書きしない。診断・補完・
ホバー・整形・ドキュメントシンボルを標準入出力で受け渡す。
"""

import json
import re
import sys
from typing import BinaryIO

from .formatter import format_source
from .lexer import Lexer
from .parser import Parser
from .suggestions import KEYWORDS

# 📌 補完とホバーで出すキーワードの説明
_KEYWORD_DOCS = {
    "say": "式の値を表示します",
    "add": "変数を定義します",
    "if": "条件で分岐します",
    "else": "条件が成り立たないときの分岐です",
    "repeat": "回数を指定して繰り返します",
    "while": "条件が成り立つ間繰り返します",
    "recipe": "レシピ（関数）を定義します",
    "serve": "レシピから値を返します",
    "ask": "入力を文字列で受け取ります",
    "try": "エラーを rescue で受け止めます",
    "rescue": "try のエラーを受け止めます",
    "break": "繰り返しを抜けます",
    "continue": "繰り返しの次へ進みます",
    "import": "別の ASL ファイルを取り込みます",
    "true": "真を表します",
    "false": "偽を表します",
}
_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def diagnostics(source: str) -> list[dict]:
    """🔍 字句・構文エラーを LSP の診断形にする。"""
    try:
        Parser(Lexer(source).tokenize()).parse()
    except SyntaxError as error:
        match = re.match(r"line (\d+):\s*(.*)", str(error), re.S)
        line = int(match.group(1)) - 1 if match else 0
        message = match.group(2) if match else str(error)
        return [{
            "range": {
                "start": {"line": max(line, 0), "character": 0},
                "end": {"line": max(line, 0), "character": 1},
            },
            "severity": 1,
            "source": "asl",
            "message": message,
        }]
    return []


def defined_names(source: str) -> list[tuple[str, int, str]]:
    """📌 定義済みの変数・レシピ名と行・種別を集める。"""
    found: list[tuple[str, int, str]] = []
    for number, line in enumerate(source.splitlines()):
        for pattern, kind in (
            (r"\brecipe\s+([A-Za-z_]\w*)", "recipe"),
            (r"\badd\s+([A-Za-z_]\w*)", "variable"),
        ):
            for match in re.finditer(pattern, line):
                found.append((match.group(1), number, kind))
    return found


def completions(source: str) -> list[dict]:
    """💡 キーワード・定義済み名前・組み込みの補完候補を作る。"""
    items = [
        {"label": word, "kind": 14, "detail": _KEYWORD_DOCS[word]}
        for word in KEYWORDS
    ]
    seen = set(KEYWORDS)
    for name, _, kind in defined_names(source):
        if name not in seen:
            seen.add(name)
            items.append({
                "label": name,
                "kind": 3 if kind == "recipe" else 6,
                "detail": "レシピ" if kind == "recipe" else "変数",
            })
    # 💡 組み込みは評価器の一覧をそのまま使う（名前だけ）
    from .evaluator import _BUILTIN_ARITY

    for name in sorted(_BUILTIN_ARITY):
        if name not in seen:
            items.append({"label": name, "kind": 3, "detail": "組み込み"})
    return items


def hover(source: str, line: int, character: int) -> dict | None:
    """💡 カーソル位置の単語の説明を返す。"""
    lines = source.splitlines()
    if line >= len(lines):
        return None
    for match in _NAME.finditer(lines[line]):
        if match.start() <= character <= match.end():
            word = match.group(0)
            if word in _KEYWORD_DOCS:
                text = f"**{word}** — {_KEYWORD_DOCS[word]}"
            else:
                kinds = {n: k for n, _, k in defined_names(source)}
                if word not in kinds:
                    return None
                text = f"**{word}** — " + (
                    "レシピ" if kinds[word] == "recipe" else "変数"
                )
            return {"contents": {"kind": "markdown", "value": text}}
    return None


def symbols(source: str) -> list[dict]:
    """📌 レシピと変数のドキュメントシンボルを作る。"""
    result = []
    for name, line, kind in defined_names(source):
        rng = {
            "start": {"line": line, "character": 0},
            "end": {"line": line, "character": 1},
        }
        result.append({
            "name": name,
            "kind": 12 if kind == "recipe" else 13,
            "range": rng,
            "selectionRange": rng,
        })
    return result


class LanguageServer:
    """🧭 LSP の要求を受けて応答する最小のサーバー。"""

    def __init__(self, reader: BinaryIO, writer: BinaryIO) -> None:
        self.reader = reader
        self.writer = writer
        self.documents: dict[str, str] = {}

    def _send(self, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.writer.write(
            f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body
        )
        self.writer.flush()

    def _read(self) -> dict | None:
        length = None
        while True:
            line = self.reader.readline()
            if not line:
                return None
            if line in (b"\r\n", b"\n"):
                break
            if line.lower().startswith(b"content-length:"):
                length = int(line.split(b":", 1)[1])
        if length is None:
            return None
        return json.loads(self.reader.read(length).decode("utf-8"))

    def _publish(self, uri: str) -> None:
        self._send({
            "jsonrpc": "2.0",
            "method": "textDocument/publishDiagnostics",
            "params": {
                "uri": uri,
                "diagnostics": diagnostics(self.documents.get(uri, "")),
            },
        })

    def handle(self, message: dict) -> bool:
        """💡 1 件の要求を処理する。終了なら False を返す。"""
        method = message.get("method", "")
        params = message.get("params") or {}
        request_id = message.get("id")
        if method == "exit":
            return False
        if method == "initialize":
            result = {"capabilities": {
                "textDocumentSync": 1,
                "completionProvider": {},
                "hoverProvider": True,
                "documentFormattingProvider": True,
                "documentSymbolProvider": True,
            }}
        elif method in ("textDocument/didOpen", "textDocument/didChange"):
            doc = params.get("textDocument") or {}
            uri = doc.get("uri", "")
            if method.endswith("didOpen"):
                self.documents[uri] = doc.get("text", "")
            else:
                changes = params.get("contentChanges") or [{}]
                self.documents[uri] = changes[-1].get("text", "")
            self._publish(uri)
            return True
        elif method == "textDocument/didClose":
            uri = (params.get("textDocument") or {}).get("uri", "")
            self.documents.pop(uri, None)
            self._send({
                "jsonrpc": "2.0",
                "method": "textDocument/publishDiagnostics",
                "params": {"uri": uri, "diagnostics": []},
            })
            return True
        elif method == "shutdown":
            result = None
        else:
            uri = (params.get("textDocument") or {}).get("uri", "")
            source = self.documents.get(uri, "")
            position = params.get("position") or {}
            if method == "textDocument/completion":
                result = completions(source)
            elif method == "textDocument/hover":
                result = hover(
                    source,
                    position.get("line", 0),
                    position.get("character", 0),
                )
            elif method == "textDocument/documentSymbol":
                result = symbols(source)
            elif method == "textDocument/formatting":
                formatted = format_source(source)
                lines = source.splitlines()
                result = [{
                    "range": {
                        "start": {"line": 0, "character": 0},
                        "end": {
                            "line": len(lines),
                            "character": 0,
                        },
                    },
                    "newText": formatted,
                }] if formatted != source else []
            else:
                result = None
        if request_id is not None:
            self._send({
                "jsonrpc": "2.0", "id": request_id, "result": result,
            })
        return True

    def serve(self) -> int:
        """🧭 標準入力が閉じるまで要求を処理する。"""
        while True:
            message = self._read()
            if message is None or not self.handle(message):
                return 0


def main() -> int:
    """🧭 標準入出力で言語サーバーを起動する。"""
    return LanguageServer(sys.stdin.buffer, sys.stdout.buffer).serve()
