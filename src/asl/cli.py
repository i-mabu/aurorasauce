"""ASL のコマンドライン入口。

学習用言語のエラーはトレースバックではなく日本語の短い
メッセージで伝え、終了コード 1 で終わるのがこの層の役目。
対話モード（asl repl）ではエラーで終わらず、表示して次の
入力を受け付ける。
"""

import argparse
import os
import sys
from collections.abc import Callable
from pathlib import Path

from . import __version__
from .ast import IfStatement
from .evaluator import Evaluator, InputEndedError
from .formatter import format_source
from .lexer import Lexer
from .parser import Parser
from .tokens import TokenType


def _read_source(path: str) -> str:
    """📖 ソースファイルを読む（BOM 付きでも読める）。"""
    # ⌨️ BOM 付き（Windows のメモ帳など）でも読めるよう
    # utf-8-sig で開く（BOM が無ければ通常の UTF-8）。
    with open(path, encoding="utf-8-sig") as stream:
        return stream.read()


def run_source_file(
    path: str, arguments: list[str] | None = None
) -> None:
    """ファイルを読み、字句解析→構文解析→評価の順に実行する。

    arguments はファイル名の後ろに書かれたコマンドライン引数で、
    プログラムからは args() で受け取れる。
    """
    program = _load_source_file(path)
    # 📚 import の相対パスは、このファイルのあるフォルダを基準にする。
    Evaluator(source_path=path, arguments=arguments).evaluate(program)


def _load_source_file(path: str) -> list[object]:
    """📖 ソースファイルを読んで構文解析まで行う。"""
    return Parser(Lexer(_read_source(path)).tokenize()).parse()


def check_source_file(path: str) -> None:
    """🔍 実行せず、字句解析と構文解析だけを行う。"""
    Parser(Lexer(_read_source(path)).tokenize()).parse()


def _check_files(paths: list[str]) -> int:
    """🔍 複数ファイルをまとめて確認し、失敗をすべて報告する。"""
    failed = False
    for path in paths:
        try:
            check_source_file(path)
        except FileNotFoundError:
            print(f"❌ ファイルが見つかりません: {path}", file=sys.stderr)
            failed = True
        except IsADirectoryError:
            print(
                f"❌ ファイルを開けません（ディレクトリです）: {path}",
                file=sys.stderr,
            )
            failed = True
        except UnicodeDecodeError:
            print(
                f"❌ ファイルの文字コードが UTF-8 ではありません: {path}",
                file=sys.stderr,
            )
            failed = True
        except OSError as error:
            print(
                f"❌ ファイルを開けません: {path} ({error})",
                file=sys.stderr,
            )
            failed = True
        except SyntaxError as error:
            print(f"❌ {path}: 構文エラー: {error}", file=sys.stderr)
            failed = True
        except RecursionError:
            print(f"❌ {path}: 入れ子が深すぎます", file=sys.stderr)
            failed = True
        else:
            print(f"✅ {path}")
    return 1 if failed else 0


def _format_files(paths: list[str], *, check: bool, write: bool) -> int:
    """🎨 複数ファイルをまとめて整形・確認する。"""
    failed = False
    for path in paths:
        try:
            source = _read_source(path)
        except OSError as error:
            print(f"❌ ファイルを開けません: {path} ({error})", file=sys.stderr)
            failed = True
            continue
        formatted = format_source(source)
        if check:
            if formatted != source:
                print(f"❌ 整形が必要です: {path}", file=sys.stderr)
                failed = True
            else:
                print(f"✅ {path}")
        elif write:
            if formatted != source:
                Path(path).write_text(formatted, encoding="utf-8")
            print(f"✅ {path}")
        else:
            print(formatted, end="")
    return 1 if failed else 0


def _program_arguments(raw: list[str]) -> list[str]:
    """プログラムへ渡す引数を取り出す。

    先頭の `--` は区切りとして読み飛ばす（`-` で始まる引数を
    渡したいときの書き方）。それ以外の `--` はそのまま渡す。
    """
    if raw and raw[0] == "--":
        return raw[1:]
    return raw


def _fail(message: str) -> int:
    print(f"❌ {message}", file=sys.stderr)
    return 1


# 💬 入力がまだ続く形。括弧が閉じていない、else や演算子で
# 終わっている、といった場合は次の行も読み足す。
_CONTINUATION_TAILS = frozenset(
    {
        TokenType.ELSE,
        TokenType.PLUS,
        TokenType.MINUS,
        TokenType.STAR,
        TokenType.SLASH,
        TokenType.PERCENT,
        TokenType.ASSIGN,
        TokenType.EQ,
        TokenType.NEQ,
        TokenType.LT,
        TokenType.LTE,
        TokenType.GT,
        TokenType.GTE,
        TokenType.COMMA,
        TokenType.COLON,
        TokenType.SAY,
        TokenType.ADD,
        TokenType.IF,
        TokenType.REPEAT,
        TokenType.RECIPE,
        TokenType.SERVE,
        TokenType.ASK,
        TokenType.TRY,
        TokenType.RESCUE,
        TokenType.WHILE,
        TokenType.IMPORT,
    }
)


def _is_incomplete(source: str) -> bool:
    """対話モードで入力の続きを読むべき形かどうかを判定する。"""
    try:
        tokens = Lexer(source).tokenize()
    except SyntaxError as error:
        # 💬 閉じていない文字列は次の行で閉じられる。
        return str(error).endswith("unterminated string")

    # 🛟 try のブロックだけでは rescue が続くので、rescue が
    # 現れるまでは入力の続きとして読む。
    if any(token.type is TokenType.TRY for token in tokens) and not any(
        token.type is TokenType.RESCUE for token in tokens
    ):
        return True

    depth = 0
    for token in tokens:
        if token.type in (
            TokenType.LBRACE,
            TokenType.LPAREN,
            TokenType.LBRACKET,
        ):
            depth += 1
        elif token.type in (
            TokenType.RBRACE,
            TokenType.RPAREN,
            TokenType.RBRACKET,
        ):
            depth -= 1
    if depth > 0:
        return True

    # 🔀 else の無い if で終わる入力は、次の行に else が続く
    # 可能性があるため続きとして読む。空行で確定して実行する。
    if not source.endswith("\n"):
        try:
            program = Parser(tokens, expression_statements=True).parse()
        except SyntaxError:
            program = []
        if (
            program
            and isinstance(program[-1], IfStatement)
            and program[-1].else_branch is None
        ):
            return True

    # 💡 末尾の EOF を除いた最後のトークンで判定する。
    meaningful = [token for token in tokens if token.type is not TokenType.EOF]
    return bool(meaningful) and meaningful[-1].type in _CONTINUATION_TAILS


def run_repl(
    input_fn: Callable[[str], str] | None = None,
    arguments: list[str] | None = None,
) -> int:
    """対話モード。変数とレシピはセッション内で保持される。

    :quit と入力の終わり（EOF）で終了し、終了コードは 0。
    構文・実行エラーは表示して次の入力を受け付ける。複数行の
    ブロック（if / repeat / recipe / try / while）は閉じ括弧が揃うまで読み続ける。
    """
    read_line = input if input_fn is None else input_fn
    # ⌨️ 対話モードでも asl repl の後ろの引数を args() で受け取れる。
    evaluator = Evaluator(input_fn=read_line, arguments=arguments)
    print(f"🍅 Aurora Sauce Language {__version__} 対話モード")
    print("文を入力してください。:quit で終了、:help で使い方を表示します。")

    def execute(source: str) -> int | None:
        # 💬 実行してセッションを終える場合は終了コードを返す。
        try:
            program = Parser(
                Lexer(source).tokenize(), expression_statements=True
            ).parse()
            evaluator.evaluate(program)
        except InputEndedError as error:
            # 💬 ask の入力が尽きたらセッションも終わらせる。
            print(f"❌ 実行エラー: {error}", file=sys.stderr)
            return 0
        except SyntaxError as error:
            print(f"❌ 構文エラー: {error}", file=sys.stderr)
        except RecursionError:
            print("❌ 入れ子が深すぎます", file=sys.stderr)
        except KeyboardInterrupt:
            print("\n❌ 中断しました", file=sys.stderr)
        except BrokenPipeError:
            return 1
        except UnicodeDecodeError:
            print(
                "❌ 入力の文字コードが UTF-8 ではありません",
                file=sys.stderr,
            )
            return 1
        except RuntimeError as error:
            print(f"❌ 実行エラー: {error}", file=sys.stderr)
        return None

    buffer: list[str] = []
    while True:
        prompt = "...> " if buffer else "asl> "
        try:
            line = read_line(prompt)
        except EOFError:
            print()
            if buffer and not _is_incomplete("\n".join(buffer) + "\n"):
                # 🔀 else 待ちの if は、入力が終わったらそのまま実行する。
                result = execute("\n".join(buffer))
                return 0 if result is None else result
            if buffer:
                # 💬 閉じていないブロックなどを黙って捨てず、
                # 未完成の入力として知らせる。
                print(
                    "❌ 入力が途中で終わりました"
                    "（括弧や rescue / else が閉じていません）",
                    file=sys.stderr,
                )
                return 1
            return 0
        except UnicodeDecodeError:
            print(
                "❌ 入力の文字コードが UTF-8 ではありません",
                file=sys.stderr,
            )
            return 1
        except BrokenPipeError:
            return 1
        except KeyboardInterrupt:
            # 💬 入力途中の Ctrl-C はその入力を捨て、空の状態での
            # Ctrl-C は終了として扱う。
            print()
            if buffer:
                buffer = []
                continue
            return 0

        if not buffer:
            command = line.strip()
            if command == ":quit":
                return 0
            if command == ":help":
                print("say \"こんにちは\"; のように文を入力すると実行されます。")
                print("式だけ（例: 1 + 2）でも値を表示します。';' は省略できます。")
                print(
                    "if / repeat / recipe / try / while は複数行で入力できます。"
                    "else の無い if は空行で確定します。"
                )
                print('import "recipes.asl"; で別ファイルを取り込めます。')
                print("args() で起動時の引数をリストとして受け取れます。")
                print('env("名前") で環境変数を文字列として読み取れます。')
                print("wait(秒数) で指定した秒数だけ待てます。")
                print("type_of(値) で型名、is_number(値) などで型を確かめられます。")
                print(
                    "push(リスト, 値) / pop(リスト) で末尾の追加と"
                    "取り出し、even_index_entries / "
                    "rotate_range_entries / count_values_between で"
                    "辞書の組の抽出・回転・集計ができます。"
                )
                print(
                    "floor / ceil / asin / acos / atan / atan2 / "
                    "hypot / degrees / radians / log10 で"
                    "数値の計算ができます。"
                )
                print(
                    "today() / now() で今日と現在日時、add_days / "
                    "add_hours / add_minutes / add_seconds / "
                    "seconds_between / format_date で日時の"
                    "加減と整形ができます。"
                )
                print(
                    "read_file / write_file / append_file で"
                    "ファイルの読み書き、file_exists / "
                    "folder_exists で存在確認、"
                    "pattern_full_matches で正規表現の全体一致、"
                    "symmetric_difference でリストの対称差、"
                    "has_env で環境変数の有無が確かめられます。"
                )
                print(
                    "is_text / is_boolean / is_list / is_dict / "
                    "is_integer / is_decimal で型を確かめられます。"
                )
                print('format("卵は{}個", 3) のように文字列へ値を埋め込めます。')
                print(
                    'sort(list, "desc") で降順、'
                    'sort_by(list, "キー") で辞書をキー順に並び替えられます。'
                )
                print(
                    "unique(list) で重複を取り除き、"
                    "union / intersection / difference で"
                    "リスト同士を比べられます。"
                )
                print(
                    "tally(list) で値ごとの件数、"
                    'group_by(list, "キー") でキーごとのまとめ、'
                    'count_by(list, "キー") でキーごとの件数を'
                    "数えられます。"
                )
                print(
                    "pi() / e() で定数、sin(角度) / cos(角度) / "
                    "tan(角度) で三角関数（角度はラジアン）、"
                    "exp(数値) / log(数値) で指数・対数を計算できます。"
                )
                print(
                    'repeat_text("-", 3) で文字列の繰り返し、'
                    'pad_left("7", 3, "0") / pad_right / pad_center '
                    "で埋め、split_lines(文字列) で行への分割ができます。"
                )
                print(
                    "list_files(フォルダ) で一覧、make_folder(パス) で"
                    "フォルダ作成、delete_file / rename_file / "
                    "copy_file / file_size でファイル操作ができます。"
                )
                print(
                    "read_lines(パス) / write_lines(パス, 行のリスト) で"
                    "行単位の読み書き、append_line / append_lines で"
                    "行の追記、join_path(フォルダ, 名前) / path_name / "
                    "path_folder / path_extension / path_stem / "
                    "is_absolute_path でパス操作ができます。"
                )
                print(
                    "path_exists / path_kind で存在と種類、"
                    "touch_file / ensure_folder / delete_folder で"
                    "用意と削除、list_files_recursive / "
                    "folder_size / file_modified で入れ子と大きさと"
                    "更新日時、replace_extension / path_parts / "
                    "normalize_path / relative_path でパスの"
                    "付け替えと整えができます。"
                )
                print(
                    "path_ancestors / path_depth で親フォルダと"
                    "深さ、path_extensions / strip_extensions で"
                    "拡張子の分解と取り除き、is_relative_path / "
                    "is_hidden_path / has_extension で判定、"
                    "is_same_path / is_path_inside / common_path で"
                    "比較、with_path_name / add_path_suffix で"
                    "名前の整理ができます。"
                )
                print(
                    "absolute_path / split_path / is_path_root で"
                    "パスの絶対化と分解、with_path_folder / "
                    "add_path_prefix で置き場所と名前の付け替え、"
                    "list_folders / list_regular_files で種類別の一覧、"
                    "is_empty_folder / is_empty_file / "
                    "is_symlink_path / read_link で空とリンクの確認、"
                    "newest_file / largest_file で新しい・大きい"
                    "ファイルの選択ができます。"
                )
                print(
                    "is_valid_file_name / is_readable_path / "
                    "is_writable_path で名前と読み書きの判定、"
                    "ensure_extension / remove_extension / "
                    "with_path_stem / expand_home_path で名前と"
                    "パスの変換、current_folder / home_folder で"
                    "フォルダの取得、list_files_with_extension / "
                    "count_entries で拡張子別の一覧と件数、"
                    "oldest_file / smallest_file で古い・小さい"
                    "ファイルの選択ができます。"
                )
                print(
                    "is_executable_path / is_broken_symlink / "
                    "is_same_entry で実行可否とリンクと同一実体の"
                    "判定、sanitize_file_name / contract_home_path / "
                    "lower_path_extension / upper_path_extension / "
                    "unique_path で名前とパスの変換、"
                    "list_hidden_entries / list_symlinks で隠しものと"
                    "リンクの一覧、count_files / count_folders / "
                    "extension_counts で種類別・拡張子別の件数が"
                    "分かります。"
                )
                print(
                    "is_regular_file / is_regular_folder で通常の"
                    "ファイル・フォルダか、is_newer_file / "
                    "is_larger_file で新しい・大きいファイルかの"
                    "判定、has_same_extension / has_same_folder で"
                    "拡張子と置き場所の一致、parent_path / "
                    "insert_path_part / remove_path_part / "
                    "replace_path_part で親フォルダと部分の編集、"
                    "count_hidden_entries / count_symlinks / "
                    "total_file_size で隠しものとリンクの件数と"
                    "直下のファイルの大きさの合計が分かります。"
                )
                print(
                    "is_older_file / is_smaller_file で古い・小さい"
                    "ファイルか、has_same_name / is_path_ancestor で"
                    "名前の一致と祖先関係の判定、path_part / "
                    "drop_first_path_part / drop_last_path_part / "
                    "reverse_path_parts / take_path_parts で部分の"
                    "取り出しと編集、list_empty_files / "
                    "count_empty_files / average_file_size / "
                    "extension_total_sizes で空ファイルと直下の"
                    "大きさの集計が分かります。"
                )
                print(
                    "has_same_stem / is_path_descendant で名前の芯の"
                    "一致と子孫関係の判定、is_same_size_file / "
                    "is_same_age_file で大きさと更新日時の一致の"
                    "判定、take_last_path_parts / drop_path_parts / "
                    "drop_last_path_parts / slice_path_parts で"
                    "部分の抽出と取り除き、move_path_part / "
                    "swap_path_parts で部分の移動と入れ替え、"
                    "list_nonempty_files / count_nonempty_files / "
                    "median_file_size で空でないファイルと直下の"
                    "大きさの中央値が分かります。"
                )
                print(
                    "is_path_child / is_path_parent / "
                    "is_same_path_depth で直下の子・直接の親・"
                    "深さの一致の判定、first_path_part / "
                    "last_path_part / center_path_parts で部分の"
                    "抽出、duplicate_path_part / "
                    "rotate_path_parts / sort_path_parts / "
                    "unique_path_parts で部分の編集、"
                    "list_larger_files / count_larger_files / "
                    "extension_average_sizes で直下の大きさの"
                    "集計が分かります。"
                )
                print(
                    "first_half_path_parts / "
                    "second_half_path_parts / "
                    "even_index_path_parts / "
                    "odd_index_path_parts で部分の抽出、"
                    "remove_shortest_path_part / "
                    "remove_longest_path_part / "
                    "sort_range_path_parts / "
                    "rotate_range_path_parts で部分の編集、"
                    "path_parts_between_lengths / "
                    "count_path_parts_between / "
                    "count_distinct_path_parts / "
                    "list_smaller_files / count_smaller_files で"
                    "部分と直下の大きさの集計が分かります。"
                )
                print(
                    "first_third_path_parts / "
                    "middle_third_path_parts / "
                    "last_third_path_parts で部分の抽出、"
                    "drop_shortest_path_parts / "
                    "drop_longest_path_parts / "
                    "keep_shortest_path_parts / "
                    "keep_longest_path_parts / "
                    "reverse_sort_range_path_parts で部分の編集、"
                    "adjacent_path_part_length_differences / "
                    "count_path_parts_longer_than / "
                    "count_path_parts_shorter_than / "
                    "list_files_between_sizes / "
                    "count_files_between_sizes で部分と直下の"
                    "大きさの集計が分かります。"
                )
                print(
                    "first_quarter_path_parts / "
                    "second_quarter_path_parts / "
                    "third_quarter_path_parts / "
                    "fourth_quarter_path_parts で部分の抽出、"
                    "count_path_parts_at_least_length / "
                    "count_path_parts_at_most_length / "
                    "path_parts_longer_than / "
                    "path_parts_shorter_than / "
                    "adjacent_path_part_length_maxima / "
                    "adjacent_path_part_length_minima / "
                    "adjacent_path_part_length_averages / "
                    "list_files_at_least_size / "
                    "count_files_at_least_size で部分と直下の"
                    "大きさの集計が分かります。"
                )
                print(
                    "first_fifth_path_parts / "
                    "second_fifth_path_parts / "
                    "third_fifth_path_parts / "
                    "fourth_fifth_path_parts / "
                    "fifth_fifth_path_parts で部分の抽出、"
                    "path_parts_at_least_length / "
                    "path_parts_at_most_length / "
                    "path_parts_exactly_length / "
                    "count_path_parts_exactly_length / "
                    "adjacent_path_part_length_sums / "
                    "list_files_at_most_size / "
                    "count_files_at_most_size / "
                    "list_files_exactly_size / "
                    "count_files_exactly_size で部分と直下の"
                    "大きさの集計が分かります。"
                )
                print(
                    "first_sixth_path_parts / "
                    "second_sixth_path_parts / "
                    "third_sixth_path_parts / "
                    "fourth_sixth_path_parts / "
                    "fifth_sixth_path_parts / "
                    "sixth_sixth_path_parts で部分の抽出、"
                    "path_parts_not_exactly_length / "
                    "count_path_parts_not_exactly_length / "
                    "shortest_path_part_length / "
                    "longest_path_part_length / "
                    "adjacent_path_part_length_products / "
                    "list_files_not_exactly_size / "
                    "count_files_not_exactly_size で部分と直下の"
                    "大きさの集計が分かります。"
                )
                print(
                    "parse_csv(文字列) / to_csv(行のリスト) と、"
                    "見出し行を使う parse_csv_records / "
                    "to_csv_records で CSV を読み書きできます。"
                    '区切り文字は 2 番目の引数で指定でき（";" や'
                    '"tab"）、is_valid_csv(文字列) で検証、'
                    "csv_header(文字列) で見出しが分かります。"
                )
                print(
                    "is_valid_json(文字列) で JSON の検証、"
                    "format_json(文字列) / to_json_pretty(値) で"
                    "字下げした整形（幅は 0 から 8、省略時 2）、"
                    "minify_json(文字列) で空白の圧縮、"
                    "parse_json_lines(文字列) / "
                    "to_json_lines(リスト) で 1 行 1 件の"
                    "JSON Lines を読み書きできます。"
                )
                print(
                    "is_valid_json_lines(文字列) で JSON Lines の"
                    "検証、sort_json(文字列) / to_json_sorted(値) で"
                    "キーを並び替えた JSON、json_keys(文字列) で"
                    "辞書の JSON のキー、csv_shape(文字列) で CSV の"
                    "行数と列数、csv_to_json(文字列) / "
                    "json_to_csv(文字列) で JSON と CSV の変換、"
                    "parse_query_string / to_query_string でクエリ"
                    "文字列、parse_key_values / to_key_values で"
                    "キーと値の行、parse_markdown_table / "
                    "to_markdown_table で Markdown 表を読み書き"
                    "できます。"
                )
                print(
                    "is_valid_query_string / is_valid_key_values / "
                    "is_valid_markdown_table / is_valid_ini で"
                    "検証、parse_ini / to_ini で INI の読み書き、"
                    "json_lines_to_json / json_to_json_lines で "
                    "JSON Lines と JSON の変換、"
                    "csv_to_markdown_table / "
                    "markdown_table_to_csv で CSV と Markdown 表の"
                    "変換、format_csv で CSV の整形、"
                    "sort_csv(文字列, 列) で見出しの列による"
                    "並び替え、json_depth(値) で入れ子の深さが"
                    "分かります。"
                )
                print(
                    "parse_toml / to_toml で TOML の読み書き、"
                    "is_valid_toml で検証、ini_to_json / "
                    "json_to_ini で INI と JSON の変換、"
                    "key_values_to_json / json_to_key_values で"
                    "キーと値の行と JSON の変換、format_ini / "
                    "sort_ini / sort_key_values / "
                    "format_query_string で整形と並び替え、"
                    "csv_column(文字列, 列) で CSV の列の"
                    "取り出し、markdown_table_shape で "
                    "Markdown 表の形が分かります。"
                )
                print(
                    "toml_to_json / json_to_toml で TOML と JSON、"
                    "query_string_to_json / json_to_query_string で"
                    "クエリ文字列と JSON、markdown_table_to_json / "
                    "json_to_markdown_table で Markdown 表と JSON の"
                    "変換、format_toml / sort_toml / "
                    "format_markdown_table / sort_markdown_table で"
                    "整形と並び替え、markdown_table_column で列の"
                    "取り出し、transpose_csv で CSV の転置、"
                    "reverse_csv_rows で行の逆順ができます。"
                )
                print(
                    "ini_to_toml / toml_to_ini で INI と TOML、"
                    "query_string_to_key_values / "
                    "key_values_to_query_string でクエリ文字列と"
                    "キーと値の行の変換、format_key_values / "
                    "format_json_lines / sort_json_lines で整形と"
                    "並び替え、transpose_markdown_table / "
                    "reverse_markdown_table_rows / "
                    "reverse_csv_columns で表の転置と逆順、"
                    "count_csv_rows / count_markdown_table_rows / "
                    "ini_sections で集計ができます。"
                )
                print(
                    "csv_to_json_lines / json_lines_to_csv で CSV と "
                    "JSON Lines、markdown_table_to_json_lines / "
                    "json_lines_to_markdown_table で Markdown 表と "
                    "JSON Lines、ini_to_csv / csv_to_ini で INI と "
                    "CSV の変換、reverse_json_lines / "
                    "reverse_key_values / reverse_query_string で"
                    "順序の逆転、count_json_lines / count_ini_keys / "
                    "ini_key_counts / toml_keys で集計ができます。"
                )
                print(
                    "key_values_to_csv / csv_to_key_values で"
                    "キーと値の行と CSV、query_string_to_csv / "
                    "csv_to_query_string でクエリ文字列と CSV、"
                    "ini_to_json_lines / json_lines_to_ini で INI と "
                    "JSON Lines の変換、json_lines_keys / "
                    "markdown_table_header でキーと見出しの"
                    "取り出し、count_csv_columns / "
                    "count_markdown_table_columns / "
                    "count_ini_sections / count_toml_keys / "
                    "toml_sections で集計ができます。"
                )
                print(
                    "key_values_to_json_lines / "
                    "json_lines_to_key_values でキーと値の行と "
                    "JSON Lines、query_string_to_json_lines / "
                    "json_lines_to_query_string でクエリ文字列と "
                    "JSON Lines、toml_to_csv / csv_to_toml で "
                    "TOML と CSV の変換、query_string_keys / "
                    "key_values_keys / toml_section_keys / "
                    "json_lines_values でキーと値の取り出し、"
                    "count_query_string_pairs / count_key_values / "
                    "count_toml_sections で集計ができます。"
                )
                print(
                    "ini_to_markdown_table / "
                    "markdown_table_to_ini で INI と Markdown 表、"
                    "toml_to_markdown_table / "
                    "markdown_table_to_toml で TOML と "
                    "Markdown 表、key_values_to_markdown_table / "
                    "markdown_table_to_key_values でキーと値の行と "
                    "Markdown 表、query_string_to_markdown_table / "
                    "markdown_table_to_query_string で"
                    "クエリ文字列と Markdown 表、"
                    "toml_to_json_lines / json_lines_to_toml で "
                    "TOML と JSON Lines の変換、"
                    "ini_section_keys でキーの取り出し、"
                    "toml_key_counts / count_toml_entries で"
                    "集計ができます。"
                )
                print(
                    "key_values_to_toml / toml_to_key_values で"
                    "キーと値の行と平らな TOML、"
                    "query_string_to_toml / "
                    "toml_to_query_string でクエリ文字列と"
                    "平らな TOML の変換、ini_section_values / "
                    "toml_section_values / query_string_values / "
                    "key_values_values で値の取り出し、"
                    "first_third_json_lines / "
                    "middle_third_json_lines / "
                    "last_third_json_lines で JSON Lines の "
                    "3 等分、reverse_sort_range_json_lines で"
                    "範囲の中だけの降順、"
                    "adjacent_json_line_length_differences で"
                    "隣り合う件の長さの差が分かります。"
                )
                print(
                    "pattern_matches(文字列, パターン) で正規表現の"
                    "一致確認、pattern_find / pattern_find_all / "
                    "pattern_groups で取り出し、pattern_replace で"
                    "置換、pattern_split で分割ができます。"
                )
                print(
                    "pattern_count で一致の数、pattern_find_last / "
                    "pattern_position / pattern_last_position で最後の"
                    "一致と位置、pattern_groups_all / "
                    "pattern_named_groups でグループの全件と名前付き、"
                    "pattern_replace_first / pattern_replace_times / "
                    "pattern_remove で回数を限った置換と取り除き、"
                    "pattern_split_limit で件数を限った分割、"
                    "pattern_escape で文字そのものの形への変換、"
                    "is_valid_pattern(パターン) で検証ができます。"
                )
                print(
                    "pattern_starts_with / pattern_ends_with で"
                    "先頭・末尾の一致、pattern_matches_empty で"
                    "空の文字列への一致、pattern_find_from で"
                    "位置を指定した取り出し、pattern_positions / "
                    "pattern_spans で位置と範囲、"
                    "pattern_named_groups_all で名前付きグループの"
                    "全件、pattern_group でグループ 1 件、"
                    "pattern_lines_matching で一致する行、"
                    "pattern_split_keep で区切りを残す分割、"
                    "pattern_replace_last で最後の一致、"
                    "pattern_replace_group でグループだけ、"
                    "pattern_mask で伏せ字への置換ができます。"
                )
                print(
                    "pattern_matches_at で位置を指定した一致、"
                    "pattern_any_line_matches / "
                    "pattern_all_lines_match で行ごとの判定、"
                    "pattern_group_count / pattern_group_names で"
                    "グループの個数と名前、pattern_before / "
                    "pattern_after で一致の前後、"
                    "pattern_group_all でグループの全件、"
                    "pattern_find_nth で n 番目の一致、"
                    "pattern_replace_nth で n 番目の置換、"
                    "pattern_remove_first / pattern_remove_last で"
                    "最初・最後の取り除き、pattern_wrap_matches で"
                    "一致を囲む置換ができます。"
                )
                print(
                    "pattern_longest_match / "
                    "pattern_shortest_match で最長・最短の一致、"
                    "pattern_unique_matches で重複を除いた一致、"
                    "pattern_match_lengths / "
                    "pattern_total_match_length / "
                    "pattern_match_ratio で長さの集計と割合、"
                    "pattern_lines_without_matching で一致しない行、"
                    "pattern_join_matches で一致のつなぎ、"
                    "pattern_remove_nth で n 番目の取り除き、"
                    "pattern_find_all_from / pattern_count_from で"
                    "位置からの全件と件数、pattern_group_span で"
                    "グループの範囲、pattern_has_group で"
                    "グループの有無が分かります。"
                )
                print(
                    "pattern_take_matches / "
                    "pattern_drop_matches で件数を限った抽出、"
                    "pattern_matches_between で範囲の抽出、"
                    "pattern_remove_between / "
                    "pattern_replace_between で範囲の取り除きと"
                    "置換、pattern_match_frequencies / "
                    "pattern_most_common_match / "
                    "pattern_least_common_match で出現回数の集計、"
                    "pattern_count_lines_matching / "
                    "pattern_count_lines_without_matching で"
                    "行の件数、pattern_first_line_matching / "
                    "pattern_last_line_matching で最初・最後の行、"
                    "pattern_group_spans_all でグループの範囲の"
                    "全件が分かります。"
                )
                print(
                    "pattern_has_at_least / pattern_has_at_most / "
                    "pattern_has_exactly で件数の判定、"
                    "pattern_sort_matches / "
                    "pattern_reverse_matches で一致の並び替えと逆順、"
                    "pattern_matches_min_length / "
                    "pattern_matches_max_length で長さでの抽出、"
                    "pattern_gaps / pattern_gap_lengths で一致の間の"
                    "部分とその長さ、pattern_before_last / "
                    "pattern_after_last で最後の一致の前後、"
                    "pattern_named_group_all で名前付きグループの"
                    "全件、pattern_remove_lines_matching で一致する"
                    "行の取り除きができます。"
                )
                print(
                    "pattern_matches_are_unique / "
                    "pattern_all_matches_same で一致の重複と"
                    "同一の判定、pattern_longest_matches / "
                    "pattern_shortest_matches で最長・最短の"
                    "全件、pattern_matches_of_length / "
                    "pattern_matches_containing / "
                    "pattern_matches_starting_with / "
                    "pattern_matches_ending_with で長さ・部分・"
                    "接頭辞・接尾辞での抽出、pattern_mask_first / "
                    "pattern_mask_last で最初・最後の一致の"
                    "マスク、pattern_remove_lines_without_matching "
                    "で一致しない行の取り除き、"
                    "pattern_line_numbers_matching で一致する"
                    "行番号、pattern_average_match_length で"
                    "一致の長さの平均が分かります。"
                )
                print(
                    "pattern_has_empty_match / "
                    "pattern_has_nonempty_match で空の部分への"
                    "一致と空でない一致の判定、"
                    "pattern_matches_not_containing / "
                    "pattern_matches_not_starting_with / "
                    "pattern_matches_not_ending_with で合わない"
                    "一致の抽出、pattern_count_unique_matches で"
                    "種類数、pattern_median_match_length で長さの"
                    "中央値、pattern_first_match_length / "
                    "pattern_last_match_length で最初・最後の長さ、"
                    "pattern_line_numbers_without_matching で"
                    "一致しない行番号、pattern_mask_nth で"
                    "n 番目の一致のマスク、"
                    "pattern_wrap_first_match / "
                    "pattern_wrap_last_match で最初・最後の"
                    "一致の囲みができます。"
                )
                print(
                    "pattern_center_matches / "
                    "pattern_every_nth_match / "
                    "pattern_matches_length_between / "
                    "pattern_nth_from_end_match で中央・"
                    "n 個おき・長さの範囲・後ろからの抽出、"
                    "pattern_reverse_each_match / "
                    "pattern_sort_matches_by_length で一致ごとの"
                    "反転と長さ順の並び替え、"
                    "pattern_wrap_nth_match / "
                    "pattern_mask_between で n 番目の囲みと"
                    "範囲のマスク、"
                    "pattern_count_empty_matches / "
                    "pattern_count_nonempty_matches で空・空でない"
                    "一致の件数、pattern_max_match_length / "
                    "pattern_min_match_length で長さの最大・最小、"
                    "pattern_total_gap_length で間の部分の長さの"
                    "合計が分かります。"
                )
                print(
                    "pattern_first_half_matches / "
                    "pattern_second_half_matches / "
                    "pattern_even_index_matches / "
                    "pattern_odd_index_matches / "
                    "pattern_matches_longer_than / "
                    "pattern_matches_shorter_than で前半・後半・"
                    "偶数位置・奇数位置・長さより長い／短い一致の"
                    "抽出、pattern_upper_each_match / "
                    "pattern_lower_each_match で一致ごとの大文字化・"
                    "小文字化、"
                    "pattern_sort_matches_by_length_desc で長さの"
                    "降順の並び替え、pattern_match_length_range "
                    "で長さの幅、pattern_longest_gap_length / "
                    "pattern_shortest_gap_length / "
                    "pattern_average_gap_length で間の部分の長さの"
                    "最大・最小・平均が分かります。"
                )
                print(
                    "pattern_first_third_matches / "
                    "pattern_middle_third_matches / "
                    "pattern_last_third_matches で一致の 3 等分、"
                    "pattern_drop_shortest_matches / "
                    "pattern_drop_longest_matches / "
                    "pattern_keep_shortest_matches / "
                    "pattern_keep_longest_matches で短い・長い"
                    "一致の取り除きと保持、"
                    "pattern_adjacent_match_length_differences で"
                    "隣り合う一致の長さの差、"
                    "pattern_reverse_sort_range_matches で範囲の"
                    "中だけの降順、"
                    "pattern_count_matches_longer_than / "
                    "pattern_count_matches_shorter_than で境界より"
                    "長い・短い一致の件数、"
                    "pattern_gap_length_range / "
                    "pattern_median_gap_length で間の部分の長さの"
                    "幅と中央値が分かります。"
                )
                print(
                    "hash_sha256(文字列) / hash_sha512(文字列) で"
                    "ハッシュ、encode_base64 / decode_base64、"
                    "encode_hex / decode_hex、encode_url / "
                    "decode_url で符号化と復号ができます。"
                    "hash_sha384、checksum_crc32 / "
                    "checksum_adler32、is_valid_base64 / "
                    "is_valid_hex / is_valid_url_encoded で検証、"
                    "encode_base64_url / decode_base64_url、"
                    "base64_to_hex / hex_to_base64、encode_html / "
                    "decode_html で変換、hash_matches(文字列, "
                    "ハッシュ値) で比較ができます。"
                )
                print(
                    "hash_sha224 / hash_sha3_256 / "
                    "hash_sha3_512 で別の方式のハッシュ、"
                    "is_valid_base64_url / is_valid_base32 で検証、"
                    "encode_base32 / decode_base32、"
                    "base64_to_base64_url / "
                    "base64_url_to_base64 / hex_to_base64_url / "
                    "base64_url_to_hex で形の変換、"
                    "encode_url_plus / decode_url_plus で空白を "
                    "+ にする URL 符号化、checksum_matches(文字列, "
                    "数[, 種類]) でチェックサムの比較、"
                    "hash_matches の 3 つ目の引数で方式の指定が"
                    "できます。"
                )
                print(
                    "hash_sha3_224 / hash_sha3_384 / "
                    "hash_blake2s / hash_blake2b で別の方式の"
                    "ハッシュ、encode_base85 / decode_base85 / "
                    "is_valid_base85 で Base85、"
                    "encode_base32_hex / decode_base32_hex / "
                    "is_valid_base32_hex で Base32hex、"
                    "base32_to_hex / hex_to_base32 で形の変換、"
                    "is_valid_hash(ハッシュ値[, 方式]) で"
                    "ハッシュ値の形の検証ができます。"
                )
                print(
                    "hash_sha512_224 / hash_sha512_256 で"
                    "切り詰めた SHA-512 のハッシュ、"
                    "encode_ascii85 / decode_ascii85 / "
                    "is_valid_ascii85 で Ascii85、"
                    "base32_hex_to_hex / hex_to_base32_hex / "
                    "base85_to_hex / hex_to_base85 で形の変換、"
                    "encode_quoted_printable / "
                    "decode_quoted_printable でメール向けの符号化、"
                    "hmac_sha256(文字列, 鍵) / "
                    "hmac_sha512(文字列, 鍵) で鍵付きの"
                    "ハッシュができます。"
                )
                print(
                    "hmac_sha224 / hmac_sha384 / "
                    "hmac_sha3_256 / hmac_sha3_512 で別の方式の"
                    "鍵付きハッシュ、hmac_matches(文字列, 鍵, "
                    "値[, 方式]) で照合、ascii85_to_hex / "
                    "hex_to_ascii85 / quoted_printable_to_hex / "
                    "hex_to_quoted_printable で形の変換、"
                    "is_valid_quoted_printable で検証、"
                    "encode_punycode / decode_punycode / "
                    "is_valid_punycode で Punycode との往復と"
                    "検証ができます。"
                )
                print(
                    "hmac_sha3_224 / hmac_sha3_384 / "
                    "hmac_sha512_224 / hmac_sha512_256 で別の"
                    "方式の鍵付きハッシュ、encode_base58 / "
                    "decode_base58 / is_valid_base58 で Base58、"
                    "encode_z85 / decode_z85 / is_valid_z85 で "
                    "Z85、base58_to_hex / hex_to_base58 / "
                    "z85_to_hex / hex_to_z85 で形の変換が"
                    "できます。"
                )
                print(
                    "hash_shake128(文字列[, バイト数]) / "
                    "hash_shake256(文字列[, バイト数]) で長さを"
                    "指定できるハッシュ、hmac_blake2s / "
                    "hmac_blake2b で BLAKE2 の鍵付きハッシュ、"
                    "encode_base45 / decode_base45 / "
                    "is_valid_base45 で Base45、encode_base62 / "
                    "decode_base62 / is_valid_base62 で Base62、"
                    "base45_to_hex / hex_to_base45 / "
                    "base62_to_hex / hex_to_base62 で形の変換が"
                    "できます。"
                )
                print(
                    "checksum_fnv1a_32 / checksum_fnv1a_64 / "
                    "checksum_djb2 で別のチェックサム、"
                    "encode_base32_crockford / "
                    "decode_base32_crockford / "
                    "is_valid_base32_crockford で Crockford "
                    "Base32、encode_base36 / decode_base36 / "
                    "is_valid_base36 で Base36、"
                    "base32_crockford_to_hex / "
                    "hex_to_base32_crockford / base36_to_hex / "
                    "hex_to_base36 で形の変換ができます。"
                )
                print(
                    "hash_md5 / hash_sha1 で古い方式の"
                    "ハッシュ（改ざん防止には使えない）、"
                    "checksum_fnv1_32 / checksum_fnv1_64 / "
                    "checksum_sdbm で別のチェックサム、"
                    "encode_base91 / decode_base91 / "
                    "is_valid_base91 で Base91、encode_uu / "
                    "decode_uu / is_valid_uu で uuencode、"
                    "base91_to_hex / hex_to_base91 で形の変換が"
                    "できます。"
                )
                print(
                    "hmac_md5 / hmac_sha1 で古い方式の"
                    "鍵付きハッシュ（改ざん防止には使えない）、"
                    "checksum_jenkins_32 / checksum_bkdr / "
                    "checksum_crc32c で別のチェックサム、"
                    "encode_xx / decode_xx / is_valid_xx で "
                    "xxencode、encode_utf7 / decode_utf7 / "
                    "is_valid_utf7 で UTF-7、xx_to_hex / "
                    "hex_to_xx で形の変換ができます。"
                )
                print(
                    "checksum_elf / checksum_ap / checksum_js で"
                    "別のチェックサム、uu_to_hex / hex_to_uu で"
                    "形の変換、encode_caesar / decode_caesar で"
                    "シーザー暗号、encode_atbash / decode_atbash で"
                    "アトバシュ暗号、encode_morse / decode_morse / "
                    "is_valid_morse でモールス信号、checksum_luhn で"
                    "数字の並びの確認ができます。"
                )
                print(
                    "random_decimal() で 0 以上 1 未満の小数、"
                    "random_decimal_between(下限, 上限) で範囲の小数、"
                    "random_choice(list) で 1 つ選択、"
                    "random_sample(list, 個数) で重複なしの抽出、"
                    "random_shuffle(list) で並び替え、"
                    "weighted_choice(list, 重み) で重み付きの抽選、"
                    "random_choices(list, 個数) で復元抽出、"
                    "random_chance(確率) で確率判定、"
                    "random_normal(平均, 標準偏差) / "
                    "random_triangular(下限, 上限[, 最頻値]) / "
                    "random_exponential(平均) / "
                    "random_poisson(平均) / "
                    "random_binomial(回数, 確率) / "
                    "random_geometric(確率) で分布、"
                    "roll_dice(個数, 面数) でサイコロ、"
                    "random_lottery(個数, 最大値) で宝くじ式の抽選、"
                    "random_walk(歩数) でランダムウォーク、"
                    "weighted_choices(list, 重み, 個数) で重み付きの"
                    "復元抽出、weighted_sample(list, 重み, 個数) で"
                    "重み付きの重複なし抽出、"
                    "random_partition(list, グループ数) で"
                    "グループ分け、random_derangement(list) で元の"
                    "位置に残らない並び替え、random_order(個数) で"
                    "位置の順列、random_lognormal(平均, 標準偏差) / "
                    "random_beta(α, β) / random_gamma(形, 尺度) / "
                    "random_weibull(形, 尺度) / "
                    "random_cauchy(位置, 尺度) / "
                    "random_laplace(位置, 尺度) / "
                    "random_negative_binomial(成功回数, 確率) / "
                    "random_hypergeometric(全体, 当たり, 引く個数) "
                    "で分布ができます。"
                    "random_student_t(自由度) / "
                    "random_chi_squared(自由度) / "
                    "random_f_distribution(自由度, 自由度) / "
                    "random_pareto(形, 尺度) / "
                    "random_rayleigh(尺度) / "
                    "random_gumbel(位置, 尺度) / "
                    "random_logistic(位置, 尺度) で分布、"
                    "random_multinomial(回数, 確率) で候補ごとの"
                    "回数、random_dirichlet(α) で合計が 1 の"
                    "割合、weighted_order(list, 重み) で重み付きの"
                    "順列、random_pairs(list) で 2 つずつの組、"
                    "random_rotation(list) で開始位置の回転、"
                    "random_interleave(list, list) で順序を保った"
                    "混ぜ合わせができます。"
                    "random_beta_prime(α, β) / "
                    "random_burr(形, 指数) / "
                    "random_frechet(形, 尺度) / "
                    "random_gompertz(形, 尺度) / "
                    "random_power(形) / "
                    "random_von_mises(平均の角度, 集中度) / "
                    "random_inverse_gaussian(平均, 形) で分布、"
                    "random_bernoulli(確率) で成功 1・失敗 0、"
                    "random_rademacher() で -1 / 1、"
                    "random_subset(list[, 確率]) で各要素を残すか"
                    "決めた部分集合、random_cut(list) で前後への"
                    "切り分け、random_adjacent_swap(list) で隣り合う"
                    "1 組の入れ替え、random_reverse_segment(list) で"
                    "連続した部分の逆順ができます。"
                    "random_half_normal(尺度) / "
                    "random_half_cauchy(尺度) / "
                    "random_maxwell(尺度) / "
                    "random_nakagami(形, 尺度) / "
                    "random_rice(ずれ, 尺度) / "
                    "random_levy(位置, 尺度) で分布、"
                    "random_log_series(確率) / "
                    "random_zipf(指数) で 1 以上の整数、"
                    "random_swap(list) で 2 か所の入れ替え、"
                    "random_move(list) で 1 つの要素の移動、"
                    "random_insert(list, 値) で差し込み、"
                    "random_remove(list) で 1 つの取り除き、"
                    "random_groups(list, グループ数) で個数の"
                    "そろわないグループ分けができます。"
                    "random_kumaraswamy(α, β) / "
                    "random_arcsine(下限, 上限) / "
                    "random_wigner_semicircle(半径) / "
                    "random_truncated_normal(平均, 標準偏差, "
                    "下限, 上限) で分布、"
                    "random_yule_simon(形) / random_borel(平均) "
                    "で 1 以上の整数、"
                    "random_beta_binomial(回数, α, β) / "
                    "random_zero_inflated_poisson(確率, 平均) "
                    "で回数、"
                    "random_window(list, 大きさ) で連続した部分、"
                    "random_chunks(list, 個数) で順序を保った"
                    "切り分け、random_replace(list, 値) で"
                    "1 つの置き換え、random_duplicate(list) で"
                    "1 つの複製、random_shuffle_segment(list) で"
                    "連続した部分の並び替えができます。"
                    "random_erlang(形, 尺度) / "
                    "random_inverse_gamma(形, 尺度) / "
                    "random_lomax(形, 尺度) / "
                    "random_hypsecant(位置, 尺度) / "
                    "random_half_logistic(尺度) / "
                    "random_reciprocal(下限, 上限) で分布、"
                    "random_skellam(平均, 平均) で差の整数、"
                    "random_sibuya(θ) で 1 以上の整数、"
                    "random_prefix(list) / random_suffix(list) で"
                    "先頭・末尾からの抽出、"
                    "random_extract(list, 個数) で取り出した分と"
                    "残りの組、random_remove_many(list, 個数) で"
                    "取り除いた残り、"
                    "random_rotate_segment(list) で連続した部分の"
                    "回転ができます。"
                    "random_chi(自由度) / "
                    "random_log_logistic(形, 尺度) / "
                    "random_birnbaum_saunders(形, 尺度) / "
                    "random_raised_cosine(位置, 尺度) / "
                    "random_continuous_bernoulli(確率) / "
                    "random_irwin_hall(個数) / "
                    "random_bates(個数) で分布、"
                    "random_poisson_binomial(確率のリスト) で"
                    "成功した回数、"
                    "random_segment(list) で連続した部分、"
                    "random_drop_segment(list) で連続した部分を"
                    "取り除いた残り、"
                    "random_stride(list) で間隔ごとの取り出し、"
                    "random_reverse_prefix(list) / "
                    "random_reverse_suffix(list) で先頭・末尾の"
                    "逆順ができます。"
                    "random_exponential_power(形, 尺度) / "
                    "random_moyal(位置, 尺度) / "
                    "random_asymmetric_laplace(位置, 尺度, 偏り) / "
                    "random_hermite(平均, 平均) / "
                    "random_polya_aeppli(平均, 確率) / "
                    "random_neyman_type_a(平均, 内側の平均) / "
                    "random_discrete_uniform(下限, 上限) / "
                    "random_truncated_exponential(率, 下限, 上限) "
                    "で分布、"
                    "random_shuffle_prefix(list) / "
                    "random_shuffle_suffix(list) で先頭・末尾の"
                    "並び替え、"
                    "random_rotate_prefix(list) / "
                    "random_rotate_suffix(list) で先頭・末尾の"
                    "回転、"
                    "random_interleave_halves(list) で前半と後半の"
                    "交互の混ぜ合わせができます。"
                    "random_lindley(率) / "
                    "random_pert(下限, 最頻値, 上限) / "
                    "random_trapezoidal(下限, 左の最頻値, "
                    "右の最頻値, 上限) / "
                    "random_benford() / "
                    "random_discrete_weibull(残る割合, 形) / "
                    "random_discrete_laplace(確率) / "
                    "random_folded_normal(平均, 標準偏差) / "
                    "random_truncated_laplace(位置, 尺度, 下限, "
                    "上限) で分布、"
                    "random_shuffle_even(list) / "
                    "random_shuffle_odd(list) で偶数・奇数位置の"
                    "並び替え、"
                    "random_shuffle_pairs(list) で組ごとの"
                    "入れ替え、"
                    "random_permute_blocks(list, 大きさ) で塊同士の"
                    "並び替え、"
                    "random_tournament(list) で勝ち残りが"
                    "選べます。"
                    'seed(42) や seed("言葉") で種を固定できます。'
                )
                print(
                    "random_circular_uniform() で円周上の角度、"
                    "random_beta_geometric(α, β) / "
                    "random_exponential_logarithmic(確率, 率) / "
                    "random_galton_watson(平均, 世代数) / "
                    "random_compound_poisson(平均, 金額の平均) / "
                    "random_rounded_normal(平均, 標準偏差) / "
                    "random_delaporte(ポアソン平均, 成功回数, "
                    "確率) / "
                    "random_zero_inflated_negative_binomial"
                    "(0 の確率, 成功回数, 確率) で分布、"
                    "random_shuffle_blocks / "
                    "random_reverse_blocks / "
                    "random_rotate_blocks(list, 大きさ) で"
                    "塊の中だけの並び替え、"
                    "random_shuffle_triples(list) で 3 つずつの"
                    "組の中だけの並び替え、"
                    "random_knockout(list) で勝ち抜きの優勝が"
                    "選べます。"
                )
                print(
                    "merge_dicts(a, b) で辞書の結合、"
                    'get_or(dict, "キー", 既定値) で既定値付きの'
                    "取り出し、pick / omit でキーの絞り込み、"
                    "entries / from_entries で組のリストとの"
                    "変換ができます。"
                )
                print(
                    "first(list) / last(list) で先頭と末尾、"
                    "take / drop で切り取り、flatten(list) で"
                    "1 段の平ら化、chunk(list, 大きさ) で分割、"
                    "zip_lists(a, b) で対応付け、"
                    'pluck(list, "キー") で辞書リストから値を'
                    "集められます。元の値は変わりません。"
                )
                print(
                    "add_weeks / add_months / add_years(日付, 数) で"
                    "週・月・年の加減、months_between / "
                    "years_between(開始, 終了) で月・年の差、"
                    "weekday_number / is_weekend / is_leap_year / "
                    "days_in_month / start_of_month / end_of_month"
                    "で暦の確認ができます。"
                )
                print(
                    "weekday_short / is_weekday / date_text(日付) で"
                    "曜日の短縮・平日・日本語表記、day_of_year / "
                    "week_of_year / quarter(日付) で年内の位置、"
                    "start_of_week / end_of_week / start_of_year / "
                    "end_of_year(日付) で週・年の初めと終わり、"
                    "minutes_between / hours_between / "
                    "weeks_between(開始, 終了) で期間の長さ、"
                    "duration_text(秒数) で期間の日本語表記、"
                    "add_business_days(日付, 数) / "
                    "business_days_between(開始, 終了) で土日を"
                    "除く営業日の加減ができます。"
                )
                print(
                    "starts_with / ends_with(文字列, 部分) で先頭・"
                    "末尾の確認、count_text / find_text(文字列, 部分) "
                    "で出現回数と位置、take_text / drop_text"
                    "(文字列, 文字数) で先頭からの切り取り、"
                    "split_words(文字列) で単語への分割、"
                    "wrap_text(文字列, 幅) で折り返しができます。"
                )
                print(
                    "median(list) で中央値、mode / modes(list) で"
                    "最頻値、variance / standard_deviation(list) で"
                    "分散と標準偏差（sample_ の付く方は標本）、"
                    "quartiles(list) で四分位数、"
                    "percentile(list, 百分位) で百分位数、"
                    "minimum / maximum(list) で最小と最大が"
                    "求められます。"
                )
                print(
                    "value_range / interquartile_range(list) で"
                    "範囲と四分位範囲、mean_absolute_deviation / "
                    "median_absolute_deviation(list) で絶対偏差、"
                    "coefficient_of_variation(list) で変動係数、"
                    "geometric_mean / harmonic_mean / "
                    "root_mean_square(list) で幾何・調和・"
                    "二乗平均、trimmed_mean(list, 割合) で"
                    "刈り込み平均、deciles(list) で十分位数、"
                    "covariance / sample_covariance / "
                    "correlation(list, list) で共分散と相関が"
                    "求められます。"
                )
                print(
                    "skewness / excess_kurtosis(list) で歪度と"
                    "超過尖度、midrange / midhinge / "
                    "trimean(list) で中点系の代表値、"
                    "quintiles(list) で五分位数、ranks(list) で"
                    "順位、percentile_rank(list, 値) で百分位順位、"
                    "z_scores(list) で標準化、"
                    "winsorized_mean(list, 割合) でウィンザー化平均、"
                    "weighted_mean(list, 重み) で重み付き平均、"
                    "histogram_counts(list, 区間数) で区間ごとの"
                    "個数、iqr_outliers(list) で四分位範囲による"
                    "外れ値が求められます。"
                )
                print(
                    "moving_average(list, 窓の大きさ) で移動平均、"
                    "exponential_moving_average(list, 重み) で"
                    "指数移動平均、linear_slope / "
                    "linear_intercept(list, list) で回帰直線の"
                    "傾きと切片、r_squared(list, list) で"
                    "当てはまりの割合、spearman_correlation"
                    "(list, list) で順位相関、gini_coefficient"
                    "(list) で分布の偏り、shannon_entropy(list) で"
                    "散らばり、standard_error(list) で標準誤差、"
                    "pooled_standard_deviation(list, list) で"
                    "まとめた標準偏差、cohens_d(list, list) で"
                    "平均の差の効果量、dense_ranks / "
                    "competition_ranks(list) で同点の順位が"
                    "求められます。"
                )
                print(
                    "cumulative_average(list) で累積平均、"
                    "five_number_summary(list) で五数要約、"
                    "quartile_deviation(list) で四分位偏差、"
                    "bowley_skewness / median_skewness(list) で"
                    "歪み、herfindahl_index / "
                    "simpson_diversity(list) で集中度と多様さ、"
                    "top_share(list, 個数) で上位の割合、"
                    "kendall_tau(list, list) で順位相関、"
                    "mann_whitney_u / cliffs_delta(list, list) で"
                    "2 つの集まりの大小、hedges_g(list, list) で"
                    "補正した効果量、linear_predict(list, list, 値) で"
                    "回帰直線による予測が求められます。"
                )
                print(
                    "cumulative_product / cumulative_maximum / "
                    "cumulative_minimum(list) で累積の積・最大・"
                    "最小、successive_differences(list) で隣り合う"
                    "値の差、bottom_share(list, 個数) で下位の"
                    "割合、relative_frequencies(list) で値ごとの"
                    "割合、dot_product(list, list) で内積、"
                    "euclidean_distance / manhattan_distance"
                    "(list, list) で距離、cosine_similarity"
                    "(list, list) で向きの近さ、weighted_variance / "
                    "weighted_standard_deviation(list, 重み) で"
                    "重み付き分散と標準偏差、glass_delta"
                    "(list, list) で対照群の標準偏差で割る効果量が"
                    "求められます。"
                )
                print(
                    "rolling_sum / rolling_minimum / "
                    "rolling_maximum / rolling_median"
                    "(list, 窓の大きさ) で移動集計、"
                    "quantiles(list, 分ける数) で等分する境目、"
                    "min_max_normalize(list) で最小 0・最大 1 の"
                    "正規化、robust_z_scores(list) で外れ値に"
                    "強い標準化、"
                    "quartile_coefficient_of_dispersion(list) で"
                    "四分位数の散らばり、mean_difference(list) で"
                    "組ごとの差の平均、weighted_median"
                    "(list, 重み) で重み付き中央値、"
                    "chebyshev_distance / minkowski_distance"
                    "(list, list[, 指数]) で距離、"
                    "theil_sen_slope(list, list) で外れ値に強い"
                    "傾き、gamma_correlation(list, list) で"
                    "同点を数えない順位相関が求められます。"
                )
                print(
                    "power_mean(list, 指数) でべき平均、"
                    "contraharmonic_mean(list) で二乗和を合計で"
                    "割る平均、interquartile_mean / "
                    "olympic_mean(list) で両端を取り除いた平均、"
                    "octiles(list) で八分位数、"
                    "interdecile_range(list) で中央 80% の幅、"
                    "kelly_skewness / moors_kurtosis(list) で"
                    "百分位数の歪みと尖り、"
                    "cumulative_frequencies(list) で値ごとの"
                    "累積割合、lorenz_curve(list) で偏りの曲線、"
                    "kolmogorov_smirnov_statistic / "
                    "wasserstein_distance(list, list) で分布の"
                    "距離、common_language_effect_size"
                    "(list, list) で大小の割合が求められます。"
                )
                print(
                    "frequency_table(list) で値ごとの個数、"
                    "mode_count(list) で最頻値の個数、"
                    "percentage_below / percentage_above"
                    "(list, 境界) で境界より小さい・大きい割合、"
                    "percentage_between(list, 下限, 上限) で"
                    "範囲に入る割合、trimmed_values / "
                    "winsorized_values(list, 割合) で両端を"
                    "取り除いた・寄せた値、rolling_variance / "
                    "rolling_standard_deviation / rolling_range"
                    "(list, 窓の大きさ) で移動するばらつき、"
                    "cumulative_variance / "
                    "cumulative_standard_deviation(list) で累積の"
                    "ばらつき、hoover_index(list) で均等に"
                    "するために移す割合が求められます。"
                )
                print(
                    "atkinson_index(list, 不平等回避度) / "
                    "theil_index(list) / palma_ratio(list) で"
                    "不平等、percentile_ratio(list, 高い側, "
                    "低い側) で百分位数の比、"
                    "relative_mean_deviation / "
                    "index_of_dispersion(list) で相対的な"
                    "ばらつき、pearson_mode_skewness(list) で"
                    "平均と最頻値の差による歪み、"
                    "hodges_lehmann_estimator / shorth_mean"
                    "(list) で外れ値に強い代表値、"
                    "autocorrelation(list, ずらす数) / "
                    "durbin_watson_statistic(list) で並びの"
                    "関係、weighted_moving_average(list, "
                    "窓の大きさ) で新しい値ほど重い移動平均、"
                    "cumulative_median(list) で累積中央値が"
                    "求められます。"
                )
                print(
                    "interpercentile_range(list, 高い側, 低い側) "
                    "で百分位数の差、decile_ratio / "
                    "quartile_ratio(list) で十分位数・四分位数"
                    "の比、coefficient_of_quartile_variation / "
                    "coefficient_of_range_variation(list) で"
                    "相対的な散らばり、trimmed_variance / "
                    "winsorized_variance / "
                    "trimmed_standard_deviation(list, 割合) で"
                    "両端を除いた・寄せたばらつき、"
                    "qn_scale_estimator / sn_scale_estimator"
                    "(list) で外れ値に強い尺度、"
                    "normalized_entropy(list) / "
                    "renyi_entropy(list, 次数) / "
                    "effective_number_of_species(list) で割合"
                    "の散らばりが求められます。"
                )
                print(
                    "winsorized_standard_deviation / "
                    "trimmed_sample_variance / "
                    "trimmed_sample_standard_deviation / "
                    "winsorized_sample_variance / "
                    "winsorized_sample_standard_deviation"
                    "(list, 割合) で両端を除いた・寄せた"
                    "標本のばらつき、"
                    "normalized_median_absolute_deviation / "
                    "shamos_scale_estimator / "
                    "biweight_location / "
                    "biweight_midvariance(list) で外れ値に"
                    "強い尺度と代表値、tsallis_entropy / "
                    "hill_number(list, 次数) / "
                    "inverse_simpson_index / "
                    "berger_parker_index(list) で割合の"
                    "散らばりが求められます。"
                )
                print(
                    "divide_trunc(a, b) で 0 の側へ切り捨てる除算、"
                    "sign(数値) で符号、clamp(値, 下限, 上限) で"
                    "範囲への収め、between(値, 下限, 上限) で"
                    "範囲の確認、lerp(開始, 終了, 割合) で線形補間、"
                    "inverse_lerp / map_range で割合と範囲の変換、"
                    "gcd / lcm(a, b) で最大公約数と最小公倍数、"
                    "is_even / is_odd(整数) で偶奇、"
                    "round_to(数値, 桁数) で桁数を指定した"
                    "丸めができます。"
                )
                print(
                    "factorial(整数) で階乗、is_prime(整数) で"
                    "素数判定、divisors(整数) で約数、"
                    "prime_factors(整数) で素因数、"
                    "digit_sum / digit_count(整数) で各桁の和と"
                    "桁数、is_multiple_of(a, b) で倍数判定、"
                    "is_coprime(a, b) で互いに素かの判定、"
                    "percent_of(全体, 部分) で割合、"
                    "percent_change(もと, あと) で変化率、"
                    "increase_by_percent / decrease_by_percent"
                    "(値, 割合) で割合だけ増減ができます。"
                )
                print(
                    "is_perfect_square / is_perfect_cube(整数) で"
                    "平方数・立方数の判定、integer_sqrt(整数) で"
                    "平方根の切り捨て、next_prime / prev_prime(整数) で"
                    "次・前の素数、prime_count(整数) で素数の個数、"
                    "to_base(整数, 進数) / from_base(文字列, 進数) で"
                    "進数の変換、digits_of(整数[, 進数]) / "
                    "from_digits(list[, 進数]) で桁のリストとの往復、"
                    "simplify_fraction(分子, 分母) で分数の約分、"
                    "percent_to_fraction(割合) で割合から分数への変換、"
                    "compound_percent(値, 割合, 回数) で割合の増減を"
                    "繰り返した値が求められます。"
                )
                print(
                    "is_triangular_number / triangular_number(整数) で"
                    "三角数の判定と計算、combinations / "
                    "permutations(全体, 選ぶ個数) で組み合わせと順列、"
                    "totient(整数) で互いに素な数の個数、"
                    "divisor_count / divisor_sum(整数) で約数の個数と"
                    "合計、is_perfect_number(整数) で完全数の判定、"
                    "digital_root / reverse_digits(整数) で桁の和の"
                    "繰り返しと桁の逆転、is_palindrome_number(整数) で"
                    "回文数の判定、fraction_to_percent(分子, 分母) で"
                    "分数から割合への変換、percent_difference(a, b) で"
                    "2 つの値の割合の差が求められます。"
                )
                print(
                    "is_abundant_number / is_deficient_number(整数) で"
                    "過剰数・不足数の判定、aliquot_sum(整数) で自分を"
                    "除く約数の合計、mobius_function / "
                    "liouville_function(整数) で素因数の個数から決まる"
                    "-1 / 0 / 1、integer_log2(整数) で 2 の何乗まで"
                    "収まるか、bit_count / bit_length(整数) で 2 進数の"
                    "1 の個数と桁数、trailing_zeros(整数) で末尾に"
                    "並ぶ 0 の個数、one_bit_ratio(整数) で 1 の割合、"
                    "percent_point_change(もと, あと) で割合のポイントの"
                    "差、percent_to_ratio(割合) で割合から比への変換、"
                    "remaining_percent(使った分, 全体) で残りの割合が"
                    "求められます。"
                )
                print(
                    "is_fibonacci_number / is_harshad_number / "
                    "is_armstrong_number / is_squarefree(整数) で"
                    "フィボナッチ数・ハーシャッド数・アームストロング数・"
                    "平方因子を持たない数の判定、fibonacci_number / "
                    "catalan_number / double_factorial / primorial / "
                    "partition_count(整数) で数列の値、"
                    "ratio_to_percent(比) で比から割合への変換、"
                    "percent_of_percent(割合, 割合) で割合の割合、"
                    "add_fractions / multiply_fractions(分子, 分母, "
                    "分子, 分母) で分数の和と積が求められます。"
                )
                print(
                    "is_pentagonal_number / is_hexagonal_number / "
                    "is_pronic_number(整数) で五角数・六角数・"
                    "連続する 2 整数の積の判定、pentagonal_number / "
                    "hexagonal_number / lucas_number / bell_number / "
                    "derangement_count(整数) で数列の値、"
                    "subtract_fractions / divide_fractions / "
                    "compare_fractions(分子, 分母, 分子, 分母) で"
                    "分数の差と商と比較、percent_to_per_mille(割合) / "
                    "per_mille_to_percent(パーミル) で割合と"
                    "パーミルの変換が求められます。"
                )
                print(
                    "is_heptagonal_number / is_octagonal_number / "
                    "is_sphenic_number(整数) で七角数・八角数・"
                    "異なる 3 つの素数の積の判定、"
                    "heptagonal_number / octagonal_number / "
                    "tetrahedral_number / lazy_caterer_number / "
                    "cake_number(整数) で数列の値、"
                    "percent_to_basis_points(割合) / "
                    "basis_points_to_percent(ベーシスポイント) で"
                    "割合とベーシスポイントの変換、"
                    "ratio_to_per_mille(比) / "
                    "per_mille_to_ratio(パーミル) で比と"
                    "パーミルの変換、"
                    "per_mille_to_fraction(パーミル) でパーミルを"
                    "分数へ直すことが求められます。"
                )
                print(
                    "is_nonagonal_number / is_decagonal_number / "
                    "is_semiprime_number(整数) で九角数・十角数・"
                    "素数 2 つの積の判定、"
                    "nonagonal_number / decagonal_number / "
                    "square_pyramidal_number / jacobsthal_number / "
                    "pell_number(整数) で数列の値、"
                    "ratio_to_basis_points(比) / "
                    "basis_points_to_ratio(ベーシスポイント) で"
                    "比とベーシスポイントの変換、"
                    "basis_points_to_fraction(ベーシスポイント) で"
                    "ベーシスポイントを分数へ、"
                    "fraction_to_per_mille(分子, 分母) / "
                    "fraction_to_basis_points(分子, 分母) で分数を"
                    "パーミルやベーシスポイントへ直すことが"
                    "求められます。"
                )
                print(
                    "is_hendecagonal_number / "
                    "is_dodecagonal_number / "
                    "is_practical_number(整数) で十一角数・"
                    "十二角数・実用数の判定、"
                    "hendecagonal_number / dodecagonal_number / "
                    "pentagonal_pyramidal_number / "
                    "jacobsthal_lucas_number / "
                    "pell_lucas_number(整数) で数列の値、"
                    "ratio_to_parts_per_million(比) / "
                    "parts_per_million_to_ratio(ppm) で比と"
                    "ppm の変換、"
                    "percent_to_parts_per_million(割合) / "
                    "parts_per_million_to_percent(ppm) で割合と"
                    "ppm の変換、"
                    "fraction_to_parts_per_million(分子, 分母) で"
                    "分数を ppm へ直すことが求められます。"
                )
                print(
                    "is_tridecagonal_number / "
                    "is_tetradecagonal_number / "
                    "is_smith_number(整数) で十三角数・"
                    "十四角数・スミス数の判定、"
                    "tridecagonal_number / "
                    "tetradecagonal_number / "
                    "hexagonal_pyramidal_number / "
                    "tribonacci_number / "
                    "padovan_number(整数) で数列の値、"
                    "ratio_to_parts_per_billion(比) / "
                    "parts_per_billion_to_ratio(ppb) で比と"
                    "ppb の変換、"
                    "percent_to_parts_per_billion(割合) / "
                    "parts_per_billion_to_percent(ppb) で割合と"
                    "ppb の変換、"
                    "fraction_to_parts_per_billion(分子, 分母) で"
                    "分数を ppb へ直すことが求められます。"
                )
                print(
                    "is_pentadecagonal_number / "
                    "is_hexadecagonal_number / "
                    "is_happy_number(整数) で十五角数・"
                    "十六角数・ハッピー数の判定、"
                    "pentadecagonal_number / "
                    "hexadecagonal_number / "
                    "heptagonal_pyramidal_number / "
                    "perrin_number / "
                    "motzkin_number(整数) で数列の値、"
                    "ratio_to_parts_per_trillion(比) / "
                    "parts_per_trillion_to_ratio(ppt) で比と"
                    "ppt の変換、"
                    "percent_to_parts_per_trillion(割合) / "
                    "parts_per_trillion_to_percent(ppt) で割合と"
                    "ppt の変換、"
                    "fraction_to_parts_per_trillion(分子, 分母) で"
                    "分数を ppt へ直すことが求められます。"
                )
                print(
                    "is_heptadecagonal_number / "
                    "is_octadecagonal_number / "
                    "is_composite_number(整数) で十七角数・"
                    "十八角数・合成数の判定、"
                    "heptadecagonal_number / "
                    "octadecagonal_number / "
                    "octagonal_pyramidal_number / "
                    "narayana_number / "
                    "recaman_number(整数) で数列の値、"
                    "ratio_to_parts_per_quadrillion(比) / "
                    "parts_per_quadrillion_to_ratio(ppq) で比と"
                    "ppq の変換、"
                    "percent_to_parts_per_quadrillion(割合) / "
                    "parts_per_quadrillion_to_percent(ppq) で割合と"
                    "ppq の変換、"
                    "fraction_to_parts_per_quadrillion(分子, 分母) で"
                    "分数を ppq へ直すことが求められます。"
                )
                print(
                    "is_nonadecagonal_number / "
                    "is_icosagonal_number / "
                    "is_powerful_number(整数) で十九角数・"
                    "二十角数・冪力数の判定、"
                    "nonadecagonal_number / "
                    "icosagonal_number / "
                    "nonagonal_pyramidal_number / "
                    "hofstadter_q_number / "
                    "integer_partition_number(整数) で数列の値、"
                    "ratio_to_parts_per_quintillion(比) / "
                    "parts_per_quintillion_to_ratio(値) で比と"
                    "parts per quintillion の変換、"
                    "percent_to_parts_per_quintillion(割合) / "
                    "parts_per_quintillion_to_percent(値) で割合と"
                    "parts per quintillion の変換、"
                    "fraction_to_parts_per_quintillion(分子, 分母) で"
                    "分数を parts per quintillion へ直すことが"
                    "求められます。"
                )
                print(
                    "is_henicosagonal_number / "
                    "is_docosagonal_number / "
                    "is_kaprekar_number(整数) で二十一角数・"
                    "二十二角数・カプレカ数の判定、"
                    "henicosagonal_number / "
                    "docosagonal_number / "
                    "decagonal_pyramidal_number / "
                    "derangement_number / "
                    "euler_up_down_number(整数) で数列の値、"
                    "ratio_to_parts_per_sextillion(比) / "
                    "parts_per_sextillion_to_ratio(値) で比と"
                    "parts per sextillion の変換、"
                    "percent_to_parts_per_sextillion(割合) / "
                    "parts_per_sextillion_to_percent(値) で割合と"
                    "parts per sextillion の変換、"
                    "fraction_to_parts_per_sextillion(分子, 分母) で"
                    "分数を parts per sextillion へ直すことが"
                    "求められます。"
                )
                print(
                    "range_list(開始, 終了) で両端を含む整数の"
                    "リスト、rotate(list, 個数) で回転、"
                    "insert_at / remove_at / replace_at / "
                    "swap_at で位置を指定した挿入・削除・置換・"
                    "交換、remove_value / replace_value / "
                    "count_value / last_index_of で値による"
                    "操作、slice_list で部分リスト、"
                    "repeat_value(値, 個数) で値の繰り返しが"
                    "できます。元のリストは変わりません。"
                )
                print(
                    "map_list(list, \"number\") で要素の変換、"
                    "filter_list_type(list, \"数値\") で型による"
                    "絞り込み、partition_value / split_at で分割、"
                    "windows(list, 大きさ) で窓、concat_lists / "
                    "interleave で結合、transpose / unzip_lists で"
                    "転置と対応付けの逆向き、enumerate_list で"
                    "番号付け、cumulative_sum / differences で"
                    "累積和と隣との差ができます。"
                    "元のリストは変わりません。"
                )
                print(
                    "dedupe_adjacent(list) で隣り合う重複の圧縮、"
                    "runs_of(list) で同じ値の連続の数え上げ、"
                    "split_by_value(list, 値) で値での分割、"
                    "indices_of(list, 値) で位置の検索、"
                    "starts_with_list / ends_with_list(list, list) で"
                    "先頭・末尾の一致、common_prefix / "
                    "common_suffix(list) で共通部分、move_to_front / "
                    "move_to_back(list, 位置) で要素の移動、"
                    "insert_sorted(list, 値) で並んだリストへの挿入、"
                    "is_sorted_list(list) で並びの確認、pair_up(list) "
                    "で 2 個ずつの組分けができます。"
                    "元のリストは変わりません。"
                )
                print(
                    "take_while_value / drop_while_value(list, 値) で"
                    "先頭の同じ値の取り出しと落とし、"
                    "every_nth(list, 間隔) で間隔を空けた抽出、"
                    "pad_start_list / pad_end_list(list, 長さ, 値) で"
                    "前後への埋め、remove_range(list, 開始, 終了) で"
                    "範囲の削除、insert_list_at(list, 位置, list) で"
                    "リストの挿入、arg_min / arg_max(list) で"
                    "最小・最大の位置、longest_run(list) で最長の"
                    "連続、all_equal(list) で全部同じかの判定、"
                    "prefixes(list) で先頭からの部分リスト、"
                    "flatten_deep(list) で深い平ら化ができます。"
                    "元のリストは変わりません。"
                )
                print(
                    "suffixes(list) で末尾からの部分リスト、"
                    "take_last / drop_last(list, 個数) で末尾の"
                    "取り出しと落とし、take_until_value / "
                    "drop_until_value(list, 値) で値の手前と"
                    "その場所からの抽出、repeat_list(list, 回数) で"
                    "リストの繰り返し、replace_range(list, 開始, "
                    "終了, list) で範囲の置き換え、"
                    "count_distinct(list) で種類数、mode_value / "
                    "least_common_value(list) で最頻・最も少ない値、"
                    "value_ratio(list, 値) で割合、"
                    "is_palindrome_list(list) で回文の判定、"
                    "contains_sublist(list, list) で連続した部分の"
                    "包含判定ができます。元のリストは変わりません。"
                )
                print(
                    "index_of_sublist / last_index_of_sublist"
                    "(list, list) で連続した部分の最初・最後の位置、"
                    "count_sublist(list, list) で重なりも含めた件数、"
                    "replace_sublist(list, list, list) で置換、"
                    "remove_sublist(list, list) で取り除き、"
                    "duplicate_values / singleton_values(list) で"
                    "重複する値・1 回だけの値、"
                    "values_with_count(list, 個数) でその個数の値、"
                    "has_duplicates / all_distinct(list) で重複の"
                    "判定、adjacent_pairs(list) で隣り合う組、"
                    "expand_runs(list) で [値, 個数] の組の展開、"
                    "nth_from_end(list, 位置) で末尾からの取り出し"
                    "ができます。元のリストは変わりません。"
                )
                print(
                    "remove_last_value(list, 値) で最後の値の"
                    "取り除き、replace_first_value / "
                    "replace_last_value(list, 値, 新しい値) で"
                    "最初・最後の値の置き換え、trim_start_value / "
                    "trim_end_value(list, 値) で先頭・末尾に続く"
                    "値の取り除き、group_consecutive(list) で"
                    "連続した同じ値の組分け、split_into(list, "
                    "個数) で均等な切り分け、windows_with_step"
                    "(list, 大きさ, 間隔) で間隔を空けた窓、"
                    "run_lengths / run_values(list) で連続の長さと"
                    "値、count_common(list, list) で共通する種類の"
                    "件数、is_subset / is_disjoint(list, list) で"
                    "包含と共通なしの判定ができます。"
                    "元のリストは変わりません。"
                )
                print(
                    "take_at_indices(list, 位置) で位置の並びでの"
                    "抽出、drop_at_indices(list, 位置) で取り除き、"
                    "replace_at_indices(list, 位置, 値) で置き換え、"
                    "move_element(list, 位置, 位置) で要素の移動、"
                    "remove_values / keep_values(list, 値) で値の"
                    "並びでの取り除きと残し、count_runs(list) で"
                    "連続の件数、longest_run_length / "
                    "shortest_run_length(list) で連続の最長・最短、"
                    "most_common_values / least_common_values"
                    "(list) で最頻・最少の値、zip_longest_lists"
                    "(list, list, 値) で長さの違うリストの対応付け、"
                    "transpose_padded(list, 値) で埋めた転置が"
                    "できます。元のリストは変わりません。"
                )
                print(
                    "swap_elements(list, 位置, 位置) で要素の"
                    "入れ替え、reverse_range(list, 開始, 終了) で"
                    "範囲の逆順、center_elements(list) で中央の"
                    "要素、count_inversions(list) で逆転の件数、"
                    "longest_ascending_run / "
                    "longest_descending_run(list) で単調な連続、"
                    "split_ascending_runs / "
                    "split_descending_runs(list) でその切り分け、"
                    "count_ascending_pairs / "
                    "count_descending_pairs / "
                    "count_equal_pairs(list) で隣り合う組の件数、"
                    "adjacent_sums / adjacent_products(list) で"
                    "隣り合う数値の和・積ができます。"
                    "元のリストは変わりません。"
                )
                print(
                    "first_half / second_half(list) で前半・後半、"
                    "even_index_elements / odd_index_elements"
                    "(list) で偶数・奇数位置の要素、"
                    "local_maxima / local_minima(list) で"
                    "両隣より大きい・小さい要素、"
                    "remove_min_element / remove_max_element"
                    "(list) で最小・最大要素の取り除き、"
                    "sort_range(list, 開始, 終了) で範囲の"
                    "並び替え、rotate_range(list, 開始, 終了, "
                    "ずらす数) で範囲の回転、adjacent_ratios"
                    "(list) で隣り合う数値の比、"
                    "count_sign_changes(list) で符号の変化、"
                    "count_between(list, 下限, 上限) で"
                    "範囲内の件数ができます。"
                    "元のリストは変わりません。"
                )
                print(
                    "first_third / middle_third / last_third"
                    "(list) で 3 等分、drop_smallest / "
                    "drop_largest(list, 個数) で小さい・大きい"
                    "要素の取り除き、keep_smallest / "
                    "keep_largest(list, 個数) でその保持、"
                    "adjacent_absolute_differences(list) で"
                    "隣り合う数値の絶対差、count_above_value / "
                    "count_below_value(list, 境界) で境界より"
                    "上・下の件数、indices_between / "
                    "elements_between(list, 下限, 上限) で"
                    "範囲内の位置と要素、reverse_sort_range"
                    "(list, 開始, 終了) で範囲の降順の"
                    "並び替えができます。"
                    "元のリストは変わりません。"
                )
                print(
                    "first_quarter / second_quarter / "
                    "third_quarter / fourth_quarter(list) で "
                    "4 等分、count_at_least_value / "
                    "count_at_most_value(list, 境界) で境界"
                    "以上・以下の件数、indices_above / "
                    "indices_below(list, 境界) で境界より"
                    "上・下の位置、elements_above / "
                    "elements_below(list, 境界) で境界より"
                    "上・下の要素、adjacent_maxima / "
                    "adjacent_minima(list) で隣り合う要素の"
                    "大きい方・小さい方、adjacent_averages"
                    "(list) で隣り合う数値の平均ができます。"
                    "元のリストは変わりません。"
                )
                print(
                    "map_values(dict, \"text\") で値の変換、"
                    "filter_type / keep_value / drop_value で"
                    "絞り込み、invert_dict(dict) でキーと値の"
                    "反転、rename_keys / fill_defaults で改名と"
                    "既定値埋め、get_path / get_path_or で入れ子の"
                    "取り出し、has_value / keys_with_value で値の"
                    "検索、zip_dict(キー, 値) で辞書の作成、"
                    "sort_dict_by_key / sort_dict_by_value で"
                    "並び替えができます。元の辞書は変わりません。"
                )
                print(
                    "sum_values / average_values(dict) で値の集計、"
                    "min_entry / max_entry で最小・最大の組、"
                    "type_counts で型別の件数、common_keys / "
                    "diff_keys / changed_keys で辞書の比較、"
                    "deep_merge で深い結合、flatten_dict で"
                    "平ら化、prefix_keys / scale_values で"
                    "接頭辞付けと倍率変換ができます。"
                    "元の辞書は変わりません。"
                )
                print(
                    "map_keys(dict, 変換) でキーの変換、"
                    "suffix_keys / strip_key_prefix で接尾辞付けと"
                    "接頭辞外し、unflatten_dict で平ら化の逆向き、"
                    "value_counts / median_values / "
                    "product_values で値の集計、top_entries / "
                    "bottom_entries(dict, 個数) で上位・下位の組、"
                    "has_path / set_path / remove_path で入れ子の"
                    "パス操作、dict_diff で辞書同士の差分が"
                    "できます。元の辞書は変わりません。"
                )
                print(
                    "reverse_dict で並びの逆転、take_entries / "
                    "drop_entries(dict, 個数) で先頭からの抽出、"
                    "filter_key_prefix / filter_key_suffix で"
                    "キーの絞り込み、strip_key_suffix で接尾辞"
                    "外し、keys_by_value で値ごとのキー集め、"
                    "add_dicts / subtract_dicts で数値辞書の加減、"
                    "normalize_values で合計 1 の割合化、"
                    "range_values / variance_values / "
                    "stddev_values で値の集計ができます。"
                    "元の辞書は変わりません。"
                )
                print(
                    "take_last_entries / drop_last_entries"
                    "(dict, 個数) で末尾からの抽出、"
                    "first_entry / last_entry / entry_at で組の"
                    "取得、filter_key_contains でキーの部分一致、"
                    "dict_from_keys(キー, 既定値) で辞書の作成、"
                    "multiply_dicts で数値辞書の乗算、"
                    "clamp_values / round_values / "
                    "cumulative_values / rank_values で値の変換と"
                    "集計、distinct_values で値の種類が"
                    "取り出せます。元の辞書は変わりません。"
                )
                print(
                    "keys_with_type(dict, 型) で型の合うキー、"
                    "entry_with_value / last_entry_with_value で"
                    "値の合う最初・最後の組、"
                    "count_entries_with_value で値の合う件数、"
                    "has_duplicate_values で値の重複の判定、"
                    "swap_keys / move_key / rotate_entries で"
                    "値の入れ替えと並びの変更、"
                    "sort_dict_by_key_length でキー長での"
                    "並び替え、divide_dicts で数値辞書の除算、"
                    "filter_value_range で値の範囲での絞り込み、"
                    "geometric_mean_values / "
                    "harmonic_mean_values で幾何平均と調和平均が"
                    "求められます。元の辞書は変わりません。"
                )
                print(
                    "keys_starting_with / keys_ending_with / "
                    "keys_containing(dict, 文字列) でキーの検索、"
                    "rename_key / put_if_absent で 1 キーの改名と"
                    "追加、replace_dict_value で値の置き換え、"
                    "drop_type で型の除外、"
                    "sort_dict_by_value_length で値の長さでの"
                    "並び替え、key_length_counts / longest_key / "
                    "shortest_key でキー長の集計、"
                    "sum_squares_values / "
                    "root_mean_square_values で二乗和と"
                    "二乗平均平方根が求められます。"
                    "元の辞書は変わりません。"
                )
                print(
                    "slice_entries(dict, 開始位置, 終了位置) で"
                    "範囲の抽出、split_entries(dict, 位置) で"
                    "2 つへの分割、chunk_entries(dict, 大きさ) "
                    "で大きさずつの分割、keys_above_value / "
                    "keys_below_value(dict, しきい値) で値が"
                    "しきい値より大きい・小さいキー、"
                    "remove_empty_values(dict) で空の値の"
                    "取り除き、fill_missing_keys(dict, キー, 値) "
                    "で不足キーの補充、group_keys_by_type(dict) "
                    "で型ごとのキー集め、increment_values"
                    "(dict, 足す数) で数値への加算、"
                    "value_length_counts / total_value_length / "
                    "longest_value_key / shortest_value_key"
                    "(dict) で値の長さの集計ができます。"
                    "元の辞書は変わりません。"
                )
                print(
                    "keys_at_least_value / keys_at_most_value"
                    "(dict, しきい値) で値がしきい値以上・"
                    "以下のキー、center_entries(dict) で中央の"
                    "組、every_nth_entry(dict, 間隔) で間隔"
                    "ごとの組、reverse_range_entries"
                    "(dict, 開始, 終了) で範囲の逆順、"
                    "wrap_values(dict, 前, 後ろ) で文字列値の"
                    "囲み、negate_values / absolute_values / "
                    "reciprocal_values(dict) で符号・絶対値・"
                    "逆数への変換、count_positive_values / "
                    "count_negative_values / count_zero_values"
                    "(dict) で正・負・0 の件数、"
                    "average_value_length(dict) で値の長さの"
                    "平均ができます。元の辞書は変わりません。"
                )
                print(
                    "first_half_entries / second_half_entries"
                    "(dict) で前半・後半の組、even_index_"
                    "entries / odd_index_entries(dict) で偶数・"
                    "奇数位置の組、remove_min_entry / "
                    "remove_max_entry(dict) で最小・最大の組の"
                    "取り除き、sort_range_entries(dict, 開始, "
                    "終了) で範囲の並び替え、rotate_range_"
                    "entries(dict, 開始, 終了, ずらす数) で範囲"
                    "の回転、keys_between_values(dict, 下限, "
                    "上限) で範囲内の値のキー、count_values_"
                    "between(dict, 下限, 上限) でその件数、"
                    "square_values / sqrt_values / sign_values"
                    "(dict) で値の 2 乗・平方根・符号への変換が"
                    "できます。元の辞書は変わりません。"
                )
                print(
                    "first_third_entries / middle_third_entries"
                    " / last_third_entries(dict) で 3 等分の組、"
                    "drop_smallest_entries / "
                    "drop_largest_entries(dict, 個数) で"
                    "小さい・大きい組の取り除き、"
                    "keep_smallest_entries / "
                    "keep_largest_entries(dict, 個数) で保持、"
                    "adjacent_value_differences(dict) で"
                    "隣り合う値の絶対差、"
                    "reverse_sort_range_entries(dict, 開始, "
                    "終了) で範囲の降順の並び替え、"
                    "count_values_above / count_values_below"
                    "(dict, 境界) で境界より大きい・小さい"
                    "件数、entries_between_values / "
                    "values_between_values(dict, 下限, 上限) で"
                    "範囲内の組と値が分かります。"
                    "元の辞書は変わりません。"
                )
                print(
                    "first_quarter_entries / "
                    "second_quarter_entries / "
                    "third_quarter_entries / "
                    "fourth_quarter_entries(dict) で 4 等分の組、"
                    "count_values_at_least / "
                    "count_values_at_most(dict, 境界) で境界"
                    "以上・以下の件数、entries_above_values / "
                    "entries_below_values(dict, 境界) で境界より"
                    "上・下の組、values_above_values / "
                    "values_below_values(dict, 境界) でその値、"
                    "adjacent_value_maxima / "
                    "adjacent_value_minima(dict) で隣り合う値の"
                    "大きい方・小さい方、"
                    "adjacent_value_averages(dict) でその平均が"
                    "分かります。元の辞書は変わりません。"
                )
                print(
                    "count_lines / count_words(文字列) で行数・"
                    "単語数、find_last_text(文字列, 部分) で最後の"
                    "出現位置、replace_times(文字列, 探す, 置き換え, "
                    "回数) で回数を指定した置換、remove_prefix / "
                    "remove_suffix で先頭・末尾の取り除き、"
                    "trim_left / trim_right で片側の空白の除去、"
                    "indent_lines / dedent_lines / number_lines で"
                    "行の字下げ・字上げ・番号付け、"
                    "join_lines(行のリスト) で行の結合ができます。"
                )
                print(
                    "is_blank / is_digits / is_letters / "
                    "is_palindrome(文字列) で判定、"
                    "capitalize_text / title_case / swap_case / "
                    "reverse_text で変換、collapse_spaces で空白の"
                    "整形、truncate_text(文字列, 文字数) で切り詰め、"
                    "ensure_prefix / ensure_suffix で先頭・末尾の"
                    "保証ができます。"
                )
                print(
                    "snake_case / camel_case / kebab_case(文字列) で"
                    "識別子形式への変換、normalize_text で正規化、"
                    "strip_accents でアクセントの除去、"
                    "squeeze_chars で同じ文字の連続の圧縮、"
                    "rotate_text(文字列, 文字数) で回転、"
                    "split_chunks(文字列, 文字数) で塊への分割、"
                    "split_sentences で文への分割、"
                    "partition_text / rpartition_text で区切りでの"
                    "3 分割、is_ascii / is_alphanumeric で判定が"
                    "できます。"
                )
                print(
                    "pascal_case / constant_case(文字列) で"
                    "識別子形式への変換、sentence_case で文頭形式、"
                    "initials(文字列[, 区切り]) で頭文字、"
                    "first_word / last_word / longest_word / "
                    "shortest_word で単語の抽出、char_counts / "
                    "most_common_char で文字の集計、"
                    "edit_distance(文字列, 文字列) で編集距離、"
                    "contains_any / contains_all(文字列, 候補) で"
                    "候補の包含判定ができます。"
                )
                print(
                    "dot_case / train_case(文字列) で識別子形式への"
                    "変換、reverse_words / sort_words で単語の"
                    "並び替え、nth_word(文字列, 何番目か) で単語、"
                    "first_line / last_line で行の抽出、"
                    "word_counts / most_common_word / "
                    "least_common_char / average_word_length で"
                    "集計、is_anagram / hamming_distance(文字列, "
                    "文字列) で判定ができます。"
                )
                print(
                    "starts_with_any / ends_with_any(文字列, 候補) で"
                    "先頭・末尾の判定、first_unique_char / "
                    "last_unique_char で 1 回だけ現れる文字、"
                    "alternating_case で交互の大文字小文字、"
                    "rot13_text / caesar_shift(文字列, ずらす数) で"
                    "ずらし、mask_text(文字列[, 残す文字数]) で"
                    "伏せ字、remove_empty_lines / sort_lines / "
                    "unique_lines で行の整理、is_pangram / "
                    "is_isogram で判定ができます。"
                )
                print(
                    "find_any / find_last_any / count_any(文字列, "
                    "候補) で候補の検索、replace_any(文字列, 候補, "
                    "置き換え) / remove_any / split_any で候補による"
                    "置き換え・取り除き・分割、trim_chars / "
                    "trim_left_chars / trim_right_chars(文字列, 文字) "
                    "で指定した文字の取り除き、"
                    "hiragana_to_katakana / katakana_to_hiragana で"
                    "かなの変換、is_hiragana / is_katakana で判定が"
                    "できます。"
                )
                print(
                    "take_words / drop_words(文字列, 単語数) で"
                    "単語の抽出、take_lines / drop_lines"
                    "(文字列, 行数) で行の抽出、reverse_lines で"
                    "行の逆順、sort_chars で文字の並び替え、"
                    "unique_words / unique_chars で重複のない"
                    "単語・文字、longest_line / shortest_line で"
                    "最長・最短の行、line_lengths / "
                    "word_lengths で行・単語の長さ、"
                    "count_unique_words で単語の種類数が"
                    "求められます。"
                )
                print(
                    "center_chars / center_words で中央の"
                    "文字・単語、every_nth_word / "
                    "every_nth_char(文字列, 間隔) で間隔ごとの"
                    "単語・文字、words_at_least_length / "
                    "words_at_most_length(文字列, 長さ) で"
                    "長さでの単語の絞り込み、"
                    "reverse_range_chars(文字列, 開始位置, "
                    "終了位置) で範囲の逆順、"
                    "reverse_each_word で単語ごとの逆順、"
                    "sort_words_by_length で長さ順の単語、"
                    "wrap_words(文字列, 前, 後ろ) で単語の"
                    "前後への文字列の追加、count_vowels / "
                    "count_consonants で母音・子音の件数、"
                    "is_all_same_char で同じ文字だけかの判定が"
                    "できます。"
                )
                print(
                    "first_half_chars / second_half_chars で"
                    "前半・後半の文字、even_index_chars / "
                    "odd_index_chars で偶数・奇数位置の文字、"
                    "even_index_words / odd_index_words で"
                    "偶数・奇数位置の単語、"
                    "remove_shortest_word / "
                    "remove_longest_word で最短・最長単語の"
                    "取り除き、sort_range_chars(文字列, "
                    "開始位置, 終了位置) で範囲の並び替え、"
                    "rotate_range_chars(文字列, 開始位置, "
                    "終了位置, ずらす数) で範囲の回転、"
                    "words_between_lengths(文字列, 下限, 上限) "
                    "で長さ範囲内の単語、count_words_between"
                    "でその件数、count_distinct_chars で文字の"
                    "種類数が求められます。"
                )
                print(
                    "first_third_chars / middle_third_chars / "
                    "last_third_chars で 3 等分した文字、"
                    "drop_shortest_words / drop_longest_words"
                    "(文字列, 個数) で短い・長い単語の"
                    "取り除き、keep_shortest_words / "
                    "keep_longest_words で短い・長い単語の"
                    "保持、adjacent_word_length_differences で"
                    "隣り合う単語の長さの絶対差、"
                    "reverse_sort_range_chars(文字列, 開始位置, "
                    "終了位置) で範囲の降順並び替え、"
                    "count_words_longer_than / "
                    "count_words_shorter_than(文字列, 境界) で"
                    "境界より長い・短い単語の件数、"
                    "chars_between(文字列, 下限, 上限) で"
                    "文字コード範囲内の文字、"
                    "count_chars_between でその件数が"
                    "求められます。"
                )
                print(
                    "first_quarter_chars / "
                    "second_quarter_chars / "
                    "third_quarter_chars / "
                    "fourth_quarter_chars で 4 等分した文字、"
                    "count_words_at_least_length / "
                    "count_words_at_most_length"
                    "(文字列, 境界) で長さが境界以上・以下の"
                    "単語の件数、words_longer_than / "
                    "words_shorter_than で境界より長い・短い"
                    "単語、adjacent_word_length_maxima / "
                    "adjacent_word_length_minima / "
                    "adjacent_word_length_averages で隣り合う"
                    "単語の長さの大きい方・小さい方と平均、"
                    "chars_above / chars_below(文字列, 境界) で"
                    "境界より上・下の文字が求められます。"
                )
                print(
                    "first_fifth_chars / second_fifth_chars / "
                    "third_fifth_chars / fourth_fifth_chars / "
                    "fifth_fifth_chars で 5 等分した文字、"
                    "count_lines_at_least_length / "
                    "count_lines_at_most_length"
                    "(文字列, 境界) で長さが境界以上・以下の"
                    "行の件数、lines_longer_than / "
                    "lines_shorter_than で境界より長い・短い"
                    "行、adjacent_line_length_maxima / "
                    "adjacent_line_length_minima / "
                    "adjacent_line_length_averages で隣り合う"
                    "行の長さの大きい方・小さい方と平均、"
                    "chars_at_or_above / chars_at_or_below"
                    "(文字列, 境界) で境界そのものを含む上・下の"
                    "文字が求められます。"
                )
                print(
                    "first_sixth_chars / second_sixth_chars / "
                    "third_sixth_chars / fourth_sixth_chars / "
                    "fifth_sixth_chars / sixth_sixth_chars で "
                    "6 等分した文字、words_exactly_length / "
                    "count_words_exactly_length(文字列, 境界) で"
                    "ちょうどの長さの単語とその件数、"
                    "lines_exactly_length / "
                    "count_lines_exactly_length でちょうどの"
                    "長さの行とその件数、"
                    "adjacent_word_length_sums / "
                    "adjacent_line_length_sums で隣り合う"
                    "単語・行の長さの和、"
                    "adjacent_line_length_differences で"
                    "隣り合う行の長さの差が求められます。"
                )
                print(
                    "first_seventh_chars / second_seventh_chars / "
                    "third_seventh_chars / fourth_seventh_chars / "
                    "fifth_seventh_chars / sixth_seventh_chars / "
                    "seventh_seventh_chars で 7 等分した文字、"
                    "words_not_exactly_length / "
                    "count_words_not_exactly_length(文字列, 境界) で"
                    "ちょうどでない長さの単語とその件数、"
                    "lines_not_exactly_length / "
                    "count_lines_not_exactly_length でちょうどで"
                    "ない長さの行とその件数、"
                    "adjacent_word_length_products / "
                    "adjacent_line_length_products で隣り合う"
                    "単語・行の長さの積が求められます。"
                )
                print(
                    "is_valid_date / is_valid_datetime(文字列) で"
                    "日付・日時の形の判定、is_before / is_after / "
                    "is_same_day で前後と同日の判定、"
                    "is_between_dates / clamp_date で範囲の判定と"
                    "寄せ、date_range で日付の並び、"
                    "nth_weekday_of_month(年, 月, 曜日番号, 何番目か) "
                    "で第何曜日、start_of_quarter / "
                    "end_of_quarter で四半期の初めと終わり、"
                    "age_on(誕生日, 対象日) で満年齢が求められます。"
                )
                print(
                    "month_calendar(年, 月) で月カレンダー、"
                    "days_in_year / next_weekday / prev_weekday で"
                    "年の日数と前後の曜日、fiscal_year / "
                    "fiscal_quarter で年度、japanese_era / eto / "
                    "zodiac_sign / season で元号・干支・星座・"
                    "季節、relative_day_text(日付, 基準日) で"
                    "相対的な日の言い方、overlap_days で期間の"
                    "重なり、month_range で月の並びが"
                    "求められます。"
                )
                print(
                    "is_valid_time(文字列) で時刻の形の判定、"
                    "time_of_day / seconds_since_midnight で"
                    "時刻の抽出、is_same_month / is_same_year で"
                    "同月・同年の判定、half_year で半期、"
                    "start_of_fiscal_year / end_of_fiscal_year で"
                    "年度の初めと終わり、"
                    "weekday_count_in_month / "
                    "business_days_in_month で月の曜日と営業日の"
                    "数、days_remaining_in_month / "
                    "days_remaining_in_year で残り日数、"
                    "iso_week_text で ISO 週表記が求められます。"
                )
                print(
                    "is_same_week / is_same_quarter / "
                    "is_same_fiscal_year で同週・同四半期・"
                    "同年度の判定、start_of_half_year / "
                    "end_of_half_year で半期の初めと終わり、"
                    "days_in_quarter / "
                    "days_remaining_in_quarter / "
                    "days_remaining_in_fiscal_year で四半期と"
                    "年度の日数・残り日数、"
                    "business_days_in_year / "
                    "weekend_days_in_month / "
                    "weekend_days_in_year で営業日と週末の日数、"
                    "date_from_day_of_year(年, 通日) で日付、"
                    "time_from_seconds(秒数) で時刻が"
                    "求められます。"
                )
                print(
                    "is_same_half_year / "
                    "is_same_fiscal_quarter で同半期・同年度の"
                    "四半期の判定、is_first_day_of_month / "
                    "is_last_day_of_month で月初め・月終わりの"
                    "判定、add_quarters / quarters_between で"
                    "四半期の加減と差、days_in_half_year / "
                    "days_remaining_in_half_year / "
                    "days_in_fiscal_year で半期・年度の日数と"
                    "残り日数、business_days_in_quarter / "
                    "weekend_days_in_quarter で四半期の営業日と"
                    "週末の日数、weekday_count_in_year(年, "
                    "曜日番号) で年の曜日の数、"
                    "date_from_iso_week(ISO の年, ISO 週, "
                    "曜日番号) で日付が求められます。"
                )
                print(
                    "is_first_day_of_year / "
                    "is_last_day_of_year で年の初めと"
                    "終わりの判定、is_same_time で同じ時刻の"
                    "判定、add_half_years / "
                    "half_years_between で半期の加減と差、"
                    "days_remaining_in_week で週の残り日数、"
                    "business_days_in_half_year / "
                    "weekend_days_in_half_year / "
                    "business_days_in_fiscal_year / "
                    "weekend_days_in_fiscal_year で半期と"
                    "年度の営業日と週末の日数、"
                    "weekday_count_in_quarter(日付, "
                    "曜日番号) で四半期の曜日の数、"
                    "start_of_fiscal_quarter / "
                    "end_of_fiscal_quarter で年度の四半期の"
                    "初めと終わりが求められます。"
                )
                print(
                    "is_first_day_of_quarter / "
                    "is_last_day_of_quarter で四半期の初めと"
                    "終わりの判定、is_leap_day でうるう日の"
                    "判定、add_decades / decades_between で"
                    "年代の加減と差、days_in_fiscal_quarter / "
                    "days_remaining_in_fiscal_quarter で年度の"
                    "四半期の日数と残り日数、"
                    "business_days_in_fiscal_quarter / "
                    "weekend_days_in_fiscal_quarter で営業日と"
                    "週末の日数、weekday_count_in_half_year / "
                    "weekday_count_in_fiscal_year(日付, "
                    "曜日番号) で半期と年度の曜日の数、"
                    "start_of_fiscal_half_year / "
                    "end_of_fiscal_half_year で年度の半期の"
                    "初めと終わりが求められます。"
                )
                print(
                    "is_first_day_of_fiscal_year / "
                    "is_last_day_of_fiscal_year で年度の初めと"
                    "終わりの判定、is_first_day_of_fiscal_half_year / "
                    "is_last_day_of_fiscal_half_year で年度の半期の"
                    "初めと終わりの判定、add_centuries / "
                    "centuries_between で世紀の加減と差、"
                    "days_in_fiscal_half_year / "
                    "days_remaining_in_fiscal_half_year で年度の"
                    "半期の日数と残り日数、"
                    "business_days_in_fiscal_half_year / "
                    "weekend_days_in_fiscal_half_year で営業日と"
                    "週末の日数、weekday_count_in_fiscal_quarter / "
                    "weekday_count_in_fiscal_half_year(日付, "
                    "曜日番号) で年度の四半期と半期の曜日の数、"
                    "fiscal_half_year で年度の半期の番号が"
                    "求められます。"
                )
                print(
                    "is_first_day_of_half_year / "
                    "is_last_day_of_half_year で半期の初めと"
                    "終わりの判定、is_first_day_of_week / "
                    "is_last_day_of_week で週の初めと終わりの"
                    "判定、add_millennia / millennia_between で"
                    "千年紀の加減と差、start_of_decade / "
                    "end_of_decade で年代の初めと終わり、"
                    "days_in_decade / days_remaining_in_decade で"
                    "年代の日数と残り日数、"
                    "business_days_in_decade / "
                    "weekend_days_in_decade で営業日と週末の"
                    "日数、weekday_count_in_decade(日付, "
                    "曜日番号) で年代の曜日の数が求められます。"
                )
                print(
                    "is_first_day_of_decade / "
                    "is_last_day_of_decade で年代の初めと"
                    "終わりの判定、is_first_day_of_century / "
                    "is_last_day_of_century で世紀の初めと"
                    "終わりの判定、is_same_decade / "
                    "is_same_century で同じ年代・世紀かの"
                    "判定、start_of_century / end_of_century で"
                    "世紀の初めと終わり、days_in_century / "
                    "days_remaining_in_century で世紀の日数と"
                    "残り日数、business_days_in_century / "
                    "weekend_days_in_century で営業日と週末の"
                    "日数、weekday_count_in_century(日付, "
                    "曜日番号) で世紀の曜日の数が求められます。"
                )
                print(
                    "is_first_day_of_millennium / "
                    "is_last_day_of_millennium で千年紀の"
                    "初めと終わりの判定、is_same_millennium で"
                    "同じ千年紀かの判定、start_of_millennium / "
                    "end_of_millennium で千年紀の初めと"
                    "終わり、days_in_millennium / "
                    "days_remaining_in_millennium で千年紀の"
                    "日数と残り日数、"
                    "business_days_in_millennium / "
                    "weekend_days_in_millennium で営業日と"
                    "週末の日数、weekday_count_in_millennium"
                    "(日付, 曜日番号) で千年紀の曜日の数、"
                    "decade_start_year / century_start_year / "
                    "millennium_start_year で年代・世紀・"
                    "千年紀の始まる年が求められます。"
                )
                print(
                    "decade_end_year / century_end_year / "
                    "millennium_end_year で年代・世紀・"
                    "千年紀の終わる年、year_in_decade / "
                    "year_in_century / year_in_millennium で"
                    "何年目か、years_elapsed_in_decade / "
                    "years_elapsed_in_century / "
                    "years_elapsed_in_millennium で過ぎた"
                    "年数、years_remaining_in_decade / "
                    "years_remaining_in_century / "
                    "years_remaining_in_millennium で残り"
                    "年数、leap_years_in_decade / "
                    "leap_years_in_century / "
                    "leap_years_in_millennium でうるう年の"
                    "数が求められます。"
                )
                print(
                    "days_elapsed_in_decade / "
                    "days_elapsed_in_century / "
                    "days_elapsed_in_millennium で年代・"
                    "世紀・千年紀で過ぎた日数、"
                    "months_elapsed_in_decade / "
                    "months_elapsed_in_century / "
                    "months_elapsed_in_millennium で過ぎた"
                    "月数、months_remaining_in_decade / "
                    "months_remaining_in_century / "
                    "months_remaining_in_millennium で残り"
                    "月数、common_years_in_decade / "
                    "common_years_in_century / "
                    "common_years_in_millennium で平年の数、"
                    "first_leap_year_in_decade / "
                    "first_leap_year_in_century / "
                    "first_leap_year_in_millennium で最初の"
                    "うるう年が求められます。"
                )
                print(
                    "months_in_decade / months_in_century / "
                    "months_in_millennium で年代・世紀・"
                    "千年紀の月数、weeks_elapsed_in_decade / "
                    "weeks_elapsed_in_century / "
                    "weeks_elapsed_in_millennium で過ぎた"
                    "週数、weeks_remaining_in_decade / "
                    "weeks_remaining_in_century / "
                    "weeks_remaining_in_millennium で残り"
                    "週数、business_days_elapsed_in_decade / "
                    "business_days_elapsed_in_century / "
                    "business_days_elapsed_in_millennium で"
                    "過ぎた営業日、"
                    "weekend_days_elapsed_in_decade / "
                    "weekend_days_elapsed_in_century / "
                    "weekend_days_elapsed_in_millennium で"
                    "過ぎた週末の日数が求められます。"
                )
                print(":quit で終了します。")
                continue
            if command.startswith(":"):
                print(
                    f"❌ 知らないコマンドです: {command}"
                    "（:quit / :help が使えます）",
                    file=sys.stderr,
                )
                continue
            if not command:
                continue

        if (
            buffer
            and line.strip() == ":quit"
            and not _is_incomplete("\n".join(buffer) + "\n")
        ):
            # 🔀 else 待ちの if は、終了前にそのまま実行する。
            result = execute("\n".join(buffer))
            return 0 if result is None else result

        buffer.append(line)
        source = "\n".join(buffer)
        if _is_incomplete(source):
            continue
        buffer = []

        result = execute(source)
        if result is not None:
            return result


def _configure_streams() -> None:
    # ⌨️ Windows コンソール（cp932 など）でも絵文字や日本語の
    # 出力で落ちないよう、標準入出力を UTF-8 にそろえる。
    # 差し替え済みのストリーム等で失敗したら黙って続行する。
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError, OSError):
            pass


def main(argv: list[str] | None = None) -> int:
    _configure_streams()
    argument_parser = argparse.ArgumentParser(prog="asl")
    argument_parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    subcommands = argument_parser.add_subparsers(dest="command", required=True)

    run_command = subcommands.add_parser(
        "run",
        help="ASL ファイルを実行する",
        epilog=(
            "ファイル名の後ろに書いた引数は、プログラムから "
            "args() で文字列のリストとして受け取れます。"
            "例: asl run shopping.asl 卵 牛乳"
        ),
    )
    run_command.add_argument("file")
    # ⌨️ ファイル名の後ろはすべてプログラムへの引数として渡す
    # （- で始まるものも含む。先頭の -- は区切りとして読み飛ばす）。
    run_command.add_argument(
        "arguments",
        nargs=argparse.REMAINDER,
        help="プログラムへ渡す引数（args() で受け取る）",
    )
    repl_command = subcommands.add_parser(
        "repl",
        help="対話モードで 1 行ずつ実行する",
        epilog=(
            "repl の後ろに書いた引数は、対話モードから "
            "args() で文字列のリストとして受け取れます。"
            "例: asl repl 卵 牛乳"
        ),
    )
    repl_command.add_argument(
        "arguments",
        nargs=argparse.REMAINDER,
        help="対話モードへ渡す引数（args() で受け取る）",
    )
    check_command = subcommands.add_parser(
        "check",
        help="実行せずに構文だけを確かめる",
        epilog=(
            "字句解析と構文解析だけを行い、プログラムは実行しません。"
            "複数ファイルをまとめて確認でき、失敗したファイルは"
            "すべて報告します。例: asl check examples/hello.asl"
        ),
    )
    check_command.add_argument(
        "files",
        nargs="+",
        help="確認する ASL ファイル",
    )
    format_command = subcommands.add_parser(
        "format",
        help="字下げを整える（--check は確認だけ、--write は書き換え）",
    )
    format_command.add_argument("files", nargs="+", help="整える ASL ファイル")
    format_mode = format_command.add_mutually_exclusive_group()
    format_mode.add_argument(
        "--check", action="store_true", help="整っているか確認する"
    )
    format_mode.add_argument(
        "--write", action="store_true", help="その場で書き換える"
    )
    subcommands.add_parser(
        "lsp",
        help="言語サーバーを標準入出力で起動する（エディタ用）",
    )

    args = argument_parser.parse_args(argv)

    if args.command == "lsp":
        from .lsp import main as lsp_main

        return lsp_main()

    if args.command == "format":
        return _format_files(args.files, check=args.check, write=args.write)

    if args.command == "repl":
        try:
            return run_repl(
                arguments=_program_arguments(args.arguments)
            )
        except BrokenPipeError:
            return 1

    if args.command == "check":
        try:
            return _check_files(args.files)
        except BrokenPipeError:
            return 1

    # 📖 読込・構文解析と実行を分ける。実行中の入出力エラーや
    # ask の入力デコード失敗を、ソースファイルの問題として
    # 誤って表示しないため。
    try:
        program = _load_source_file(args.file)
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
        return _fail("入れ子が深すぎます")

    try:
        Evaluator(
            source_path=args.file,
            arguments=_program_arguments(args.arguments),
        ).evaluate(program)
    except BrokenPipeError:
        # ⌨️ 出力先が閉じられた（パイプの受け手が終わった）。
        # 終了時の flush で再度出ないよう標準出力を付け替える。
        try:
            devnull = open(os.devnull, "w", encoding="utf-8")
            sys.stdout = devnull
        except OSError:
            pass
        return 1
    except UnicodeDecodeError:
        return _fail("入力の文字コードが UTF-8 ではありません")
    except SyntaxError as error:
        return _fail(f"構文エラー: {error}")
    except RecursionError:
        # 🔁 RuntimeError のサブクラスだが、そのまま出すと英語の
        # "maximum recursion depth exceeded" になってしまう。
        return _fail("入れ子が深すぎます")
    except KeyboardInterrupt:
        return _fail("中断しました")
    except OSError as error:
        return _fail(f"実行中に入出力エラーが起きました ({error})")
    except RuntimeError as error:
        return _fail(f"実行エラー: {error}")

    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
