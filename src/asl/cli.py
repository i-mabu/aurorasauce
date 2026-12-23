"""ASL のコマンドライン入口。

学習用言語のエラーはトレースバックではなく日本語の短い
メッセージで伝え、終了コード 1 で終わるのがこの層の役目。
"""

import argparse
import sys

from . import __version__
from .evaluator import Evaluator
from .lexer import Lexer
from .parser import Parser


def run_source_file(path: str) -> None:
    """ファイルを読み、字句解析→構文解析→評価の順に実行する。"""
    with open(path, encoding="utf-8") as stream:
        source = stream.read()

    program = Parser(Lexer(source).tokenize()).parse()
    Evaluator().evaluate(program)


def _fail(message: str) -> int:
    print(f"❌ {message}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    argument_parser = argparse.ArgumentParser(prog="asl")
    argument_parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    subcommands = argument_parser.add_subparsers(dest="command", required=True)

    run_command = subcommands.add_parser("run", help="ASL ファイルを実行する")
    run_command.add_argument("file")

    args = argument_parser.parse_args(argv)

    # 🤖 ⌨️ サブコマンドは run のみ。ここに来た時点で実行が確定している。
    try:
        run_source_file(args.file)
    except FileNotFoundError:
        return _fail(f"ファイルが見つかりません: {args.file}")
    except IsADirectoryError:
        return _fail(f"ファイルを開けません（ディレクトリです）: {args.file}")
    except UnicodeDecodeError:
        return _fail(f"ファイルの文字コードが UTF-8 ではありません: {args.file}")
    except OSError as error:
        return _fail(f"ファイルを開けません: {args.file} ({error})")
    except SyntaxError as error:
        return _fail(f"構文エラー: {error}")
    except RecursionError:
        # 🔁 RuntimeError のサブクラスだが、そのまま出すと英語の
        # "maximum recursion depth exceeded" になってしまう。
        return _fail("入れ子が深すぎます")
    except RuntimeError as error:
        return _fail(f"実行エラー: {error}")

    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
