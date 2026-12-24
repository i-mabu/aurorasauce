# ⚙️ 評価器（Evaluator）
# AST を実行する。変数は Environment（名前→値の辞書）に保持し、
# say は「AURORA: 値」の形で標準出力に書く。
# レシピ（関数）は名前→定義の辞書に保持し、呼び出しのたびに
# ローカルの Environment を作る。ローカルからグローバルは読めるが、
# レシピ内の add / 代入はローカルに閉じる（外は書き換えない）。
# 値の型は数値（int / float を区別しない）・文字列・真偽値・リスト・
# 辞書の 5 種。リストと辞書は参照で受け渡し、代入・引数・戻り値で
# 写しは作らない（書き換えは同じ値を見る全員に届く）。
# Python の bool は int のサブクラスなので、数値として扱う箇所では
# 必ず先に bool を弾く。誤りは行番号付きの日本語の実行エラー。
# 文字列操作と変換も組み込みレシピとして呼ぶ（Phase 5）。文字列は
# 書き換えられない値で、添字では 1 文字を取り出すだけにする。
# 辞書（Phase 6）のキーは文字列だけで、基本操作も組み込みレシピ。
# エラー処理（Phase 7）の try / rescue が受け止めるのは、言語の
# 実行エラー（AslRuntimeError）だけ。構文エラー・Ctrl-C・深すぎる
# 再帰・内部の不具合は受け止めず、そのまま外へ出す。
# 条件繰り返し（Phase 8）の while は条件が成り立つ間繰り返し、
# break / continue は一番内側の繰り返しだけに効く。無限ループへの
# 備えとして、while 1 回の実行は上限回数で日本語エラーにする。
# 数値まわり（Phase 9）の丸め・絶対値・最大最小・平方根・累乗・
# 乱数も組み込みレシピとして呼ぶ。乱数は種（seed）を固定すれば
# 同じ並びを再現でき、余りは % 演算子で求める。
# ファイル分割（Phase 10）の import は、別ファイルの文を書いた
# 場所でそのまま実行する。同じファイルの二重取り込みは 1 回だけに
# し、循環取り込みは日本語エラーにする。取り込んだファイルで
# 起きたエラーは「ファイル名:行番号:」の形で場所を示す。
# 日付・時刻（Phase 11）は新しい値の型を作らず、文字列で表す
# （日付は "2026-12-23"、日時は "2026-12-23 13:05:09"）。
# 現在時刻の取得先は評価器へ差し込めるので、テストでは固定できる。
# ファイルの読み書き（Phase 12）も組み込みレシピとして呼ぶ。
# 相対パスは作業フォルダを基準にし（コードの取り込みである
# import とは基準が違う）、内容は UTF-8 の文字列として扱う。
# 改行の変換はせず、書いた内容をそのまま読み戻せる。
# JSON の読み書き（Phase 13）も組み込みレシピとして呼ぶ。
# 辞書・リスト・文字列・数値・真偽値はそのまま行き来でき、
# 言語に無い null は日本語エラーにする（黙って別の値にしない）。
# リスト操作の拡充（Phase 14）の並び替え・逆順・検索・合計・
# 平均も組み込みレシピとして呼ぶ。push / pop と違い、元の
# リストは変えずに新しいリストや値を返す。
# コマンドライン引数（Phase 15）は args() で文字列のリストとして
# 受け取る。呼び出すたびに新しいリストを返すので、受け取った
# リストを書き換えても次に受け取る引数は変わらない。
# 環境変数（Phase 16）は env("名前") で文字列として読み取るだけ
# （書き換えはしない）。無ければ空の文字列、2 つ目の引数で既定値
# を渡せる。あるかどうかは has_env("名前") で確かめる。読み取り
# 先は評価器へ差し込めるので、テストでは固定できる。
# 時間待ち（Phase 17）は wait(秒数) で指定した秒数だけ待つ。
# 0 秒から 3600 秒（1 時間）までで、小数も書ける。待っている
# 間の Ctrl-C はそのまま中断として外へ出す（try / rescue では
# 受け止めない）。待つ処理は評価器へ差し込めるので、テストでは
# 実際に待たずに検証できる。
# 型の確認（Phase 18）は type_of(値) で型名を文字列で返し、
# is_number(値) などの判定も組み込みレシピとして呼ぶ。数値は
# 整数と小数を区別しない型のまま、is_integer / is_decimal で
# 値が整数か小数かだけを確かめられる。
# 文字列の整形（Phase 19）は format(書式, 値...) で書式文字列の
# {} に値を埋め込む。{0} の位置指定や {:.2f} のような小数点以下
# の桁数、幅・寄せ・符号・桁区切り・百分率も書ける。書式の
# 誤りは行番号付きの日本語エラーにする。
# 文字列の拡充（Phase 24）の繰り返し・左右と中央への埋め・行への
# 分割も組み込みレシピとして呼ぶ。幅は表示幅ではなく文字数で
# 数え、繰り返しと埋めの結果は上限文字数までに抑える。
# ファイル操作の拡充（Phase 25）の一覧・フォルダ作成・削除・
# 名前変更・複写・大きさも組み込みレシピとして呼ぶ。上書きや
# フォルダの削除のような取り返しのつかない操作は、行番号付きの
# 日本語エラーで止める（黙って消したり上書きしたりしない）。
# CSV の読み書き（Phase 26）も組み込みレシピとして呼ぶ。行の
# リストと、見出し行を使う辞書のリストの 2 形式を用意し、読んだ
# 値はすべて文字列にする（数として使うときは number で変換）。
# 正規表現（Phase 27）も組み込みレシピとして呼ぶ。一致確認・
# 取り出し・置換・分割を用意し、終わらなくなるほど重いパターン
# （繰り返すグループの中の繰り返しや選択肢、後方参照、先読み・
# 後読みなど）は行番号付きの日本語エラーで止める。
# ハッシュと符号化（Phase 28）も組み込みレシピとして呼ぶ。
# 文字列を UTF-8 のバイト列として扱い、ハッシュは小文字の
# 16 進数、符号化は Base64・16 進数・URL の形で返す。
# どれも暗号化ではない（符号化は誰でも戻せる）。
# 乱数と種の拡充（Phase 29）も組み込みレシピとして呼ぶ。
# 小数の乱数と、リストからの選択・抽出・並び替えを用意し、
# 種は整数のほか文字列でも固定できる。どれも既存の random /
# seed と同じ生成器の並びを使い、種を固定すれば再現できる。
# 辞書とリストの拡充（Phase 30）も組み込みレシピとして呼ぶ。
# 辞書の結合・絞り込み・組への変換と、リストの切り取り・
# 平ら化・分割・対応付けを用意し、どれも元の値は変えずに
# 新しい辞書・リストや値を返す（中身は参照で受け渡す）。
# 文字列の拡充 2（Phase 33）も組み込みレシピとして呼ぶ。
# 先頭・末尾の確認、出現回数と位置、先頭からの切り取り、
# 単語への分割、指定した文字数への折り返しを用意する。
# 文字数は表示幅ではなく count と同じ数え方にする。
# 数値の拡充 2（Phase 35）も組み込みレシピとして呼ぶ。
# 切り捨て除算・符号・範囲への収めと確認・線形補間と
# 範囲の変換・最大公約数と最小公倍数・偶奇・桁数を
# 指定した丸めを用意する。
# 日付と時刻の拡充 2（Phase 39）も組み込みレシピとして
# 呼ぶ。曜日の短縮・平日判定、年内の位置、週・年の初めと
# 終わり、期間の長さと日本語表記、営業日の加減を用意する。
# 乱数の拡充 2（Phase 45）も組み込みレシピとして呼ぶ。
# 重み付き・復元ありの抽選、確率判定、正規・三角・指数・
# ポアソン・二項・幾何の分布、サイコロ、宝くじ式の抽選、
# ランダムウォークを用意し、種を固定すれば再現できる。
# データ形式の拡充 2（Phase 52）も組み込みレシピとして呼ぶ。
# JSON Lines の検証、キーを並び替えた JSON、JSON と CSV の
# 相互変換、クエリ文字列、キーと値の行、Markdown 表を用意する。
# 正規表現の拡充 2（Phase 53）も組み込みレシピとして呼ぶ。
# 先頭・末尾と空文字列への一致、位置を指定した抽出、グループや
# 行の抽出、最後の一致とグループだけの置換、マスクを用意する。
# 符号化とハッシュの拡充 2（Phase 54）も組み込みレシピとして
# 呼ぶ。SHA-224 / SHA3、Base32、Base64 の標準形と URL 用の
# 相互変換、空白を + にする URL 符号化、チェックサムと
# 方式を指定したハッシュの照合を用意する。
# 乱数の拡充 3（Phase 56）も組み込みレシピとして呼ぶ。
# 重み付きの複数抽選と重複なし抽出、グループ分け、元の位置に
# 残らない並び替え、位置の順列、対数正規・ベータ・ガンマ・
# ワイブル・コーシー・ラプラス・負の二項・超幾何の分布を
# 用意し、種を固定すれば再現できる。

import base64
import binascii
import csv
import datetime
import hashlib
import hmac
import html
import io
import json
import math
import os
import re
import secrets
import time
import tomllib
import unicodedata
import zlib
from collections.abc import Callable, Iterable, Mapping
from decimal import ROUND_HALF_UP, Decimal, localcontext
from pathlib import Path
from urllib.parse import quote_plus, unquote_plus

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
from .lexer import Lexer
from .parser import Parser


class AslRuntimeError(RuntimeError):
    """言語の実行エラー。try / rescue で受け止められるのはこれだけ。

    Python の RuntimeError のサブクラスなので、CLI の既存の
    エラー境界（日本語表示＋終了コード 1）はそのまま働く。
    """


class InputEndedError(AslRuntimeError):
    """ask の入力が終わっていた（EOF）ことを表す実行エラー。

    ファイル実行では通常の実行エラーとして終了コード 1 になり、
    対話モードではセッションの終了として扱えるよう型を分ける。
    try の中では rescue で受け止めて代わりの処理へ進める。
    """


class Environment:
    """変数の置き場。定義・代入・参照のたびに存在チェックを行う。

    parent がある場合はレシピのローカルスコープで、参照だけが
    親（グローバル）へ抜ける。add と代入は常にこのスコープに
    閉じるので、レシピの中から外の変数は書き換えられない。
    """

    def __init__(self, parent: "Environment | None" = None) -> None:
        self.bindings: dict[str, object] = {}
        self.parent = parent

    def define(self, name: str, value: object, line: int) -> None:
        # 🍳 同じスコープでの再宣言だけを弾く。レシピ内で外と同名の
        # 材料を用意するのは、ローカルで隠す形として認める。
        if name in self.bindings:
            raise AslRuntimeError(
                f"line {line}: 変数 '{name}' はすでに定義されています"
            )
        self.bindings[name] = value

    def assign(self, name: str, value: object, line: int) -> None:
        if name in self.bindings:
            self.bindings[name] = value
            return
        if self.parent is not None and name in self.parent.bindings:
            # 🍳 外にある変数への代入は、ローカルに写しを作って
            # そちらを書き換える。外の値は変わらない。
            self.bindings[name] = value
            return
        raise AslRuntimeError(
            f"line {line}: 変数 '{name}' は定義されていません"
        )

    def lookup(self, name: str, line: int) -> object:
        if name in self.bindings:
            return self.bindings[name]
        if self.parent is not None:
            return self.parent.lookup(name, line)
        raise AslRuntimeError(
            f"line {line}: 変数 '{name}' は定義されていません"
        )


class _BreakSignal(Exception):
    """break で一番内側の繰り返しを抜ける合図。"""

    def __init__(self, line: int) -> None:
        super().__init__()
        self.line = line


class _ContinueSignal(Exception):
    """continue で一番内側の繰り返しの次の回へ進む合図。"""

    def __init__(self, line: int) -> None:
        super().__init__()
        self.line = line


class _ServeSignal(Exception):
    """serve でレシピの実行を終え、値を呼び出し元へ運ぶ合図。"""

    def __init__(self, value: object, line: int) -> None:
        super().__init__()
        self.value = value
        self.line = line


# 🍳 serve のないレシピが「値を返さなかった」ことを表す目印。
_NO_VALUE = object()

# 🔁 while の無限ループへの備え。1 回の while 実行でこの回数を
# 超えたら、条件が変わっていない可能性を知らせる日本語エラーにする
# （try / rescue で受け止められる）。repeat は回数が決まっている
# ため上限は付けない。入れ子の while では内側ごとに数え直す。
_WHILE_LIMIT = 1_000_000

# ⏳ wait の上限。書き間違いで何日も止まらないよう、1 回の待ちは
# 3600 秒（1 時間）までにする。長く待ちたい場合は繰り返しで分ける。
_WAIT_LIMIT = 3600

# 🧺 リストと文字列の基本操作・変換は組み込みレシピとして呼ぶ。
# 同名のレシピを自分で定義した場合はそちらが優先される
# （従来のプログラムを壊さない）。予約語ではない。
_BUILTIN_ARITY = {
    "count": 1,
    "push": 2,
    "pop": 1,
    "number": 1,
    "text": 1,
    "contains": 2,
    "replace": 3,
    "slice": 3,
    "trim": 1,
    "upper": 1,
    "lower": 1,
    "split": 2,
    "join": 2,
    # 🔤 文字列の拡充（Phase 24）。埋める文字は省略でき、省略した
    # 場合は半角空白で埋める。
    "repeat_text": 2,
    "pad_left": (2, 3),
    "pad_right": (2, 3),
    "pad_center": (2, 3),
    "split_lines": 1,
    # 🔤 文字列の拡充 2（Phase 33）。先頭・末尾の確認、出現回数
    # と位置、先頭からの切り取り、単語分割、折り返し。
    "starts_with": 2,
    "ends_with": 2,
    "count_text": 2,
    "find_text": 2,
    "take_text": 2,
    "drop_text": 2,
    "split_words": 1,
    "wrap_text": 2,
    # 🔤 文字列の拡充 3（Phase 38）。行数・単語数の数え上げ、
    # 最後の出現位置、回数を指定した置換、先頭・末尾の
    # 取り除きと空白の除去、行の字下げ・字上げ・番号付けと
    # 行のリストの結合。
    "count_lines": 1,
    "count_words": 1,
    "find_last_text": 2,
    "replace_times": 4,
    "remove_prefix": 2,
    "remove_suffix": 2,
    "trim_left": 1,
    "trim_right": 1,
    "indent_lines": 2,
    "dedent_lines": 1,
    "number_lines": 1,
    "join_lines": 1,
    # 🔤 文字列の拡充 4（Phase 49）。判定・大文字小文字の変換・
    # 空白の整形・切り詰め・先頭と末尾の保証。truncate_text の
    # 省略記号は省略できる。
    "is_blank": 1,
    "is_digits": 1,
    "is_letters": 1,
    "is_palindrome": 1,
    "capitalize_text": 1,
    "title_case": 1,
    "swap_case": 1,
    "reverse_text": 1,
    "collapse_spaces": 1,
    "truncate_text": (2, 3),
    "ensure_prefix": 2,
    "ensure_suffix": 2,
    # 🔤 文字列の拡充 5（Phase 60）。識別子形式への変換、
    # 正規化・アクセント除去・連続の圧縮・回転、塊・文・
    # 区切りでの分割、ASCII・英数字の判定。normalize_text の
    # 形式と squeeze_chars の対象文字は省略できる。
    "snake_case": 1,
    "camel_case": 1,
    "kebab_case": 1,
    "normalize_text": (1, 2),
    "strip_accents": 1,
    "squeeze_chars": (1, 2),
    "rotate_text": 2,
    "split_chunks": 2,
    "split_sentences": 1,
    "partition_text": 2,
    "rpartition_text": 2,
    "is_ascii": 1,
    "is_alphanumeric": 1,
    # 🔤 文字列の拡充 6（Phase 71）。識別子形式と文頭形式への
    # 変換、頭文字と単語の抽出、文字の集計、編集距離、
    # 候補リストによる包含判定。initials の区切りは省略できる。
    "pascal_case": 1,
    "constant_case": 1,
    "sentence_case": 1,
    "initials": (1, 2),
    "first_word": 1,
    "last_word": 1,
    "longest_word": 1,
    "shortest_word": 1,
    "char_counts": 1,
    "most_common_char": 1,
    "edit_distance": 2,
    "contains_any": 2,
    "contains_all": 2,
    # 🔤 文字列の拡充 7（Phase 82）。識別子形式への変換、
    # 単語の並び替えと抽出、行の抽出、単語・文字の集計、
    # 平均単語長、アナグラムとハミング距離の判定。
    "dot_case": 1,
    "train_case": 1,
    "reverse_words": 1,
    "sort_words": 1,
    "nth_word": 2,
    "first_line": 1,
    "last_line": 1,
    "word_counts": 1,
    "most_common_word": 1,
    "least_common_char": 1,
    "average_word_length": 1,
    "is_anagram": 2,
    "hamming_distance": 2,
    # 🔤 文字列の拡充 8（Phase 93）。候補リストによる先頭・
    # 末尾の判定、1 回だけ現れる文字の抽出、交互の大文字小文字、
    # ROT13 とシーザー暗号、伏せ字、行の整理、パングラムと
    # アイソグラムの判定。mask_text の残す文字数は省略できる。
    "starts_with_any": 2,
    "ends_with_any": 2,
    "first_unique_char": 1,
    "last_unique_char": 1,
    "alternating_case": 1,
    "rot13_text": 1,
    "caesar_shift": 2,
    "mask_text": (1, 2),
    "remove_empty_lines": 1,
    "sort_lines": 1,
    "unique_lines": 1,
    "is_pangram": 1,
    "is_isogram": 1,
    # 🔤 文字列の拡充 9（Phase 104）。候補リストによる検索・
    # 置き換え・分割、指定した文字の取り除き、ひらがなと
    # カタカナの変換と判定。
    "find_any": 2,
    "find_last_any": 2,
    "count_any": 2,
    "replace_any": 3,
    "remove_any": 2,
    "split_any": 2,
    "trim_chars": 2,
    "trim_left_chars": 2,
    "trim_right_chars": 2,
    "hiragana_to_katakana": 1,
    "katakana_to_hiragana": 1,
    "is_hiragana": 1,
    "is_katakana": 1,
    # 🔤 文字列の拡充 10（Phase 115）。単語と行の抽出、行の
    # 逆順、文字の並び替え、重複のない単語・文字、最長・
    # 最短の行、行・単語の長さ、単語の種類数。
    "take_words": 2,
    "drop_words": 2,
    "take_lines": 2,
    "drop_lines": 2,
    "reverse_lines": 1,
    "sort_chars": 1,
    "unique_words": 1,
    "unique_chars": 1,
    "longest_line": 1,
    "shortest_line": 1,
    "line_lengths": 1,
    "word_lengths": 1,
    "count_unique_words": 1,
    # 🔤 文字列の拡充 11（Phase 126）。中央の文字・単語、
    # 間隔ごとの単語・文字、長さでの単語の絞り込み、範囲の
    # 逆順、単語ごとの逆順、長さ順の単語、単語の前後への
    # 文字列の追加、母音・子音の件数、同じ文字だけかの判定。
    "center_chars": 1,
    "center_words": 1,
    "every_nth_word": 2,
    "every_nth_char": 2,
    "words_at_least_length": 2,
    "words_at_most_length": 2,
    "reverse_range_chars": 3,
    "reverse_each_word": 1,
    "sort_words_by_length": 1,
    "wrap_words": 3,
    "count_vowels": 1,
    "count_consonants": 1,
    "is_all_same_char": 1,
    # 🔤 文字列の拡充 12（Phase 137）。前半・後半と偶数・
    # 奇数位置の文字・単語、最短・最長単語の取り除き、
    # 範囲の並び替えと回転、長さ範囲内の単語と件数、
    # 文字の種類数。
    "first_half_chars": 1,
    "second_half_chars": 1,
    "even_index_chars": 1,
    "odd_index_chars": 1,
    "even_index_words": 1,
    "odd_index_words": 1,
    "remove_shortest_word": 1,
    "remove_longest_word": 1,
    "sort_range_chars": 3,
    "rotate_range_chars": 4,
    "words_between_lengths": 3,
    "count_words_between": 3,
    "count_distinct_chars": 1,
    "keys": 1,
    "values": 1,
    "has": 2,
    "remove": 2,
    # 📖 辞書とリストの拡充（Phase 30）。辞書は結合・既定値付き
    # の取り出し・キーの絞り込み・組のリストとの相互変換、
    # リストは先頭と末尾・切り取り・平ら化・分割・対応付けと
    # 辞書リストからの値の取り出し。どれも元の値は変えない。
    "merge_dicts": 2,
    "get_or": 3,
    "pick": 2,
    "omit": 2,
    "entries": 1,
    "from_entries": 1,
    # 📖 辞書の拡充 2（Phase 37）。値の変換・絞り込み、キーと
    # 値の反転、キーの改名、既定値で埋める、入れ子の既定値
    # 付き取得、値による検索、キーと値のリストからの作成、
    # キー・値による並び替え。並び替えの向きは省略できる。
    "map_values": 2,
    "filter_type": 2,
    "keep_value": 2,
    "drop_value": 2,
    "invert_dict": 1,
    "rename_keys": 2,
    "fill_defaults": 2,
    "get_path": 2,
    "get_path_or": 3,
    "has_value": 2,
    "keys_with_value": 2,
    "zip_dict": 2,
    "sort_dict_by_key": (1, 2),
    "sort_dict_by_value": (1, 2),
    # 📖 辞書の拡充 3（Phase 48）。値の集計、キーと値の比較、
    # 深い結合・平ら化・接頭辞付け・倍率変換。平ら化の
    # 区切りは省略できる。
    "sum_values": 1,
    "average_values": 1,
    "min_entry": 1,
    "max_entry": 1,
    "type_counts": 1,
    "common_keys": 2,
    "diff_keys": 2,
    "changed_keys": 2,
    "deep_merge": 2,
    "flatten_dict": (1, 2),
    "prefix_keys": 2,
    "scale_values": 2,
    # 📖 辞書の拡充 4（Phase 59）。キーの変換、平ら化の
    # 逆向き、値の集計、上位・下位の組、入れ子のパス操作、
    # 辞書同士の差分。unflatten_dict の区切りは省略できる。
    "map_keys": 2,
    "suffix_keys": 2,
    "strip_key_prefix": 2,
    "unflatten_dict": (1, 2),
    "value_counts": 1,
    "median_values": 1,
    "product_values": 1,
    "top_entries": 2,
    "bottom_entries": 2,
    "has_path": 2,
    "set_path": 3,
    "remove_path": 2,
    "dict_diff": 2,
    # 📖 辞書の拡充 5（Phase 70）。並びの逆転・先頭からの
    # 抽出、キーの接頭辞・接尾辞での絞り込みと接尾辞外し、
    # 値ごとのキー集め、数値辞書の加減・割合化・集計。
    "reverse_dict": 1,
    "take_entries": 2,
    "drop_entries": 2,
    "filter_key_prefix": 2,
    "filter_key_suffix": 2,
    "strip_key_suffix": 2,
    "keys_by_value": 1,
    "add_dicts": 2,
    "subtract_dicts": 2,
    "normalize_values": 1,
    "range_values": 1,
    "variance_values": 1,
    "stddev_values": 1,
    # 📖 辞書の拡充 6（Phase 81）。末尾からの抽出と組の取得、
    # キーの部分一致、キー一覧からの作成、数値辞書の乗算・
    # 範囲への収め・丸め・累積・順位、値の種類の抽出。
    # round_values の桁数は省略できる。
    "take_last_entries": 2,
    "drop_last_entries": 2,
    "first_entry": 1,
    "last_entry": 1,
    "entry_at": 2,
    "filter_key_contains": 2,
    "dict_from_keys": 2,
    "multiply_dicts": 2,
    "clamp_values": 3,
    "round_values": (1, 2),
    "cumulative_values": 1,
    "rank_values": 1,
    "distinct_values": 1,
    # 📖 辞書の拡充 7（Phase 92）。型・値による検索と重複の
    # 判定、値の入れ替え・組の移動・回転・キー長での
    # 並び替え、数値辞書の除算、値の範囲での絞り込み、
    # 幾何平均と調和平均。並び替えの向きは省略できる。
    "keys_with_type": 2,
    "entry_with_value": 2,
    "last_entry_with_value": 2,
    "count_entries_with_value": 2,
    "has_duplicate_values": 1,
    "swap_keys": 3,
    "move_key": 3,
    "rotate_entries": 2,
    "sort_dict_by_key_length": (1, 2),
    "divide_dicts": 2,
    "filter_value_range": 3,
    "geometric_mean_values": 1,
    "harmonic_mean_values": 1,
    # 📖 辞書の拡充 8（Phase 103）。キーの接頭辞・接尾辞・
    # 部分一致での検索、1 キーの改名、無いキーへの追加、
    # 値の置き換え、型の除外、値の長さでの並び替え、
    # キー長の件数と最長・最短キー、二乗和と二乗平均平方根。
    # 並び替えの向きは省略できる。
    "keys_starting_with": 2,
    "keys_ending_with": 2,
    "keys_containing": 2,
    "rename_key": 3,
    "put_if_absent": 3,
    "replace_dict_value": 3,
    "drop_type": 2,
    "sort_dict_by_value_length": (1, 2),
    "key_length_counts": 1,
    "longest_key": 1,
    "shortest_key": 1,
    "sum_squares_values": 1,
    "root_mean_square_values": 1,
    # 📖 辞書の拡充 9（Phase 114）。範囲・位置・大きさでの
    # 抽出、しきい値でのキー検索、空の値の取り除き、不足
    # キーの補充、型ごとのキー集め、数値への加算、値の
    # 長さの集計。
    "slice_entries": 3,
    "split_entries": 2,
    "chunk_entries": 2,
    "keys_above_value": 2,
    "keys_below_value": 2,
    "remove_empty_values": 1,
    "fill_missing_keys": 3,
    "group_keys_by_type": 1,
    "increment_values": 2,
    "value_length_counts": 1,
    "total_value_length": 1,
    "longest_value_key": 1,
    "shortest_value_key": 1,
    # 📖 辞書の拡充 10（Phase 125）。しきい値以上・以下での
    # キー検索、中央・間隔ごとの組の抽出、範囲の逆順、
    # 文字列値の囲み、数値の符号・絶対値・逆数への変換、
    # 正・負・0 の件数と値の長さの平均。
    "keys_at_least_value": 2,
    "keys_at_most_value": 2,
    "center_entries": 1,
    "every_nth_entry": 2,
    "reverse_range_entries": 3,
    "wrap_values": 3,
    "negate_values": 1,
    "absolute_values": 1,
    "reciprocal_values": 1,
    "count_positive_values": 1,
    "count_negative_values": 1,
    "count_zero_values": 1,
    "average_value_length": 1,
    # 📖 辞書の拡充 11（Phase 136）。前半・後半と偶数・
    # 奇数位置の組の抽出、最小・最大の組の取り除き、
    # 範囲の並び替えと回転、範囲内のキーと件数、
    # 値の 2 乗・平方根・符号への変換。
    "first_half_entries": 1,
    "second_half_entries": 1,
    "even_index_entries": 1,
    "odd_index_entries": 1,
    "remove_min_entry": 1,
    "remove_max_entry": 1,
    "sort_range_entries": 3,
    "rotate_range_entries": 4,
    "keys_between_values": 3,
    "count_values_between": 3,
    "square_values": 1,
    "sqrt_values": 1,
    "sign_values": 1,
    "first": 1,
    "last": 1,
    "take": 2,
    "drop": 2,
    "flatten": 1,
    "chunk": 2,
    "zip_lists": 2,
    "pluck": 2,
    # 🧺 リストの拡充 2（Phase 36）。範囲生成・回転・位置を
    # 指定した挿入・削除・置換・交換、値による削除・置換・
    # 数え上げ、最後の位置、部分リスト、値の繰り返し。
    # range_list の刻みは省略できる。
    "range_list": (2, 3),
    "rotate": 2,
    "insert_at": 3,
    "remove_at": 2,
    "replace_at": 3,
    "swap_at": 3,
    "remove_value": 2,
    "replace_value": 3,
    "count_value": 2,
    "last_index_of": 2,
    "slice_list": 3,
    "repeat_value": 2,
    # 🧺 リストの拡充 3（Phase 47）。要素の変換と型による
    # 絞り込み、値による二分・位置での分割、窓、結合と
    # 交互の結合、転置、対応付けの逆向き、番号付け、累積和と
    # 隣との差。concat_lists はリストを 2 個以上渡せる。
    "map_list": 2,
    "filter_list_type": 2,
    "partition_value": 2,
    "split_at": 2,
    "windows": 2,
    "concat_lists": "2+",
    "interleave": 2,
    "transpose": 1,
    "unzip_lists": 1,
    "enumerate_list": 1,
    "cumulative_sum": 1,
    "differences": 1,
    # 🧺 リストの拡充 4（Phase 58）。隣り合う重複の圧縮と
    # 連続の数え上げ、値での分割、位置の検索、先頭・末尾の
    # 一致と共通部分、位置の要素の移動、並んだリストへの
    # 挿入と並びの確認、2 個ずつの組分け。
    # is_sorted_list の向きは省略できる。
    "dedupe_adjacent": 1,
    "runs_of": 1,
    "split_by_value": 2,
    "indices_of": 2,
    "starts_with_list": 2,
    "ends_with_list": 2,
    "common_prefix": 1,
    "common_suffix": 1,
    "move_to_front": 2,
    "move_to_back": 2,
    "insert_sorted": 2,
    "is_sorted_list": (1, 2),
    "pair_up": 1,
    # 🧺 リストの拡充 5（Phase 69）。先頭の値による抽出、
    # 間隔を空けた抽出、前後への埋め、範囲の削除とリストの
    # 挿入、最小・最大の位置、最長の連続、全部同じかの判定、
    # 先頭からの部分リスト、深い平ら化。
    # every_nth の開始位置は省略できる。
    "take_while_value": 2,
    "drop_while_value": 2,
    "every_nth": (2, 3),
    "pad_start_list": 3,
    "pad_end_list": 3,
    "remove_range": 3,
    "insert_list_at": 3,
    "arg_min": 1,
    "arg_max": 1,
    "longest_run": 1,
    "all_equal": 1,
    "prefixes": 1,
    "flatten_deep": 1,
    # 🧺 リストの拡充 6（Phase 80）。末尾からの部分リストと
    # 抽出、値の手前・その場所からの抽出、リストの繰り返しと
    # 範囲の置き換え、種類数・最頻の値・最も少ない値・割合、
    # 回文の判定、連続した部分の包含判定。
    "suffixes": 1,
    "take_last": 2,
    "drop_last": 2,
    "take_until_value": 2,
    "drop_until_value": 2,
    "repeat_list": 2,
    "replace_range": 4,
    "count_distinct": 1,
    "mode_value": 1,
    "least_common_value": 1,
    "value_ratio": 2,
    "is_palindrome_list": 1,
    "contains_sublist": 2,
    # 🧺 リストの拡充 7（Phase 91）。連続した部分の検索・
    # 置換・取り除き、重複や個数による集計と判定、隣り合う
    # 組、連続の展開、末尾からの取り出し。
    "index_of_sublist": 2,
    "last_index_of_sublist": 2,
    "count_sublist": 2,
    "replace_sublist": 3,
    "remove_sublist": 2,
    "duplicate_values": 1,
    "singleton_values": 1,
    "values_with_count": 2,
    "has_duplicates": 1,
    "all_distinct": 1,
    "adjacent_pairs": 1,
    "expand_runs": 1,
    "nth_from_end": 2,
    # 🧺 リストの拡充 8（Phase 102）。最後の値の取り除きと
    # 最初・最後の値の置き換え、先頭・末尾の値の取り除き、
    # 連続した同じ値の組分け、均等な切り分け、間隔を空けた
    # 窓、連続の長さと値、共通する種類の数え上げと包含・
    # 共通なしの判定。
    "remove_last_value": 2,
    "replace_first_value": 3,
    "replace_last_value": 3,
    "trim_start_value": 2,
    "trim_end_value": 2,
    "group_consecutive": 1,
    "split_into": 2,
    "windows_with_step": 3,
    "run_lengths": 1,
    "run_values": 1,
    "count_common": 2,
    "is_subset": 2,
    "is_disjoint": 2,
    # 🧺 リストの拡充 9（Phase 113）。位置の並びでの抽出・
    # 取り除き・置き換え、要素の移動、値の並びでの取り除きと
    # 残し、連続の件数と長さ、最頻・最少の値、長さの違う
    # リストの対応付けと埋めた転置。
    "take_at_indices": 2,
    "drop_at_indices": 2,
    "replace_at_indices": 3,
    "move_element": 3,
    "remove_values": 2,
    "keep_values": 2,
    "count_runs": 1,
    "longest_run_length": 1,
    "shortest_run_length": 1,
    "most_common_values": 1,
    "least_common_values": 1,
    "zip_longest_lists": 3,
    "transpose_padded": 2,
    # 🧺 リストの拡充 10（Phase 124）。要素の入れ替えと
    # 範囲の逆順、中央の要素、逆転の数え上げ、単調な連続の
    # 抽出・切り分け、隣り合う組の数え上げと和・積。
    "swap_elements": 3,
    "reverse_range": 3,
    "center_elements": 1,
    "count_inversions": 1,
    "longest_ascending_run": 1,
    "longest_descending_run": 1,
    "split_ascending_runs": 1,
    "split_descending_runs": 1,
    "count_ascending_pairs": 1,
    "count_descending_pairs": 1,
    "count_equal_pairs": 1,
    "adjacent_sums": 1,
    "adjacent_products": 1,
    # 🧺 リストの拡充 11（Phase 135）。前半・後半と偶数・
    # 奇数位置の抽出、局所的な最大・最小、最小・最大要素の
    # 取り除き、範囲の並び替えと回転、隣り合う比、符号の
    # 変化と範囲内の件数。
    "first_half": 1,
    "second_half": 1,
    "even_index_elements": 1,
    "odd_index_elements": 1,
    "local_maxima": 1,
    "local_minima": 1,
    "remove_min_element": 1,
    "remove_max_element": 1,
    "sort_range": 3,
    "rotate_range": 4,
    "adjacent_ratios": 1,
    "count_sign_changes": 1,
    "count_between": 3,
    "floor": 1,
    "ceil": 1,
    "trunc": 1,
    "round": 1,
    "abs": 1,
    "min": 2,
    "max": 2,
    "sqrt": 1,
    "power": 2,
    # 🔢 数値の拡充 2（Phase 35）。0 の側へ切り捨てる除算、
    # 符号、範囲への収めと確認、線形補間と範囲の変換、
    # 最大公約数・最小公倍数、偶奇、桁数を指定した丸め。
    "divide_trunc": 2,
    "sign": 1,
    "clamp": 3,
    "between": 3,
    "lerp": 3,
    "inverse_lerp": 3,
    "map_range": 5,
    "gcd": 2,
    "lcm": 2,
    "is_even": 1,
    "is_odd": 1,
    "round_to": 2,
    # 🔢 数値の拡充 3（Phase 46）。整数まわりと割合まわり。
    "factorial": 1,
    "is_prime": 1,
    "divisors": 1,
    "prime_factors": 1,
    "digit_sum": 1,
    "digit_count": 1,
    "is_multiple_of": 2,
    "is_coprime": 2,
    "percent_of": 2,
    "percent_change": 2,
    "increase_by_percent": 2,
    "decrease_by_percent": 2,
    # 🔢 整数と割合の拡充 2（Phase 57）。整数の性質、進数、割合。
    "is_perfect_square": 1,
    "is_perfect_cube": 1,
    "integer_sqrt": 1,
    "next_prime": 1,
    "prev_prime": 1,
    "prime_count": 1,
    "to_base": 2,
    "from_base": 2,
    "digits_of": (1, 2),
    "from_digits": (1, 2),
    "simplify_fraction": 2,
    "percent_to_fraction": 1,
    "compound_percent": 3,
    # 🔢 整数と割合の拡充 3（Phase 68）。判定・変換・計算。
    "is_triangular_number": 1,
    "triangular_number": 1,
    "combinations": 2,
    "permutations": 2,
    "totient": 1,
    "divisor_count": 1,
    "divisor_sum": 1,
    "is_perfect_number": 1,
    "digital_root": 1,
    "reverse_digits": 1,
    "is_palindrome_number": 1,
    "fraction_to_percent": 2,
    "percent_difference": 2,
    # 🔢 整数と割合の拡充 4（Phase 79）。数論、2 進数の桁、割合。
    "is_abundant_number": 1,
    "is_deficient_number": 1,
    "aliquot_sum": 1,
    "mobius_function": 1,
    "liouville_function": 1,
    "integer_log2": 1,
    "bit_count": 1,
    "bit_length": 1,
    "trailing_zeros": 1,
    "one_bit_ratio": 1,
    "percent_point_change": 2,
    "percent_to_ratio": 1,
    "remaining_percent": 2,
    # 🔢 整数と割合の拡充 5（Phase 90）。判定、計算、割合と分数。
    "is_fibonacci_number": 1,
    "is_harshad_number": 1,
    "is_armstrong_number": 1,
    "is_squarefree": 1,
    "fibonacci_number": 1,
    "catalan_number": 1,
    "double_factorial": 1,
    "primorial": 1,
    "partition_count": 1,
    "ratio_to_percent": 1,
    "percent_of_percent": 2,
    "add_fractions": 4,
    "multiply_fractions": 4,
    # 🔢 整数と割合の拡充 6（Phase 101）。判定、数列、割合と分数。
    "is_pentagonal_number": 1,
    "is_hexagonal_number": 1,
    "is_pronic_number": 1,
    "pentagonal_number": 1,
    "hexagonal_number": 1,
    "lucas_number": 1,
    "bell_number": 1,
    "derangement_count": 1,
    "subtract_fractions": 4,
    "divide_fractions": 4,
    "compare_fractions": 4,
    "percent_to_per_mille": 1,
    "per_mille_to_percent": 1,
    # 🔢 整数と割合の拡充 7（Phase 112）。判定、数列、割合。
    "is_heptagonal_number": 1,
    "is_octagonal_number": 1,
    "is_sphenic_number": 1,
    "heptagonal_number": 1,
    "octagonal_number": 1,
    "tetrahedral_number": 1,
    "lazy_caterer_number": 1,
    "cake_number": 1,
    "percent_to_basis_points": 1,
    "basis_points_to_percent": 1,
    "ratio_to_per_mille": 1,
    "per_mille_to_ratio": 1,
    "per_mille_to_fraction": 1,
    # 🔢 整数と割合の拡充 8（Phase 123）。判定、数列、割合。
    "is_nonagonal_number": 1,
    "is_decagonal_number": 1,
    "is_semiprime_number": 1,
    "nonagonal_number": 1,
    "decagonal_number": 1,
    "square_pyramidal_number": 1,
    "jacobsthal_number": 1,
    "pell_number": 1,
    "ratio_to_basis_points": 1,
    "basis_points_to_ratio": 1,
    "basis_points_to_fraction": 1,
    "fraction_to_per_mille": 2,
    "fraction_to_basis_points": 2,
    # 🔢 整数と割合の拡充 9（Phase 134）。判定、数列、割合。
    "is_hendecagonal_number": 1,
    "is_dodecagonal_number": 1,
    "is_practical_number": 1,
    "hendecagonal_number": 1,
    "dodecagonal_number": 1,
    "pentagonal_pyramidal_number": 1,
    "jacobsthal_lucas_number": 1,
    "pell_lucas_number": 1,
    "ratio_to_parts_per_million": 1,
    "parts_per_million_to_ratio": 1,
    "percent_to_parts_per_million": 1,
    "parts_per_million_to_percent": 1,
    "fraction_to_parts_per_million": 2,
    # 📐 三角関数・指数・対数と定数（Phase 23）。角度はラジアンで
    # 書き、定数も引数なしの組み込みとして呼ぶ（同名レシピ優先）。
    "pi": 0,
    "e": 0,
    "tau": 0,
    "sin": 1,
    "cos": 1,
    "tan": 1,
    "asin": 1,
    "acos": 1,
    "atan": 1,
    "atan2": 2,
    "hypot": 2,
    "degrees": 1,
    "radians": 1,
    "exp": 1,
    "log": (1, 2),
    "log10": 1,
    "log2": 1,
    "random": 2,
    "seed": 1,
    # 🎲 乱数と種の拡充（Phase 29）。小数の乱数と、リストから
    # の選択・重複なしの抽出・並び替え。元のリストは変えない。
    "random_decimal": 0,
    "random_decimal_between": 2,
    "random_choice": 1,
    "random_sample": 2,
    "random_shuffle": 1,
    # 🎲 乱数の拡充 2（Phase 45）。抽選と分布。元のリストは
    # 変えず、種を固定すれば同じ並びを再現できる。
    "weighted_choice": 2,
    "random_choices": 2,
    "random_chance": 1,
    "random_normal": 2,
    "random_triangular": (2, 3),
    "random_exponential": 1,
    "random_poisson": 1,
    "random_binomial": 2,
    "random_geometric": 1,
    "roll_dice": 2,
    "random_lottery": 2,
    "random_walk": 1,
    # 🎲 乱数の拡充 3（Phase 56）。抽選・並び替え・分布。
    "weighted_choices": 3,
    "weighted_sample": 3,
    "random_partition": 2,
    "random_derangement": 1,
    "random_order": 1,
    "random_lognormal": 2,
    "random_beta": 2,
    "random_gamma": 2,
    "random_weibull": 2,
    "random_cauchy": 2,
    "random_laplace": 2,
    "random_negative_binomial": 2,
    "random_hypergeometric": 3,
    # 🎲 乱数の拡充 4（Phase 67）。分布・抽選・並び替え。
    "random_student_t": 1,
    "random_chi_squared": 1,
    "random_f_distribution": 2,
    "random_pareto": 2,
    "random_rayleigh": 1,
    "random_gumbel": 2,
    "random_logistic": 2,
    "random_multinomial": 2,
    "random_dirichlet": 1,
    "weighted_order": 2,
    "random_pairs": 1,
    "random_rotation": 1,
    "random_interleave": 2,
    # 🎲 乱数の拡充 5（Phase 78）。分布・抽選・並び替え。
    "random_beta_prime": 2,
    "random_burr": 2,
    "random_frechet": 2,
    "random_gompertz": 2,
    "random_power": 1,
    "random_von_mises": 2,
    "random_inverse_gaussian": 2,
    "random_bernoulli": 1,
    "random_rademacher": 0,
    "random_subset": (1, 2),
    "random_cut": 1,
    "random_adjacent_swap": 1,
    "random_reverse_segment": 1,
    # 🎲 乱数の拡充 6（Phase 89）。分布・抽選・並び替え。
    "random_half_normal": 1,
    "random_half_cauchy": 1,
    "random_maxwell": 1,
    "random_nakagami": 2,
    "random_rice": 2,
    "random_levy": 2,
    "random_log_series": 1,
    "random_zipf": 1,
    "random_swap": 1,
    "random_move": 1,
    "random_insert": 2,
    "random_remove": 1,
    "random_groups": 2,
    # 🎲 乱数の拡充 7（Phase 100）。分布・抽出・並び替え。
    "random_kumaraswamy": 2,
    "random_arcsine": 2,
    "random_wigner_semicircle": 1,
    "random_yule_simon": 1,
    "random_borel": 1,
    "random_beta_binomial": 3,
    "random_zero_inflated_poisson": 2,
    "random_truncated_normal": 4,
    "random_window": 2,
    "random_chunks": 2,
    "random_replace": 2,
    "random_duplicate": 1,
    "random_shuffle_segment": 1,
    # 🎲 乱数の拡充 8（Phase 111）。分布・抽出・並び替え。
    "random_erlang": 2,
    "random_inverse_gamma": 2,
    "random_lomax": 2,
    "random_hypsecant": 2,
    "random_half_logistic": 1,
    "random_reciprocal": 2,
    "random_skellam": 2,
    "random_sibuya": 1,
    "random_prefix": 1,
    "random_suffix": 1,
    "random_extract": 2,
    "random_remove_many": 2,
    "random_rotate_segment": 1,
    # 🎲 乱数の拡充 9（Phase 122）。分布・抽出・並び替え。
    "random_chi": 1,
    "random_log_logistic": 2,
    "random_birnbaum_saunders": 2,
    "random_raised_cosine": 2,
    "random_continuous_bernoulli": 1,
    "random_irwin_hall": 1,
    "random_bates": 1,
    "random_poisson_binomial": 1,
    "random_segment": 1,
    "random_drop_segment": 1,
    "random_stride": 1,
    "random_reverse_prefix": 1,
    "random_reverse_suffix": 1,
    # 🎲 乱数の拡充 10（Phase 133）。分布・抽選・並び替え。
    "random_exponential_power": 2,
    "random_moyal": 2,
    "random_asymmetric_laplace": 3,
    "random_hermite": 2,
    "random_polya_aeppli": 2,
    "random_neyman_type_a": 2,
    "random_discrete_uniform": 2,
    "random_truncated_exponential": 3,
    "random_shuffle_prefix": 1,
    "random_shuffle_suffix": 1,
    "random_rotate_prefix": 1,
    "random_rotate_suffix": 1,
    "random_interleave_halves": 1,
    "today": 0,
    "now": 0,
    "date": 3,
    "datetime": 6,
    "year": 1,
    "month": 1,
    "day": 1,
    "hour": 1,
    "minute": 1,
    "second": 1,
    "weekday": 1,
    "add_days": 2,
    "add_hours": 2,
    "add_minutes": 2,
    "add_seconds": 2,
    "days_between": 2,
    "seconds_between": 2,
    "format_date": 2,
    # 📅 日時の拡充（Phase 31）。週・月・年の加減と、月・年の
    # 差、曜日番号・週末・うるう年・月の日数、月の初めと終わり。
    "add_weeks": 2,
    "add_months": 2,
    "add_years": 2,
    "months_between": 2,
    "years_between": 2,
    "weekday_number": 1,
    "is_weekend": 1,
    "is_leap_year": 1,
    "days_in_month": 1,
    "start_of_month": 1,
    "end_of_month": 1,
    # 📅 日付と時刻の拡充 2（Phase 39）。曜日の短縮・平日、
    # 年内の通日・ISO 週・四半期、週（月曜始まり）・年の
    # 初めと終わり、分・時間・週の差、期間と日付の日本語
    # 表記、土日を除く営業日の加減と数え上げ。
    "weekday_short": 1,
    "is_weekday": 1,
    "day_of_year": 1,
    "week_of_year": 1,
    "quarter": 1,
    "start_of_week": 1,
    "end_of_week": 1,
    "start_of_year": 1,
    "end_of_year": 1,
    "minutes_between": 2,
    "hours_between": 2,
    "weeks_between": 2,
    "duration_text": 1,
    "date_text": 1,
    "add_business_days": 2,
    "business_days_between": 2,
    # 📅 日付と時刻の拡充 3（Phase 50）。形の判定・前後と
    # 同日の判定、範囲内かの判定と範囲への寄せ、日付の並び、
    # 第何曜日・四半期の初めと終わり、満年齢。
    "is_valid_date": 1,
    "is_valid_datetime": 1,
    "is_before": 2,
    "is_after": 2,
    "is_same_day": 2,
    "is_between_dates": 3,
    "clamp_date": 3,
    "date_range": 2,
    "nth_weekday_of_month": 4,
    "start_of_quarter": 1,
    "end_of_quarter": 1,
    "age_on": 2,
    # 📅 日付と時刻の拡充 4（Phase 61）。月カレンダー・
    # 年の日数・前後の曜日、年度と年度の四半期、元号・
    # 干支・星座・季節の表示、相対的な日の言い方、
    # 期間の重なりと月の並び。
    "month_calendar": 2,
    "days_in_year": 1,
    "next_weekday": 2,
    "prev_weekday": 2,
    "fiscal_year": 1,
    "fiscal_quarter": 1,
    "japanese_era": 1,
    "eto": 1,
    "zodiac_sign": 1,
    "season": 1,
    "relative_day_text": 2,
    "overlap_days": 4,
    "month_range": 2,
    # 📅 日付と時刻の拡充 5（Phase 72）。時刻の形の判定と
    # 抽出、同月・同年の判定、半期・年度の初めと終わり、
    # 月の曜日と営業日の数、月・年の残り日数、ISO 週表記。
    "is_valid_time": 1,
    "time_of_day": 1,
    "seconds_since_midnight": 1,
    "is_same_month": 2,
    "is_same_year": 2,
    "half_year": 1,
    "start_of_fiscal_year": 1,
    "end_of_fiscal_year": 1,
    "weekday_count_in_month": 3,
    "business_days_in_month": 2,
    "days_remaining_in_month": 1,
    "days_remaining_in_year": 1,
    "iso_week_text": 1,
    # 📅 日付と時刻の拡充 6（Phase 83）。同週・同四半期・
    # 同年度の判定、半期の初めと終わり、四半期と年度の
    # 日数・残り日数、年・月の営業日と週末の日数、
    # 年内の通日からの日付、秒数からの時刻。
    "is_same_week": 2,
    "is_same_quarter": 2,
    "is_same_fiscal_year": 2,
    "start_of_half_year": 1,
    "end_of_half_year": 1,
    "days_in_quarter": 1,
    "days_remaining_in_quarter": 1,
    "days_remaining_in_fiscal_year": 1,
    "business_days_in_year": 1,
    "weekend_days_in_month": 2,
    "weekend_days_in_year": 1,
    "date_from_day_of_year": 2,
    "time_from_seconds": 1,
    # 📅 日付と時刻の拡充 7（Phase 94）。同半期・同年度の
    # 四半期・月初めと月終わりの判定、四半期の加減と差、
    # 半期・年度の日数と半期の残り日数、四半期の営業日と
    # 週末の日数、年の曜日の数、ISO 週からの日付。
    "is_same_half_year": 2,
    "is_same_fiscal_quarter": 2,
    "is_first_day_of_month": 1,
    "is_last_day_of_month": 1,
    "add_quarters": 2,
    "quarters_between": 2,
    "days_in_half_year": 1,
    "days_remaining_in_half_year": 1,
    "days_in_fiscal_year": 1,
    "business_days_in_quarter": 1,
    "weekend_days_in_quarter": 1,
    "weekday_count_in_year": 2,
    "date_from_iso_week": 3,
    # 📅 日付と時刻の拡充 8（Phase 105）。年の初めと終わり・
    # 同じ時刻の判定、半期の加減と差・週の残り日数、半期と
    # 年度の営業日と週末の日数・四半期の曜日の数、年度の
    # 四半期の初めと終わり。
    "is_first_day_of_year": 1,
    "is_last_day_of_year": 1,
    "is_same_time": 2,
    "add_half_years": 2,
    "half_years_between": 2,
    "days_remaining_in_week": 1,
    "business_days_in_half_year": 1,
    "weekend_days_in_half_year": 1,
    "business_days_in_fiscal_year": 1,
    "weekend_days_in_fiscal_year": 1,
    "weekday_count_in_quarter": 2,
    "start_of_fiscal_quarter": 1,
    "end_of_fiscal_quarter": 1,
    # 📅 日付と時刻の拡充 9（Phase 116）。四半期の初めと
    # 終わり・うるう日の判定、年代の加減と差、年度の
    # 四半期の日数・残り日数・営業日と週末の日数、半期と
    # 年度の曜日の数、年度の半期の初めと終わり。
    "is_first_day_of_quarter": 1,
    "is_last_day_of_quarter": 1,
    "is_leap_day": 1,
    "add_decades": 2,
    "decades_between": 2,
    "days_in_fiscal_quarter": 1,
    "days_remaining_in_fiscal_quarter": 1,
    "business_days_in_fiscal_quarter": 1,
    "weekend_days_in_fiscal_quarter": 1,
    "weekday_count_in_half_year": 2,
    "weekday_count_in_fiscal_year": 2,
    "start_of_fiscal_half_year": 1,
    "end_of_fiscal_half_year": 1,
    # 📅 日付と時刻の拡充 10（Phase 127）。年度と年度の半期の
    # 初めと終わりの判定、世紀の加減と差、年度の半期の日数・
    # 残り日数・営業日と週末の日数、年度の四半期と半期の
    # 曜日の数、年度の半期の番号。
    "is_first_day_of_fiscal_year": 1,
    "is_last_day_of_fiscal_year": 1,
    "is_first_day_of_fiscal_half_year": 1,
    "is_last_day_of_fiscal_half_year": 1,
    "add_centuries": 2,
    "centuries_between": 2,
    "days_in_fiscal_half_year": 1,
    "days_remaining_in_fiscal_half_year": 1,
    "business_days_in_fiscal_half_year": 1,
    "weekend_days_in_fiscal_half_year": 1,
    "weekday_count_in_fiscal_quarter": 2,
    "weekday_count_in_fiscal_half_year": 2,
    "fiscal_half_year": 1,
    "read_file": 1,
    "write_file": 2,
    "append_file": 2,
    "file_exists": 1,
    # 📁 ファイル操作の拡充（Phase 25）。list_files は引数なしで
    # 作業フォルダの一覧を返す。
    "list_files": (0, 1),
    "folder_exists": 1,
    "make_folder": 1,
    "delete_file": 1,
    "rename_file": 2,
    "copy_file": 2,
    "file_size": 1,
    # 📁 ファイル操作の拡充 2（Phase 34）。行単位の読み書き・
    # 追記と、実在を確かめないパス文字列の操作。join_path は
    # 2 個以上の部分をつなぐ。
    "read_lines": 1,
    "write_lines": 2,
    "append_line": 2,
    "append_lines": 2,
    "join_path": "2+",
    "path_name": 1,
    "path_folder": 1,
    "path_extension": 1,
    "path_stem": 1,
    "is_absolute_path": 1,
    # 📁 ファイルとパスの拡充 2（Phase 40）。存在と種類の確認、
    # 空ファイル作成・フォルダの用意と削除、入れ子の一覧と
    # 大きさ、更新日時、拡張子の付け替えなどのパス操作。
    # list_files_recursive は引数なしで作業フォルダを指す。
    "path_exists": 1,
    "path_kind": 1,
    "touch_file": 1,
    "ensure_folder": 1,
    "delete_folder": 1,
    "list_files_recursive": (0, 1),
    "folder_size": 1,
    "file_modified": 1,
    "replace_extension": 2,
    "path_parts": 1,
    "normalize_path": 1,
    "relative_path": 2,
    # 📁 ファイルとパスの拡充 3（Phase 51）。実在を確かめない
    # パス文字列の分解・比較・整理。has_extension は拡張子を
    # 省略すると拡張子の有無を返す。
    "path_ancestors": 1,
    "path_depth": 1,
    "path_extensions": 1,
    "strip_extensions": 1,
    "is_relative_path": 1,
    "is_hidden_path": 1,
    "has_extension": (1, 2),
    "is_same_path": 2,
    "is_path_inside": 2,
    "common_path": 2,
    "with_path_name": 2,
    "add_path_suffix": 2,
    # 📁 ファイルとパスの拡充 4（Phase 62）。パス文字列の
    # 絶対化・分解・付け替えと、種類別の一覧、空・リンクの
    # 判定、リンク先、新しい・大きいファイルの選択。
    # list_folders / list_regular_files は引数なしで作業
    # フォルダを指す。
    "absolute_path": 1,
    "split_path": 1,
    "with_path_folder": 2,
    "add_path_prefix": 2,
    "is_path_root": 1,
    "list_folders": (0, 1),
    "list_regular_files": (0, 1),
    "is_empty_folder": 1,
    "is_empty_file": 1,
    "is_symlink_path": 1,
    "read_link": 1,
    "newest_file": 1,
    "largest_file": 1,
    # 📁 ファイルとパスの拡充 5（Phase 73）。名前の検証と
    # 読み書き可否の判定、拡張子・名前の変換、ホームの展開、
    # 現在・ホームフォルダ、拡張子別の一覧と件数、古い・
    # 小さいファイルの選択。count_entries は引数なしで作業
    # フォルダを指す。
    "is_valid_file_name": 1,
    "is_readable_path": 1,
    "is_writable_path": 1,
    "ensure_extension": 2,
    "remove_extension": 1,
    "with_path_stem": 2,
    "expand_home_path": 1,
    "current_folder": 0,
    "home_folder": 0,
    "list_files_with_extension": 2,
    "count_entries": (0, 1),
    "oldest_file": 1,
    "smallest_file": 1,
    # 📁 ファイルとパスの拡充 6（Phase 84）。実行可否・壊れた
    # リンク・同一実体の判定、名前の安全化とホームの短縮、
    # 拡張子の大小変換、重ならない名前、隠しものとリンクの
    # 一覧、種類別の件数と拡張子別の件数。一覧と件数は
    # 引数なしで作業フォルダを指す。
    "is_executable_path": 1,
    "is_broken_symlink": 1,
    "is_same_entry": 2,
    "sanitize_file_name": 1,
    "contract_home_path": 1,
    "lower_path_extension": 1,
    "upper_path_extension": 1,
    "unique_path": 1,
    "list_hidden_entries": (0, 1),
    "list_symlinks": (0, 1),
    "count_files": (0, 1),
    "count_folders": (0, 1),
    "extension_counts": (0, 1),
    # 📁 ファイルとパスの拡充 7（Phase 95）。通常のファイル・
    # フォルダか、新しい・大きいファイルかの判定、拡張子と
    # 置き場所の一致、親フォルダと部分の差し込み・取り除き・
    # 付け替え、隠しものとリンクの件数、直下のファイルの
    # 大きさの合計。件数と合計は引数なしで作業フォルダを指す。
    "is_regular_file": 1,
    "is_regular_folder": 1,
    "is_newer_file": 2,
    "is_larger_file": 2,
    "has_same_extension": 2,
    "has_same_folder": 2,
    "parent_path": 1,
    "insert_path_part": 3,
    "remove_path_part": 2,
    "replace_path_part": 3,
    "count_hidden_entries": (0, 1),
    "count_symlinks": (0, 1),
    "total_file_size": (0, 1),
    # 📁 ファイルとパスの拡充 8（Phase 106）。古い・小さい
    # ファイルか、名前の一致と祖先関係の判定、部分の取り出しと
    # 先頭・末尾の取り除き・逆順・先頭からの抽出、空ファイルの
    # 一覧と件数、直下の大きさの平均と拡張子別の合計。一覧と
    # 集計は引数なしで作業フォルダを指す。
    "is_older_file": 2,
    "is_smaller_file": 2,
    "has_same_name": 2,
    "is_path_ancestor": 2,
    "path_part": 2,
    "drop_first_path_part": 1,
    "drop_last_path_part": 1,
    "reverse_path_parts": 1,
    "take_path_parts": 2,
    "list_empty_files": (0, 1),
    "count_empty_files": (0, 1),
    "average_file_size": (0, 1),
    "extension_total_sizes": (0, 1),
    # 📁 ファイルとパスの拡充 9（Phase 117）。名前の芯の一致と
    # 子孫関係、大きさと更新日時の一致の判定、末尾からの抽出と
    # 先頭・末尾からの取り除き・範囲の抽出・移動・入れ替え、
    # 空でないファイルの一覧と件数、直下の大きさの中央値。
    # 一覧と集計は引数なしで作業フォルダを指す。
    "has_same_stem": 2,
    "is_path_descendant": 2,
    "is_same_size_file": 2,
    "is_same_age_file": 2,
    "take_last_path_parts": 2,
    "drop_path_parts": 2,
    "drop_last_path_parts": 2,
    "slice_path_parts": 3,
    "move_path_part": 3,
    "swap_path_parts": 3,
    "list_nonempty_files": (0, 1),
    "count_nonempty_files": (0, 1),
    "median_file_size": (0, 1),
    # 📁 ファイルとパスの拡充 10（Phase 128）。直下の子・
    # 直接の親・深さの一致の判定、最初・最後・中央の部分の
    # 抽出、部分の複製・回転・並び替え・重複取り除き、
    # 指定より大きいファイルの一覧と件数、拡張子別の平均。
    # 平均は引数なしで作業フォルダを指す。
    "is_path_child": 2,
    "is_path_parent": 2,
    "is_same_path_depth": 2,
    "first_path_part": 1,
    "last_path_part": 1,
    "center_path_parts": 1,
    "duplicate_path_part": 2,
    "rotate_path_parts": 2,
    "sort_path_parts": 1,
    "unique_path_parts": 1,
    "list_larger_files": 2,
    "count_larger_files": 2,
    "extension_average_sizes": (0, 1),
    "parse_json": 1,
    "to_json": 1,
    # 🧾 データ形式の拡充（Phase 41）。JSON の検証・整形・
    # 圧縮と JSON Lines、CSV の検証・見出し確認。整形の幅は
    # 省略でき、CSV の区切り文字も省略できる。
    "is_valid_json": 1,
    "format_json": (1, 2),
    "minify_json": 1,
    "to_json_pretty": (1, 2),
    "parse_json_lines": 1,
    "to_json_lines": 1,
    "is_valid_csv": (1, 2),
    "csv_header": (1, 2),
    # 🧾 データ形式の拡充 2（Phase 52）。判定、JSON と CSV の
    # 相互変換、クエリ文字列、キーと値の行、Markdown 表。
    # 整形の幅と CSV の区切り文字は省略できる。
    "is_valid_json_lines": 1,
    "sort_json": (1, 2),
    "to_json_sorted": (1, 2),
    "json_keys": 1,
    "csv_shape": (1, 2),
    "csv_to_json": (1, 2),
    "json_to_csv": (1, 2),
    "parse_query_string": 1,
    "to_query_string": 1,
    "parse_key_values": 1,
    "to_key_values": 1,
    "parse_markdown_table": 1,
    "to_markdown_table": 1,
    # 🧾 データ形式の拡充 3（Phase 63）。既存形式の検証、INI の
    # 読み書き、形式同士の変換、CSV の整形と並び替え、JSON の
    # 深さ。整形の幅と CSV の区切り文字は省略できる。
    "is_valid_query_string": 1,
    "is_valid_key_values": 1,
    "is_valid_markdown_table": 1,
    "parse_ini": 1,
    "to_ini": 1,
    "is_valid_ini": 1,
    "json_lines_to_json": (1, 2),
    "json_to_json_lines": 1,
    "csv_to_markdown_table": (1, 2),
    "markdown_table_to_csv": (1, 2),
    "format_csv": (1, 2),
    "sort_csv": (2, 3),
    "json_depth": 1,
    # 🧾 データ形式の拡充 4（Phase 74）。TOML の読み書きと検証、
    # INI・キーと値の行と JSON の変換、整形と並び替え、CSV の
    # 列の取り出し、Markdown 表の形。整形の幅と CSV の区切り
    # 文字は省略できる。
    "parse_toml": 1,
    "to_toml": 1,
    "is_valid_toml": 1,
    "ini_to_json": (1, 2),
    "json_to_ini": 1,
    "key_values_to_json": (1, 2),
    "json_to_key_values": 1,
    "format_ini": 1,
    "sort_ini": 1,
    "sort_key_values": 1,
    "format_query_string": 1,
    "csv_column": (2, 3),
    "markdown_table_shape": 1,
    # 🧾 データ形式の拡充 5（Phase 85）。TOML・クエリ文字列・
    # Markdown 表と JSON の変換、TOML と Markdown 表の整形と
    # 並び替え、Markdown 表の列の取り出し、CSV の転置と
    # 行の逆順。整形の幅と CSV の区切り文字は省略できる。
    "toml_to_json": (1, 2),
    "json_to_toml": 1,
    "format_toml": 1,
    "sort_toml": 1,
    "query_string_to_json": (1, 2),
    "json_to_query_string": 1,
    "markdown_table_to_json": (1, 2),
    "json_to_markdown_table": 1,
    "format_markdown_table": 1,
    "sort_markdown_table": 2,
    "markdown_table_column": 2,
    "transpose_csv": (1, 2),
    "reverse_csv_rows": (1, 2),
    # 🧾 データ形式の拡充 6（Phase 96）。形式同士の変換、
    # キーと値の行と JSON Lines の整形、表の転置と逆順、
    # 行数とセクション名の集計。CSV の区切り文字は省略できる。
    "ini_to_toml": 1,
    "toml_to_ini": 1,
    "query_string_to_key_values": 1,
    "key_values_to_query_string": 1,
    "format_key_values": 1,
    "format_json_lines": 1,
    "sort_json_lines": 1,
    "transpose_markdown_table": 1,
    "reverse_markdown_table_rows": 1,
    "reverse_csv_columns": (1, 2),
    "count_csv_rows": (1, 2),
    "count_markdown_table_rows": 1,
    "ini_sections": 1,
    # 🧾 データ形式の拡充 7（Phase 107）。表と JSON Lines、
    # INI と CSV の変換、順序の逆転、件数の集計。
    # CSV の区切り文字は省略できる。
    "csv_to_json_lines": (1, 2),
    "json_lines_to_csv": (1, 2),
    "markdown_table_to_json_lines": 1,
    "json_lines_to_markdown_table": 1,
    "ini_to_csv": (1, 2),
    "csv_to_ini": (1, 2),
    "reverse_json_lines": 1,
    "reverse_key_values": 1,
    "reverse_query_string": 1,
    "count_json_lines": 1,
    "count_ini_keys": 1,
    "ini_key_counts": 1,
    "toml_keys": 1,
    # 🧾 データ形式の拡充 8（Phase 118）。キーと値・クエリ
    # 文字列・INI と CSV / JSON Lines の変換、見出し・キー・
    # セクションの抽出と集計。CSV の区切り文字は省略できる。
    "key_values_to_csv": (1, 2),
    "csv_to_key_values": (1, 2),
    "query_string_to_csv": (1, 2),
    "csv_to_query_string": (1, 2),
    "ini_to_json_lines": 1,
    "json_lines_to_ini": 1,
    "json_lines_keys": 1,
    "markdown_table_header": 1,
    "count_csv_columns": (1, 2),
    "count_markdown_table_columns": 1,
    "count_ini_sections": 1,
    "count_toml_keys": 1,
    "toml_sections": 1,
    # 🧾 データ形式の拡充 9（Phase 129）。キーと値・クエリ
    # 文字列と JSON Lines、TOML と CSV の変換、キー・値の
    # 抽出と件数の集計。CSV の区切り文字は省略できる。
    "key_values_to_json_lines": 1,
    "json_lines_to_key_values": 1,
    "query_string_to_json_lines": 1,
    "json_lines_to_query_string": 1,
    "toml_to_csv": (1, 2),
    "csv_to_toml": (1, 2),
    "query_string_keys": 1,
    "key_values_keys": 1,
    "toml_section_keys": 2,
    "json_lines_values": 2,
    "count_query_string_pairs": 1,
    "count_key_values": 1,
    "count_toml_sections": 1,
    # 📊 CSV の読み書き（Phase 26）。行のリストと、見出し行を
    # 使う辞書のリスト（records）の 2 形式。Phase 41 で区切り
    # 文字を 2 番目の引数で指定できるようにした（省略時は
    # カンマ。タブ区切りは "tab"）。
    "parse_csv": (1, 2),
    "to_csv": (1, 2),
    "parse_csv_records": (1, 2),
    "to_csv_records": (1, 2),
    # 🔎 正規表現（Phase 27）。最後の引数は省略できる指定
    # （"i" 大小を区別しない・"m" ^ $ が行頭行末・"s" . が改行
    # にも一致）。pattern_replace だけ置換後の文字列が間に入る。
    "pattern_matches": (2, 3),
    "pattern_full_matches": (2, 3),
    "pattern_find": (2, 3),
    "pattern_find_all": (2, 3),
    "pattern_groups": (2, 3),
    "pattern_replace": (3, 4),
    "pattern_split": (2, 3),
    # 🔎 正規表現の拡充（Phase 42）。数え上げ・最後の一致・位置・
    # グループの全件と名前付き、回数を限った置換と取り除き、
    # 件数を限った分割、文字そのものの形への変換と検証。
    "pattern_count": (2, 3),
    "pattern_find_last": (2, 3),
    "pattern_position": (2, 3),
    "pattern_last_position": (2, 3),
    "pattern_groups_all": (2, 3),
    "pattern_named_groups": (2, 3),
    "pattern_replace_first": (3, 4),
    "pattern_replace_times": (4, 5),
    "pattern_remove": (2, 3),
    "pattern_split_limit": (3, 4),
    "pattern_escape": 1,
    "is_valid_pattern": (1, 2),
    # 🔎 正規表現の拡充 2（Phase 53）。先頭・末尾・空文字列への
    # 一致、位置を指定した抽出、グループや行の抽出、最後の一致と
    # グループだけの置換、マスク。指定は最後の引数に書く。
    # pattern_mask だけ、伏せる文字を省略できるため引数が
    # 2 個から 4 個までになる（指定だけを書く場合は伏せる文字も
    # 書く）。
    "pattern_starts_with": (2, 3),
    "pattern_ends_with": (2, 3),
    "pattern_matches_empty": (1, 2),
    "pattern_find_from": (3, 4),
    "pattern_positions": (2, 3),
    "pattern_spans": (2, 3),
    "pattern_named_groups_all": (2, 3),
    "pattern_group": (3, 4),
    "pattern_lines_matching": (2, 3),
    "pattern_split_keep": (2, 3),
    "pattern_replace_last": (3, 4),
    "pattern_replace_group": (4, 5),
    "pattern_mask": (2, 3, 4),
    # 🔎 正規表現の拡充 3（Phase 64）。位置を指定した一致、行ごと
    # の判定、グループの個数と名前、一致の前後の抽出、n 番目の
    # 一致の抽出と置換、最初・最後の一致の取り除き、一致を
    # 囲む置換。指定は最後の引数に書く。
    "pattern_matches_at": (3, 4),
    "pattern_any_line_matches": (2, 3),
    "pattern_all_lines_match": (2, 3),
    "pattern_group_count": (1, 2),
    "pattern_group_names": (1, 2),
    "pattern_before": (2, 3),
    "pattern_after": (2, 3),
    "pattern_group_all": (3, 4),
    "pattern_find_nth": (3, 4),
    "pattern_replace_nth": (4, 5),
    "pattern_remove_first": (2, 3),
    "pattern_remove_last": (2, 3),
    "pattern_wrap_matches": (4, 5),
    # 🔎 正規表現の拡充 4（Phase 75）。最長・最短の一致、
    # 重複を除いた一致と長さの集計、一致しない行、一致の
    # つなぎ、n 番目の取り除き、位置からの全件と件数、
    # グループの範囲と有無。指定は最後の引数に書く。
    "pattern_longest_match": (2, 3),
    "pattern_shortest_match": (2, 3),
    "pattern_unique_matches": (2, 3),
    "pattern_match_lengths": (2, 3),
    "pattern_total_match_length": (2, 3),
    "pattern_match_ratio": (2, 3),
    "pattern_lines_without_matching": (2, 3),
    "pattern_join_matches": (3, 4),
    "pattern_remove_nth": (3, 4),
    "pattern_find_all_from": (3, 4),
    "pattern_count_from": (3, 4),
    "pattern_group_span": (3, 4),
    "pattern_has_group": (2, 3),
    # 🔎 正規表現の拡充 5（Phase 86）。件数を限った抽出と
    # n 番目から m 番目までの抽出・取り除き・置換、出現回数の
    # 集計、一致する行・しない行の件数と最初・最後の行、
    # グループの範囲の全件。指定は最後の引数に書く。
    "pattern_take_matches": (3, 4),
    "pattern_drop_matches": (3, 4),
    "pattern_matches_between": (4, 5),
    "pattern_remove_between": (4, 5),
    "pattern_replace_between": (5, 6),
    "pattern_match_frequencies": (2, 3),
    "pattern_most_common_match": (2, 3),
    "pattern_least_common_match": (2, 3),
    "pattern_count_lines_matching": (2, 3),
    "pattern_count_lines_without_matching": (2, 3),
    "pattern_first_line_matching": (2, 3),
    "pattern_last_line_matching": (2, 3),
    "pattern_group_spans_all": (3, 4),
    # 🔎 正規表現の拡充 6（Phase 97）。件数の判定、一致の
    # 並び替えと逆順、長さでの抽出、一致の間の部分、最後の
    # 一致の前後、名前付きグループの全件、一致する行の
    # 取り除き。指定は最後の引数に書く。
    "pattern_has_at_least": (3, 4),
    "pattern_has_at_most": (3, 4),
    "pattern_has_exactly": (3, 4),
    "pattern_sort_matches": (2, 3),
    "pattern_reverse_matches": (2, 3),
    "pattern_matches_min_length": (3, 4),
    "pattern_matches_max_length": (3, 4),
    "pattern_gaps": (2, 3),
    "pattern_gap_lengths": (2, 3),
    "pattern_before_last": (2, 3),
    "pattern_after_last": (2, 3),
    "pattern_named_group_all": (3, 4),
    "pattern_remove_lines_matching": (2, 3),
    # 🔎 正規表現の拡充 7（Phase 108）。一致の重複と同一の
    # 判定、最長・最短の全件、長さ・部分・接頭辞・接尾辞での
    # 抽出、最初・最後の一致のマスク、一致しない行の取り除き、
    # 一致する行番号、一致の長さの平均。指定は最後の引数に
    # 書く。マスクだけ、伏せる文字を省略できるため引数が
    # 2 個から 4 個までになる（指定だけを書く場合は伏せる
    # 文字も書く）。
    "pattern_matches_are_unique": (2, 3),
    "pattern_all_matches_same": (2, 3),
    "pattern_longest_matches": (2, 3),
    "pattern_shortest_matches": (2, 3),
    "pattern_matches_of_length": (3, 4),
    "pattern_matches_containing": (3, 4),
    "pattern_matches_starting_with": (3, 4),
    "pattern_matches_ending_with": (3, 4),
    "pattern_mask_first": (2, 3, 4),
    "pattern_mask_last": (2, 3, 4),
    "pattern_remove_lines_without_matching": (2, 3),
    "pattern_line_numbers_matching": (2, 3),
    "pattern_average_match_length": (2, 3),
    # 🔎 正規表現の拡充 8（Phase 119）。空の部分への一致と
    # 空でない一致の判定、部分・接頭辞・接尾辞に合わない
    # 一致の抽出、一致の種類数と長さの中央値・最初と最後の
    # 長さ、一致しない行番号、n 番目の一致のマスク、最初・
    # 最後の一致の囲み。指定は最後の引数に書く。マスクだけ、
    # 伏せる文字を省略できるため引数が 3 個から 5 個までになる
    # （指定だけを書く場合は伏せる文字も書く）。
    "pattern_has_empty_match": (2, 3),
    "pattern_has_nonempty_match": (2, 3),
    "pattern_matches_not_containing": (3, 4),
    "pattern_matches_not_starting_with": (3, 4),
    "pattern_matches_not_ending_with": (3, 4),
    "pattern_count_unique_matches": (2, 3),
    "pattern_median_match_length": (2, 3),
    "pattern_first_match_length": (2, 3),
    "pattern_last_match_length": (2, 3),
    "pattern_line_numbers_without_matching": (2, 3),
    "pattern_mask_nth": (3, 4, 5),
    "pattern_wrap_first_match": (4, 5),
    "pattern_wrap_last_match": (4, 5),
    # 🔎 正規表現の拡充 9（Phase 130）。中央・n 個おき・長さの
    # 範囲・後ろから n 番目の抽出、一致ごとの反転と長さ順の
    # 並び替え、n 番目の囲みと範囲のマスク、空・空でない一致の
    # 件数、長さの最大・最小、間の部分の長さの合計。指定は
    # 最後の引数に書く。範囲のマスクだけ、伏せる文字を省略
    # できるため引数が 4 個から 6 個までになる（指定だけを
    # 書く場合は伏せる文字も書く）。
    "pattern_center_matches": (2, 3),
    "pattern_every_nth_match": (3, 4),
    "pattern_matches_length_between": (4, 5),
    "pattern_nth_from_end_match": (3, 4),
    "pattern_reverse_each_match": (2, 3),
    "pattern_sort_matches_by_length": (2, 3),
    "pattern_wrap_nth_match": (5, 6),
    "pattern_mask_between": (4, 5, 6),
    "pattern_count_empty_matches": (2, 3),
    "pattern_count_nonempty_matches": (2, 3),
    "pattern_max_match_length": (2, 3),
    "pattern_min_match_length": (2, 3),
    "pattern_total_gap_length": (2, 3),
    # 🔐 ハッシュと符号化（Phase 28）。文字列を UTF-8 として扱う。
    "hash_sha256": 1,
    "hash_sha512": 1,
    "encode_base64": 1,
    "decode_base64": 1,
    "encode_hex": 1,
    "decode_hex": 1,
    "encode_url": 1,
    "decode_url": 1,
    # 🔐 符号化とハッシュの拡充（Phase 43）。形の検証、URL で
    # 安全な Base64、Base64 と 16 進数の相互変換、HTML の
    # 符号化、チェックサム、ハッシュとの比較。
    "hash_sha384": 1,
    "checksum_crc32": 1,
    "checksum_adler32": 1,
    "is_valid_base64": 1,
    "is_valid_hex": 1,
    "is_valid_url_encoded": 1,
    "encode_base64_url": 1,
    "decode_base64_url": 1,
    "base64_to_hex": 1,
    "hex_to_base64": 1,
    "encode_html": 1,
    "decode_html": 1,
    "hash_matches": (2, 3),
    # 🔐 符号化とハッシュの拡充 2（Phase 54）。SHA-224 / SHA3、
    # Base32、Base64 の標準形と URL 用の相互変換、空白を + に
    # する URL 符号化、チェックサムの照合。
    "hash_sha224": 1,
    "hash_sha3_256": 1,
    "hash_sha3_512": 1,
    "is_valid_base64_url": 1,
    "is_valid_base32": 1,
    "encode_base32": 1,
    "decode_base32": 1,
    "base64_to_base64_url": 1,
    "base64_url_to_base64": 1,
    "hex_to_base64_url": 1,
    "base64_url_to_hex": 1,
    "encode_url_plus": 1,
    "decode_url_plus": 1,
    "checksum_matches": (2, 3),
    # 🔐 符号化とハッシュの拡充 3（Phase 65）。SHA3-224 /
    # SHA3-384 と BLAKE2、Base85、16 進数寄りの Base32、
    # Base32 と 16 進数の相互変換、ハッシュ値の形の検証。
    "hash_sha3_224": 1,
    "hash_sha3_384": 1,
    "hash_blake2s": 1,
    "hash_blake2b": 1,
    "encode_base85": 1,
    "decode_base85": 1,
    "is_valid_base85": 1,
    "encode_base32_hex": 1,
    "decode_base32_hex": 1,
    "is_valid_base32_hex": 1,
    "base32_to_hex": 1,
    "hex_to_base32": 1,
    "is_valid_hash": (1, 2),
    # 🔐 符号化とハッシュの拡充 4（Phase 76）。SHA-512/224 /
    # SHA-512/256、Ascii85、Base32hex・Base85 と 16 進数の
    # 相互変換、Quoted-Printable、鍵付きの HMAC。
    "hash_sha512_224": 1,
    "hash_sha512_256": 1,
    "encode_ascii85": 1,
    "decode_ascii85": 1,
    "is_valid_ascii85": 1,
    "base32_hex_to_hex": 1,
    "hex_to_base32_hex": 1,
    "base85_to_hex": 1,
    "hex_to_base85": 1,
    "encode_quoted_printable": 1,
    "decode_quoted_printable": 1,
    "hmac_sha256": 2,
    "hmac_sha512": 2,
    # 🔐 符号化とハッシュの拡充 5（Phase 87）。HMAC の方式追加と
    # 照合、Ascii85・Quoted-Printable と 16 進数の相互変換、
    # Quoted-Printable の判定、Punycode との往復と判定。
    "hmac_sha224": 2,
    "hmac_sha384": 2,
    "hmac_sha3_256": 2,
    "hmac_sha3_512": 2,
    "hmac_matches": (3, 4),
    "ascii85_to_hex": 1,
    "hex_to_ascii85": 1,
    "quoted_printable_to_hex": 1,
    "hex_to_quoted_printable": 1,
    "is_valid_quoted_printable": 1,
    "encode_punycode": 1,
    "decode_punycode": 1,
    "is_valid_punycode": 1,
    # 🔐 符号化とハッシュの拡充 6（Phase 98）。HMAC の
    # SHA3-224 / SHA3-384 / SHA-512/224 / SHA-512/256、
    # Base58 と Z85 の往復・判定、16 進数との相互変換。
    "hmac_sha3_224": 2,
    "hmac_sha3_384": 2,
    "hmac_sha512_224": 2,
    "hmac_sha512_256": 2,
    "encode_base58": 1,
    "decode_base58": 1,
    "is_valid_base58": 1,
    "encode_z85": 1,
    "decode_z85": 1,
    "is_valid_z85": 1,
    "base58_to_hex": 1,
    "hex_to_base58": 1,
    "z85_to_hex": 1,
    "hex_to_z85": 1,
    # 🔐 符号化とハッシュの拡充 7（Phase 109）。長さを指定できる
    # SHAKE、BLAKE2 の HMAC、Base45 と Base62 の往復・判定、
    # 16 進数との相互変換。
    "hash_shake128": (1, 2),
    "hash_shake256": (1, 2),
    "hmac_blake2s": 2,
    "hmac_blake2b": 2,
    "encode_base45": 1,
    "decode_base45": 1,
    "is_valid_base45": 1,
    "base45_to_hex": 1,
    "hex_to_base45": 1,
    "encode_base62": 1,
    "decode_base62": 1,
    "is_valid_base62": 1,
    "base62_to_hex": 1,
    "hex_to_base62": 1,
    # 🔐 符号化とハッシュの拡充 8（Phase 120）。FNV-1a と
    # djb2 のチェックサム、見間違えにくい Crockford Base32、
    # 数字と小文字だけの Base36 の往復・判定・16 進数変換。
    "checksum_fnv1a_32": 1,
    "checksum_fnv1a_64": 1,
    "checksum_djb2": 1,
    "encode_base32_crockford": 1,
    "decode_base32_crockford": 1,
    "is_valid_base32_crockford": 1,
    "base32_crockford_to_hex": 1,
    "hex_to_base32_crockford": 1,
    "encode_base36": 1,
    "decode_base36": 1,
    "is_valid_base36": 1,
    "base36_to_hex": 1,
    "hex_to_base36": 1,
    # 🔐 符号化とハッシュの拡充 9（Phase 131）。古い方式の
    # MD5・SHA-1、FNV-1 と sdbm のチェックサム、Base91 と
    # uuencode の往復・判定、Base91 と 16 進数の相互変換。
    "hash_md5": 1,
    "hash_sha1": 1,
    "checksum_fnv1_32": 1,
    "checksum_fnv1_64": 1,
    "checksum_sdbm": 1,
    "encode_base91": 1,
    "decode_base91": 1,
    "is_valid_base91": 1,
    "base91_to_hex": 1,
    "hex_to_base91": 1,
    "encode_uu": 1,
    "decode_uu": 1,
    "is_valid_uu": 1,
    "sort": (1, 2),
    "sort_by": (2, 3),
    "unique": 1,
    "union": 2,
    "intersection": 2,
    "difference": 2,
    "symmetric_difference": 2,
    "tally": 1,
    "group_by": 2,
    "count_by": 2,
    "reverse": 1,
    "index_of": 2,
    "sum": 1,
    "average": 1,
    # 📈 統計の拡充（Phase 32）。中央値・最頻値・分散・標準偏差・
    # 四分位数・百分位数と、リストの最小・最大。分散と標準偏差は
    # 母集団（variance）と標本（sample_）を名前で分ける。
    "median": 1,
    "mode": 1,
    "modes": 1,
    "variance": 1,
    "sample_variance": 1,
    "standard_deviation": 1,
    "sample_standard_deviation": 1,
    "quartiles": 1,
    "percentile": 2,
    "minimum": 1,
    "maximum": 1,
    # 📈 統計の拡充 2（Phase 44）。分布とばらつき、2 つの
    # リストの関係。共分散も母集団と標本を名前で分ける。
    "value_range": 1,
    "interquartile_range": 1,
    "mean_absolute_deviation": 1,
    "median_absolute_deviation": 1,
    "coefficient_of_variation": 1,
    "geometric_mean": 1,
    "harmonic_mean": 1,
    "root_mean_square": 1,
    "trimmed_mean": 2,
    "deciles": 1,
    "covariance": 2,
    "sample_covariance": 2,
    "correlation": 2,
    # 📈 統計の拡充 3（Phase 55）。分布の形・順位・集計。
    "skewness": 1,
    "excess_kurtosis": 1,
    "midrange": 1,
    "midhinge": 1,
    "trimean": 1,
    "quintiles": 1,
    "ranks": 1,
    "percentile_rank": 2,
    "z_scores": 1,
    "winsorized_mean": 2,
    "weighted_mean": 2,
    "histogram_counts": 2,
    "iqr_outliers": 1,
    # 📈 統計の拡充 4（Phase 66）。移動平均・回帰・分布の
    # 偏り・順位の付け方。
    "moving_average": 2,
    "exponential_moving_average": 2,
    "linear_slope": 2,
    "linear_intercept": 2,
    "r_squared": 2,
    "spearman_correlation": 2,
    "gini_coefficient": 1,
    "shannon_entropy": 1,
    "standard_error": 1,
    "pooled_standard_deviation": 2,
    "cohens_d": 2,
    "dense_ranks": 1,
    "competition_ranks": 1,
    # 📈 統計の拡充 5（Phase 77）。累積平均・五数要約・
    # 集中度・順位の関係・効果量・回帰による予測。
    "cumulative_average": 1,
    "five_number_summary": 1,
    "quartile_deviation": 1,
    "bowley_skewness": 1,
    "median_skewness": 1,
    "herfindahl_index": 1,
    "simpson_diversity": 1,
    "top_share": 2,
    "kendall_tau": 2,
    "mann_whitney_u": 2,
    "cliffs_delta": 2,
    "hedges_g": 2,
    "linear_predict": 3,
    # 📈 統計の拡充 6（Phase 88）。累積・差分・下位の割合・
    # 相対度数・2 つのリストの距離と向き・重み付き分散・
    # 対照群の標準偏差で割る効果量。
    "cumulative_product": 1,
    "cumulative_maximum": 1,
    "cumulative_minimum": 1,
    "successive_differences": 1,
    "bottom_share": 2,
    "relative_frequencies": 1,
    "dot_product": 2,
    "euclidean_distance": 2,
    "manhattan_distance": 2,
    "cosine_similarity": 2,
    "weighted_variance": 2,
    "weighted_standard_deviation": 2,
    "glass_delta": 2,
    # 📈 統計の拡充 7（Phase 99）。移動集計・分位数・
    # 正規化・頑健な標準化・四分位数の散らばり・平均差・
    # 重み付き中央値・距離・外れ値に強い傾き・順位相関。
    "rolling_sum": 2,
    "rolling_minimum": 2,
    "rolling_maximum": 2,
    "rolling_median": 2,
    "quantiles": 2,
    "min_max_normalize": 1,
    "robust_z_scores": 1,
    "quartile_coefficient_of_dispersion": 1,
    "mean_difference": 1,
    "weighted_median": 2,
    "chebyshev_distance": 2,
    "minkowski_distance": 3,
    "theil_sen_slope": 2,
    "gamma_correlation": 2,
    # 📈 統計の拡充 8（Phase 110）。べき平均・中央の平均・
    # 八分位数・百分位数の歪みと尖り・累積割合・ローレンツ
    # 曲線・2 つの分布の距離と大小の割合。
    "power_mean": 2,
    "contraharmonic_mean": 1,
    "interquartile_mean": 1,
    "olympic_mean": 1,
    "octiles": 1,
    "interdecile_range": 1,
    "kelly_skewness": 1,
    "moors_kurtosis": 1,
    "cumulative_frequencies": 1,
    "lorenz_curve": 1,
    "kolmogorov_smirnov_statistic": 2,
    "wasserstein_distance": 2,
    "common_language_effect_size": 2,
    # 📈 統計の拡充 9（Phase 121）。度数表・境界に対する
    # 割合・刈り込みとウィンザー化・移動と累積のばらつき・
    # 偏りの指数。
    "frequency_table": 1,
    "mode_count": 1,
    "percentage_below": 2,
    "percentage_above": 2,
    "percentage_between": 3,
    "trimmed_values": 2,
    "winsorized_values": 2,
    "rolling_variance": 2,
    "rolling_standard_deviation": 2,
    "rolling_range": 2,
    "cumulative_variance": 1,
    "cumulative_standard_deviation": 1,
    "hoover_index": 1,
    # 📈 統計の拡充 10（Phase 132）。不平等・割合・頑健な
    # 代表値・時系列の関係・重み付き移動平均・累積中央値。
    "atkinson_index": 2,
    "theil_index": 1,
    "palma_ratio": 1,
    "percentile_ratio": 3,
    "relative_mean_deviation": 1,
    "index_of_dispersion": 1,
    "pearson_mode_skewness": 1,
    "hodges_lehmann_estimator": 1,
    "shorth_mean": 1,
    "autocorrelation": 2,
    "durbin_watson_statistic": 1,
    "weighted_moving_average": 2,
    "cumulative_median": 1,
    "args": 0,
    "env": (1, 2),
    "has_env": 1,
    "wait": 1,
    "type_of": 1,
    "is_number": 1,
    "is_text": 1,
    "is_boolean": 1,
    "is_list": 1,
    "is_dict": 1,
    "is_integer": 1,
    "is_decimal": 1,
    # 🧾 format は書式文字列の後ろに埋め込む値をいくつでも渡せる
    # （最低 1 個は書式文字列）。上限は決めない。
    "format": "1+",
}

# 🧺 リスト操作（Phase 14）の組み込み名。_builtin からまとめて
# 振り分ける。contains は文字列とリストの両方で使えるため、
# 文字列側の処理の中で振り分ける。
_LIST_BUILTINS = frozenset(
    {
        "sort",
        "sort_by",
        "unique",
        "union",
        "intersection",
        "difference",
        "symmetric_difference",
        "tally",
        "group_by",
        "count_by",
        "reverse",
        "index_of",
        "sum",
        "average",
    }
)

# 📈 統計の拡充（Phase 32）の組み込み名。_builtin からまとめて
# 振り分ける。どれも数値だけの空でないリストが対象。
_STATISTICS_BUILTINS = frozenset(
    {
        "median",
        "mode",
        "modes",
        "variance",
        "sample_variance",
        "standard_deviation",
        "sample_standard_deviation",
        "quartiles",
        "percentile",
        "minimum",
        "maximum",
        "value_range",
        "interquartile_range",
        "mean_absolute_deviation",
        "median_absolute_deviation",
        "coefficient_of_variation",
        "geometric_mean",
        "harmonic_mean",
        "root_mean_square",
        "trimmed_mean",
        "deciles",
        "covariance",
        "sample_covariance",
        "correlation",
        "skewness",
        "excess_kurtosis",
        "midrange",
        "midhinge",
        "trimean",
        "quintiles",
        "ranks",
        "percentile_rank",
        "z_scores",
        "winsorized_mean",
        "weighted_mean",
        "histogram_counts",
        "iqr_outliers",
        "moving_average",
        "exponential_moving_average",
        "linear_slope",
        "linear_intercept",
        "r_squared",
        "spearman_correlation",
        "gini_coefficient",
        "shannon_entropy",
        "standard_error",
        "pooled_standard_deviation",
        "cohens_d",
        "dense_ranks",
        "competition_ranks",
        "cumulative_average",
        "five_number_summary",
        "quartile_deviation",
        "bowley_skewness",
        "median_skewness",
        "herfindahl_index",
        "simpson_diversity",
        "top_share",
        "kendall_tau",
        "mann_whitney_u",
        "cliffs_delta",
        "hedges_g",
        "linear_predict",
        "cumulative_product",
        "cumulative_maximum",
        "cumulative_minimum",
        "successive_differences",
        "bottom_share",
        "relative_frequencies",
        "dot_product",
        "euclidean_distance",
        "manhattan_distance",
        "cosine_similarity",
        "weighted_variance",
        "weighted_standard_deviation",
        "glass_delta",
        "rolling_sum",
        "rolling_minimum",
        "rolling_maximum",
        "rolling_median",
        "quantiles",
        "min_max_normalize",
        "robust_z_scores",
        "quartile_coefficient_of_dispersion",
        "mean_difference",
        "weighted_median",
        "chebyshev_distance",
        "minkowski_distance",
        "theil_sen_slope",
        "gamma_correlation",
        "power_mean",
        "contraharmonic_mean",
        "interquartile_mean",
        "olympic_mean",
        "octiles",
        "interdecile_range",
        "kelly_skewness",
        "moors_kurtosis",
        "cumulative_frequencies",
        "lorenz_curve",
        "kolmogorov_smirnov_statistic",
        "wasserstein_distance",
        "common_language_effect_size",
        "frequency_table",
        "mode_count",
        "percentage_below",
        "percentage_above",
        "percentage_between",
        "trimmed_values",
        "winsorized_values",
        "rolling_variance",
        "rolling_standard_deviation",
        "rolling_range",
        "cumulative_variance",
        "cumulative_standard_deviation",
        "hoover_index",
        "atkinson_index",
        "theil_index",
        "palma_ratio",
        "percentile_ratio",
        "relative_mean_deviation",
        "index_of_dispersion",
        "pearson_mode_skewness",
        "hodges_lehmann_estimator",
        "shorth_mean",
        "autocorrelation",
        "durbin_watson_statistic",
        "weighted_moving_average",
        "cumulative_median",
    }
)

# 📁 ファイル読み書きの組み込み名。_builtin からまとめて振り分ける。
_FILE_BUILTINS = frozenset(
    {
        "read_file",
        "write_file",
        "append_file",
        "file_exists",
        "list_files",
        "folder_exists",
        "make_folder",
        "delete_file",
        "rename_file",
        "copy_file",
        "file_size",
        "read_lines",
        "write_lines",
        "append_line",
        "append_lines",
        "join_path",
        "path_name",
        "path_folder",
        "path_extension",
        "path_stem",
        "is_absolute_path",
        "path_exists",
        "path_kind",
        "touch_file",
        "ensure_folder",
        "delete_folder",
        "list_files_recursive",
        "folder_size",
        "file_modified",
        "replace_extension",
        "path_parts",
        "normalize_path",
        "relative_path",
        "path_ancestors",
        "path_depth",
        "path_extensions",
        "strip_extensions",
        "is_relative_path",
        "is_hidden_path",
        "has_extension",
        "is_same_path",
        "is_path_inside",
        "common_path",
        "with_path_name",
        "add_path_suffix",
        "absolute_path",
        "split_path",
        "with_path_folder",
        "add_path_prefix",
        "is_path_root",
        "list_folders",
        "list_regular_files",
        "is_empty_folder",
        "is_empty_file",
        "is_symlink_path",
        "read_link",
        "newest_file",
        "largest_file",
        "is_valid_file_name",
        "is_readable_path",
        "is_writable_path",
        "ensure_extension",
        "remove_extension",
        "with_path_stem",
        "expand_home_path",
        "current_folder",
        "home_folder",
        "list_files_with_extension",
        "count_entries",
        "oldest_file",
        "smallest_file",
        "is_executable_path",
        "is_broken_symlink",
        "is_same_entry",
        "sanitize_file_name",
        "contract_home_path",
        "lower_path_extension",
        "upper_path_extension",
        "unique_path",
        "list_hidden_entries",
        "list_symlinks",
        "count_files",
        "count_folders",
        "extension_counts",
        "is_regular_file",
        "is_regular_folder",
        "is_newer_file",
        "is_larger_file",
        "has_same_extension",
        "has_same_folder",
        "parent_path",
        "insert_path_part",
        "remove_path_part",
        "replace_path_part",
        "count_hidden_entries",
        "count_symlinks",
        "total_file_size",
        "is_older_file",
        "is_smaller_file",
        "has_same_name",
        "is_path_ancestor",
        "path_part",
        "drop_first_path_part",
        "drop_last_path_part",
        "reverse_path_parts",
        "take_path_parts",
        "list_empty_files",
        "count_empty_files",
        "average_file_size",
        "extension_total_sizes",
        "has_same_stem",
        "is_path_descendant",
        "is_same_size_file",
        "is_same_age_file",
        "take_last_path_parts",
        "drop_path_parts",
        "drop_last_path_parts",
        "slice_path_parts",
        "move_path_part",
        "swap_path_parts",
        "list_nonempty_files",
        "count_nonempty_files",
        "median_file_size",
        "is_path_child",
        "is_path_parent",
        "is_same_path_depth",
        "first_path_part",
        "last_path_part",
        "center_path_parts",
        "duplicate_path_part",
        "rotate_path_parts",
        "sort_path_parts",
        "unique_path_parts",
        "list_larger_files",
        "count_larger_files",
        "extension_average_sizes",
    }
)

# 📅 日付・時刻の組み込み名。_builtin からまとめて振り分ける。
_DATE_BUILTINS = frozenset(
    {
        "today",
        "now",
        "date",
        "datetime",
        "year",
        "month",
        "day",
        "hour",
        "minute",
        "second",
        "weekday",
        "add_days",
        "add_hours",
        "add_minutes",
        "add_seconds",
        "days_between",
        "seconds_between",
        "format_date",
        "add_weeks",
        "add_months",
        "add_years",
        "months_between",
        "years_between",
        "weekday_number",
        "is_weekend",
        "is_leap_year",
        "days_in_month",
        "start_of_month",
        "end_of_month",
        "weekday_short",
        "is_weekday",
        "day_of_year",
        "week_of_year",
        "quarter",
        "start_of_week",
        "end_of_week",
        "start_of_year",
        "end_of_year",
        "minutes_between",
        "hours_between",
        "weeks_between",
        "duration_text",
        "date_text",
        "add_business_days",
        "business_days_between",
        "is_valid_date",
        "is_valid_datetime",
        "is_before",
        "is_after",
        "is_same_day",
        "is_between_dates",
        "clamp_date",
        "date_range",
        "nth_weekday_of_month",
        "start_of_quarter",
        "end_of_quarter",
        "age_on",
        "month_calendar",
        "days_in_year",
        "next_weekday",
        "prev_weekday",
        "fiscal_year",
        "fiscal_quarter",
        "japanese_era",
        "eto",
        "zodiac_sign",
        "season",
        "relative_day_text",
        "overlap_days",
        "month_range",
        "is_valid_time",
        "time_of_day",
        "seconds_since_midnight",
        "is_same_month",
        "is_same_year",
        "half_year",
        "start_of_fiscal_year",
        "end_of_fiscal_year",
        "weekday_count_in_month",
        "business_days_in_month",
        "days_remaining_in_month",
        "days_remaining_in_year",
        "iso_week_text",
        "is_same_week",
        "is_same_quarter",
        "is_same_fiscal_year",
        "start_of_half_year",
        "end_of_half_year",
        "days_in_quarter",
        "days_remaining_in_quarter",
        "days_remaining_in_fiscal_year",
        "business_days_in_year",
        "weekend_days_in_month",
        "weekend_days_in_year",
        "date_from_day_of_year",
        "time_from_seconds",
        "is_same_half_year",
        "is_same_fiscal_quarter",
        "is_first_day_of_month",
        "is_last_day_of_month",
        "add_quarters",
        "quarters_between",
        "days_in_half_year",
        "days_remaining_in_half_year",
        "days_in_fiscal_year",
        "business_days_in_quarter",
        "weekend_days_in_quarter",
        "weekday_count_in_year",
        "date_from_iso_week",
        "is_first_day_of_year",
        "is_last_day_of_year",
        "is_same_time",
        "add_half_years",
        "half_years_between",
        "days_remaining_in_week",
        "business_days_in_half_year",
        "weekend_days_in_half_year",
        "business_days_in_fiscal_year",
        "weekend_days_in_fiscal_year",
        "weekday_count_in_quarter",
        "start_of_fiscal_quarter",
        "end_of_fiscal_quarter",
        "is_first_day_of_quarter",
        "is_last_day_of_quarter",
        "is_leap_day",
        "add_decades",
        "decades_between",
        "days_in_fiscal_quarter",
        "days_remaining_in_fiscal_quarter",
        "business_days_in_fiscal_quarter",
        "weekend_days_in_fiscal_quarter",
        "weekday_count_in_half_year",
        "weekday_count_in_fiscal_year",
        "start_of_fiscal_half_year",
        "end_of_fiscal_half_year",
        "is_first_day_of_fiscal_year",
        "is_last_day_of_fiscal_year",
        "is_first_day_of_fiscal_half_year",
        "is_last_day_of_fiscal_half_year",
        "add_centuries",
        "centuries_between",
        "days_in_fiscal_half_year",
        "days_remaining_in_fiscal_half_year",
        "business_days_in_fiscal_half_year",
        "weekend_days_in_fiscal_half_year",
        "weekday_count_in_fiscal_quarter",
        "weekday_count_in_fiscal_half_year",
        "fiscal_half_year",
    }
)

# 🔍 型の確認（Phase 18）の組み込み名。_builtin からまとめて
# 振り分ける。
_TYPE_BUILTINS = frozenset(
    {
        "type_of",
        "is_number",
        "is_text",
        "is_boolean",
        "is_list",
        "is_dict",
        "is_integer",
        "is_decimal",
    }
)

# 🔎 正規表現（Phase 27）の組み込み名。_builtin からまとめて
# 振り分ける。
_PATTERN_BUILTINS = frozenset(
    {
        "pattern_matches",
        "pattern_full_matches",
        "pattern_find",
        "pattern_find_all",
        "pattern_groups",
        "pattern_replace",
        "pattern_split",
        "pattern_count",
        "pattern_find_last",
        "pattern_position",
        "pattern_last_position",
        "pattern_groups_all",
        "pattern_named_groups",
        "pattern_replace_first",
        "pattern_replace_times",
        "pattern_remove",
        "pattern_split_limit",
        "pattern_escape",
        "is_valid_pattern",
        "pattern_starts_with",
        "pattern_ends_with",
        "pattern_matches_empty",
        "pattern_find_from",
        "pattern_positions",
        "pattern_spans",
        "pattern_named_groups_all",
        "pattern_group",
        "pattern_lines_matching",
        "pattern_split_keep",
        "pattern_replace_last",
        "pattern_replace_group",
        "pattern_mask",
        "pattern_matches_at",
        "pattern_any_line_matches",
        "pattern_all_lines_match",
        "pattern_group_count",
        "pattern_group_names",
        "pattern_before",
        "pattern_after",
        "pattern_group_all",
        "pattern_find_nth",
        "pattern_replace_nth",
        "pattern_remove_first",
        "pattern_remove_last",
        "pattern_wrap_matches",
        "pattern_longest_match",
        "pattern_shortest_match",
        "pattern_unique_matches",
        "pattern_match_lengths",
        "pattern_total_match_length",
        "pattern_match_ratio",
        "pattern_lines_without_matching",
        "pattern_join_matches",
        "pattern_remove_nth",
        "pattern_find_all_from",
        "pattern_count_from",
        "pattern_group_span",
        "pattern_has_group",
        "pattern_take_matches",
        "pattern_drop_matches",
        "pattern_matches_between",
        "pattern_remove_between",
        "pattern_replace_between",
        "pattern_match_frequencies",
        "pattern_most_common_match",
        "pattern_least_common_match",
        "pattern_count_lines_matching",
        "pattern_count_lines_without_matching",
        "pattern_first_line_matching",
        "pattern_last_line_matching",
        "pattern_group_spans_all",
        "pattern_has_at_least",
        "pattern_has_at_most",
        "pattern_has_exactly",
        "pattern_sort_matches",
        "pattern_reverse_matches",
        "pattern_matches_min_length",
        "pattern_matches_max_length",
        "pattern_gaps",
        "pattern_gap_lengths",
        "pattern_before_last",
        "pattern_after_last",
        "pattern_named_group_all",
        "pattern_remove_lines_matching",
        "pattern_matches_are_unique",
        "pattern_all_matches_same",
        "pattern_longest_matches",
        "pattern_shortest_matches",
        "pattern_matches_of_length",
        "pattern_matches_containing",
        "pattern_matches_starting_with",
        "pattern_matches_ending_with",
        "pattern_mask_first",
        "pattern_mask_last",
        "pattern_remove_lines_without_matching",
        "pattern_line_numbers_matching",
        "pattern_average_match_length",
        "pattern_has_empty_match",
        "pattern_has_nonempty_match",
        "pattern_matches_not_containing",
        "pattern_matches_not_starting_with",
        "pattern_matches_not_ending_with",
        "pattern_count_unique_matches",
        "pattern_median_match_length",
        "pattern_first_match_length",
        "pattern_last_match_length",
        "pattern_line_numbers_without_matching",
        "pattern_mask_nth",
        "pattern_wrap_first_match",
        "pattern_wrap_last_match",
        "pattern_center_matches",
        "pattern_every_nth_match",
        "pattern_matches_length_between",
        "pattern_nth_from_end_match",
        "pattern_reverse_each_match",
        "pattern_sort_matches_by_length",
        "pattern_wrap_nth_match",
        "pattern_mask_between",
        "pattern_count_empty_matches",
        "pattern_count_nonempty_matches",
        "pattern_max_match_length",
        "pattern_min_match_length",
        "pattern_total_gap_length",
    }
)

# 🔐 ハッシュと符号化（Phase 28）の組み込み名。_builtin から
# まとめて振り分ける。
_ENCODING_BUILTINS = frozenset(
    {
        "hash_sha256",
        "hash_sha512",
        "encode_base64",
        "decode_base64",
        "encode_hex",
        "decode_hex",
        "encode_url",
        "decode_url",
        "hash_sha384",
        "checksum_crc32",
        "checksum_adler32",
        "is_valid_base64",
        "is_valid_hex",
        "is_valid_url_encoded",
        "encode_base64_url",
        "decode_base64_url",
        "base64_to_hex",
        "hex_to_base64",
        "encode_html",
        "decode_html",
        "hash_matches",
        "hash_sha224",
        "hash_sha3_256",
        "hash_sha3_512",
        "is_valid_base64_url",
        "is_valid_base32",
        "encode_base32",
        "decode_base32",
        "base64_to_base64_url",
        "base64_url_to_base64",
        "hex_to_base64_url",
        "base64_url_to_hex",
        "encode_url_plus",
        "decode_url_plus",
        "checksum_matches",
        "hash_sha3_224",
        "hash_sha3_384",
        "hash_blake2s",
        "hash_blake2b",
        "encode_base85",
        "decode_base85",
        "is_valid_base85",
        "encode_base32_hex",
        "decode_base32_hex",
        "is_valid_base32_hex",
        "base32_to_hex",
        "hex_to_base32",
        "is_valid_hash",
        "hash_sha512_224",
        "hash_sha512_256",
        "encode_ascii85",
        "decode_ascii85",
        "is_valid_ascii85",
        "base32_hex_to_hex",
        "hex_to_base32_hex",
        "base85_to_hex",
        "hex_to_base85",
        "encode_quoted_printable",
        "decode_quoted_printable",
        "hmac_sha256",
        "hmac_sha512",
        "hmac_sha224",
        "hmac_sha384",
        "hmac_sha3_256",
        "hmac_sha3_512",
        "hmac_matches",
        "ascii85_to_hex",
        "hex_to_ascii85",
        "quoted_printable_to_hex",
        "hex_to_quoted_printable",
        "is_valid_quoted_printable",
        "encode_punycode",
        "decode_punycode",
        "is_valid_punycode",
        "hmac_sha3_224",
        "hmac_sha3_384",
        "hmac_sha512_224",
        "hmac_sha512_256",
        "encode_base58",
        "decode_base58",
        "is_valid_base58",
        "encode_z85",
        "decode_z85",
        "is_valid_z85",
        "base58_to_hex",
        "hex_to_base58",
        "z85_to_hex",
        "hex_to_z85",
        "hash_shake128",
        "hash_shake256",
        "hmac_blake2s",
        "hmac_blake2b",
        "encode_base45",
        "decode_base45",
        "is_valid_base45",
        "base45_to_hex",
        "hex_to_base45",
        "encode_base62",
        "decode_base62",
        "is_valid_base62",
        "base62_to_hex",
        "hex_to_base62",
        "checksum_fnv1a_32",
        "checksum_fnv1a_64",
        "checksum_djb2",
        "encode_base32_crockford",
        "decode_base32_crockford",
        "is_valid_base32_crockford",
        "base32_crockford_to_hex",
        "hex_to_base32_crockford",
        "encode_base36",
        "decode_base36",
        "is_valid_base36",
        "base36_to_hex",
        "hex_to_base36",
        "hash_md5",
        "hash_sha1",
        "checksum_fnv1_32",
        "checksum_fnv1_64",
        "checksum_sdbm",
        "encode_base91",
        "decode_base91",
        "is_valid_base91",
        "base91_to_hex",
        "hex_to_base91",
        "encode_uu",
        "decode_uu",
        "is_valid_uu",
    }
)

# 🎲 乱数（Phase 9 / 29）の組み込み名。_builtin からまとめて
# 振り分ける。どれも同じ生成器の並びを使う。
_RANDOM_BUILTINS = frozenset(
    {
        "random",
        "seed",
        "random_decimal",
        "random_decimal_between",
        "random_choice",
        "random_sample",
        "random_shuffle",
        "weighted_choice",
        "random_choices",
        "random_chance",
        "random_normal",
        "random_triangular",
        "random_exponential",
        "random_poisson",
        "random_binomial",
        "random_geometric",
        "roll_dice",
        "random_lottery",
        "random_walk",
        "weighted_choices",
        "weighted_sample",
        "random_partition",
        "random_derangement",
        "random_order",
        "random_lognormal",
        "random_beta",
        "random_gamma",
        "random_weibull",
        "random_cauchy",
        "random_laplace",
        "random_negative_binomial",
        "random_hypergeometric",
        "random_student_t",
        "random_chi_squared",
        "random_f_distribution",
        "random_pareto",
        "random_rayleigh",
        "random_gumbel",
        "random_logistic",
        "random_multinomial",
        "random_dirichlet",
        "weighted_order",
        "random_pairs",
        "random_rotation",
        "random_interleave",
        "random_beta_prime",
        "random_burr",
        "random_frechet",
        "random_gompertz",
        "random_power",
        "random_von_mises",
        "random_inverse_gaussian",
        "random_bernoulli",
        "random_rademacher",
        "random_subset",
        "random_cut",
        "random_adjacent_swap",
        "random_reverse_segment",
        "random_half_normal",
        "random_half_cauchy",
        "random_maxwell",
        "random_nakagami",
        "random_rice",
        "random_levy",
        "random_log_series",
        "random_zipf",
        "random_swap",
        "random_move",
        "random_insert",
        "random_remove",
        "random_groups",
        "random_kumaraswamy",
        "random_arcsine",
        "random_wigner_semicircle",
        "random_yule_simon",
        "random_borel",
        "random_beta_binomial",
        "random_zero_inflated_poisson",
        "random_truncated_normal",
        "random_window",
        "random_chunks",
        "random_replace",
        "random_duplicate",
        "random_shuffle_segment",
        "random_erlang",
        "random_inverse_gamma",
        "random_lomax",
        "random_hypsecant",
        "random_half_logistic",
        "random_reciprocal",
        "random_skellam",
        "random_sibuya",
        "random_prefix",
        "random_suffix",
        "random_extract",
        "random_remove_many",
        "random_rotate_segment",
        "random_chi",
        "random_log_logistic",
        "random_birnbaum_saunders",
        "random_raised_cosine",
        "random_continuous_bernoulli",
        "random_irwin_hall",
        "random_bates",
        "random_poisson_binomial",
        "random_segment",
        "random_drop_segment",
        "random_stride",
        "random_reverse_prefix",
        "random_reverse_suffix",
        "random_exponential_power",
        "random_moyal",
        "random_asymmetric_laplace",
        "random_hermite",
        "random_polya_aeppli",
        "random_neyman_type_a",
        "random_discrete_uniform",
        "random_truncated_exponential",
        "random_shuffle_prefix",
        "random_shuffle_suffix",
        "random_rotate_prefix",
        "random_rotate_suffix",
        "random_interleave_halves",
    }
)

# 📖 辞書とリストの拡充（Phase 30）の組み込み名。_builtin から
# まとめて振り分ける。
_COLLECTION_BUILTINS = frozenset(
    {
        "merge_dicts",
        "get_or",
        "pick",
        "omit",
        "entries",
        "from_entries",
        "map_values",
        "filter_type",
        "keep_value",
        "drop_value",
        "invert_dict",
        "rename_keys",
        "fill_defaults",
        "get_path",
        "get_path_or",
        "has_value",
        "keys_with_value",
        "zip_dict",
        "sort_dict_by_key",
        "sort_dict_by_value",
        "sum_values",
        "average_values",
        "min_entry",
        "max_entry",
        "type_counts",
        "common_keys",
        "diff_keys",
        "changed_keys",
        "deep_merge",
        "flatten_dict",
        "prefix_keys",
        "scale_values",
        "map_keys",
        "suffix_keys",
        "strip_key_prefix",
        "unflatten_dict",
        "value_counts",
        "median_values",
        "product_values",
        "top_entries",
        "bottom_entries",
        "has_path",
        "set_path",
        "remove_path",
        "dict_diff",
        "reverse_dict",
        "take_entries",
        "drop_entries",
        "filter_key_prefix",
        "filter_key_suffix",
        "strip_key_suffix",
        "keys_by_value",
        "add_dicts",
        "subtract_dicts",
        "normalize_values",
        "range_values",
        "variance_values",
        "stddev_values",
        "take_last_entries",
        "drop_last_entries",
        "first_entry",
        "last_entry",
        "entry_at",
        "filter_key_contains",
        "dict_from_keys",
        "multiply_dicts",
        "clamp_values",
        "round_values",
        "cumulative_values",
        "rank_values",
        "distinct_values",
        "keys_with_type",
        "entry_with_value",
        "last_entry_with_value",
        "count_entries_with_value",
        "has_duplicate_values",
        "swap_keys",
        "move_key",
        "rotate_entries",
        "sort_dict_by_key_length",
        "divide_dicts",
        "filter_value_range",
        "geometric_mean_values",
        "harmonic_mean_values",
        "keys_starting_with",
        "keys_ending_with",
        "keys_containing",
        "rename_key",
        "put_if_absent",
        "replace_dict_value",
        "drop_type",
        "sort_dict_by_value_length",
        "key_length_counts",
        "longest_key",
        "shortest_key",
        "sum_squares_values",
        "root_mean_square_values",
        "slice_entries",
        "split_entries",
        "chunk_entries",
        "keys_above_value",
        "keys_below_value",
        "remove_empty_values",
        "fill_missing_keys",
        "group_keys_by_type",
        "increment_values",
        "value_length_counts",
        "total_value_length",
        "longest_value_key",
        "shortest_value_key",
        "keys_at_least_value",
        "keys_at_most_value",
        "center_entries",
        "every_nth_entry",
        "reverse_range_entries",
        "wrap_values",
        "negate_values",
        "absolute_values",
        "reciprocal_values",
        "count_positive_values",
        "count_negative_values",
        "count_zero_values",
        "average_value_length",
        "first_half_entries",
        "second_half_entries",
        "even_index_entries",
        "odd_index_entries",
        "remove_min_entry",
        "remove_max_entry",
        "sort_range_entries",
        "rotate_range_entries",
        "keys_between_values",
        "count_values_between",
        "square_values",
        "sqrt_values",
        "sign_values",
        "first",
        "last",
        "take",
        "drop",
        "flatten",
        "chunk",
        "zip_lists",
        "pluck",
        "range_list",
        "rotate",
        "insert_at",
        "remove_at",
        "replace_at",
        "swap_at",
        "remove_value",
        "replace_value",
        "count_value",
        "last_index_of",
        "slice_list",
        "repeat_value",
        "map_list",
        "filter_list_type",
        "partition_value",
        "split_at",
        "windows",
        "concat_lists",
        "interleave",
        "transpose",
        "unzip_lists",
        "enumerate_list",
        "cumulative_sum",
        "differences",
        "dedupe_adjacent",
        "runs_of",
        "split_by_value",
        "indices_of",
        "starts_with_list",
        "ends_with_list",
        "common_prefix",
        "common_suffix",
        "move_to_front",
        "move_to_back",
        "insert_sorted",
        "is_sorted_list",
        "pair_up",
        "take_while_value",
        "drop_while_value",
        "every_nth",
        "pad_start_list",
        "pad_end_list",
        "remove_range",
        "insert_list_at",
        "arg_min",
        "arg_max",
        "longest_run",
        "all_equal",
        "prefixes",
        "flatten_deep",
        "suffixes",
        "take_last",
        "drop_last",
        "take_until_value",
        "drop_until_value",
        "repeat_list",
        "replace_range",
        "count_distinct",
        "mode_value",
        "least_common_value",
        "value_ratio",
        "is_palindrome_list",
        "contains_sublist",
        "index_of_sublist",
        "last_index_of_sublist",
        "count_sublist",
        "replace_sublist",
        "remove_sublist",
        "duplicate_values",
        "singleton_values",
        "values_with_count",
        "has_duplicates",
        "all_distinct",
        "adjacent_pairs",
        "expand_runs",
        "nth_from_end",
        "remove_last_value",
        "replace_first_value",
        "replace_last_value",
        "trim_start_value",
        "trim_end_value",
        "group_consecutive",
        "split_into",
        "windows_with_step",
        "run_lengths",
        "run_values",
        "count_common",
        "is_subset",
        "is_disjoint",
        "take_at_indices",
        "drop_at_indices",
        "replace_at_indices",
        "move_element",
        "remove_values",
        "keep_values",
        "count_runs",
        "longest_run_length",
        "shortest_run_length",
        "most_common_values",
        "least_common_values",
        "zip_longest_lists",
        "transpose_padded",
        "swap_elements",
        "reverse_range",
        "center_elements",
        "count_inversions",
        "longest_ascending_run",
        "longest_descending_run",
        "split_ascending_runs",
        "split_descending_runs",
        "count_ascending_pairs",
        "count_descending_pairs",
        "count_equal_pairs",
        "adjacent_sums",
        "adjacent_products",
        "first_half",
        "second_half",
        "even_index_elements",
        "odd_index_elements",
        "local_maxima",
        "local_minima",
        "remove_min_element",
        "remove_max_element",
        "sort_range",
        "rotate_range",
        "adjacent_ratios",
        "count_sign_changes",
        "count_between",
    }
)

# 📅 曜日は日本語で返す（月曜始まり）。datetime.weekday() の
# 0（月曜）から 6（日曜）に対応する。
_WEEKDAY_NAMES = (
    "月曜日",
    "火曜日",
    "水曜日",
    "木曜日",
    "金曜日",
    "土曜日",
    "日曜日",
)

# 📅 日付・日時の文字列の形。日付は "2026-12-23"、日時は
# "2026-12-23 13:05:09"（区切りは空白か T）。桁数は固定する。
_DATE_TEXT = re.compile(
    r"(\d{4})-(\d{2})-(\d{2})"
    r"(?:[ T](\d{2}):(\d{2}):(\d{2}))?"
)

# 📅 時刻だけの形（時:分、または時:分:秒）。範囲の確認は
# is_valid_time 側で行う。
_TIME_TEXT = re.compile(r"(\d{2}):(\d{2})(?::(\d{2}))?")

# 🎲 乱数の生成器（SplitMix64）。Python の random に頼らず自前で
# 持つことで、seed で種を固定した並びが Python のバージョンや
# 実行環境によらず同じになる。既定の種は実行のたびに変える。
_MASK64 = (1 << 64) - 1

# 🔢 number が受け付ける形：符号（任意）＋数字＋小数部（任意）。
# 空白は前後だけ許し、指数表記・16 進数・下線入りは受け付けない
# （数値リテラルと同じ見た目にそろえる）。
_NUMBER_TEXT = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)")

# 🧾 format の書式指定（{} の中の : の後ろ）の形：
# [[埋める文字]寄せ方][符号][0][幅][,][.小数点以下の桁数][種類]
# 寄せ方は <（左）・>（右）・^（中央）、種類は f（小数）・
# %（百分率）・d（整数）・s（文字列）で、省略もできる。
_FORMAT_SPEC = re.compile(
    r"(?:(.)?([<>^]))?([+\- ])?(0)?([0-9]*)(,)?"
    r"(?:\.([0-9]+))?([fd%s])?",
    re.DOTALL,
)

# 🧾 format の幅と小数点以下の桁数の上限。書き間違いで巨大な
# 文字列を作らないようにする。
_FORMAT_WIDTH_LIMIT = 1000
_FORMAT_PRECISION_LIMIT = 100

# 🔤 repeat_text と pad_left / pad_right / pad_center の結果の
# 上限。書き間違いで巨大な文字列を作らないようにする。
_TEXT_RESULT_LIMIT = 1_000_000

# 🧺 range_list と repeat_value の結果の上限。書き間違いで
# 巨大なリストを作らないようにする。
_LIST_RESULT_LIMIT = 1_000_000

# 🔎 正規表現（Phase 27）の上限。パターン・対象の文字列・繰り返し
# 回数・結果の件数に歯止めを付け、書き間違いや重すぎるパターンで
# 終わらなくならないようにする。置換結果は文字列の上限と同じ。
_PATTERN_LIMIT = 500
_PATTERN_TEXT_LIMIT = 100_000
_PATTERN_REPEAT_LIMIT = 1000
_PATTERN_RESULT_LIMIT = 100_000

# 🔐 ハッシュと符号化（Phase 28）の上限。入力と結果のどちらも
# 文字列の上限までに抑える（符号化で長くなる分も含める）。
_ENCODING_LIMIT = _TEXT_RESULT_LIMIT

# 🔐 Base58 は全体を 1 つの数として変換するため、巨大な入力で
# 終わらなくならないよう対象のバイト列に上限を付ける。
_BASE58_LIMIT = 4096
_BASE58_ALPHABET = (
    "123456789ABCDEFGHJKLMNPQRSTUVWXYZ"
    "abcdefghijkmnopqrstuvwxyz"
)
_Z85_ALPHABET = (
    "0123456789abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ.-:+=^!/*?&<>()[]{}@%$#"
)
# 🔐 Base45 は QR コード向けの 45 文字で、空白も文字の 1 つ。
# Base62 は数字・大文字・小文字だけを使う。
_BASE45_ALPHABET = (
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
)
_BASE62_ALPHABET = (
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "abcdefghijklmnopqrstuvwxyz"
)
# 🔐 Crockford Base32 は見間違えやすい I・L・O・U を除いた
# 32 文字で、埋めの = は付けない。Base36 は数字と小文字だけ。
_BASE32_CROCKFORD_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
_BASE36_ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"
_BASE91_ALPHABET = (
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "abcdefghijklmnopqrstuvwxyz"
    "0123456789"
    "!#$%&()*+,./:;<=>?@[]^_`{|}~\""
)

# 🔐 encode_url でそのまま残す文字（URL の予約されていない文字）。
# それ以外は UTF-8 のバイトごとに %XX の形にする。
_URL_SAFE = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "abcdefghijklmnopqrstuvwxyz"
    "0123456789-_.~"
)


def _is_number(value: object) -> bool:
    # 🔧 bool は数値として数えない（True を 1 として計算させない）。
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class Evaluator:
    def __init__(
        self,
        input_fn: Callable[[str], str] | None = None,
        seed: int | None = None,
        source_path: str | Path | None = None,
        clock: Callable[[], datetime.datetime] | None = None,
        arguments: Iterable[str] | None = None,
        environ: Mapping[str, str] | None = None,
        sleeper: Callable[[float], None] | None = None,
    ) -> None:
        # 💬 ask の入力先。既定は組み込み input で、テストでは
        # 固定の入力を返す関数を差し込める。
        self._input = input if input_fn is None else input_fn
        # 📅 現在時刻の取得先。既定は実行環境のローカル時刻で、
        # テストでは固定の時刻を返す関数を差し込める。
        self._clock = datetime.datetime.now if clock is None else clock
        # ⌨️ コマンドライン引数。asl run のファイル名の後ろ（対話
        # モードでは asl repl の後ろ）に書かれた文字列の並びで、
        # args() がリストとして返す。渡されなければ空のリスト。
        # 外で書き換えられても影響しないよう写しを持つ。
        self._arguments = [] if arguments is None else list(arguments)
        # 🌡️ 環境変数の読み取り先。渡されなければ実行環境の
        # 環境変数をそのつど読む。テストでは固定の辞書を差し込める
        # （写しを持つので、外で書き換えても届かない）。読み取り
        # 専用で、プログラムから書き換える手段は用意しない。
        self._environ = None if environ is None else dict(environ)
        # ⏳ 待つ処理。既定は time.sleep で、テストでは実際に
        # 待たない関数を差し込める。Ctrl-C（KeyboardInterrupt）は
        # そのまま外へ出し、try / rescue では受け止めない。
        self._sleeper = time.sleep if sleeper is None else sleeper
        # 🎲 乱数の状態。種を渡せば並びを固定でき、渡さなければ
        # 実行のたびに違う並びになる。対話モードではセッションの
        # 間ずっと同じ評価器を使うので、並びはそのまま続く。
        self._random_state = (
            secrets.randbits(64) if seed is None else seed & _MASK64
        )
        self.env = Environment()
        # 🍳 レシピは変数とは別の名前空間に置く。同名の変数と
        # レシピがあっても、名前だけなら変数、() 付きならレシピ。
        self.recipes: dict[str, RecipeDef] = {}
        # 📚 取り込みの管理。実行中のファイルの並び（循環の検出）、
        # 取り込み済みのファイル（二重取り込みの防止）、相対パスの
        # 基準になるフォルダ、エラー表示用のファイル名を持つ。
        # 対話モードでは基準はその時点の作業フォルダにする。
        main_path = (
            None if source_path is None else Path(source_path).resolve()
        )
        self._import_stack: list[Path] = (
            [] if main_path is None else [main_path]
        )
        self._imported: set[Path] = set()
        self._dir_stack: list[Path] = (
            [] if main_path is None else [main_path.parent]
        )
        self._source_stack: list[str | None] = [None]
        # 📚 レシピがどのファイルで定義されたか。呼び出し時に起きた
        # エラーの場所表示に使う（本体のファイルは None）。
        self._recipe_sources: dict[str, str | None] = {}

    def evaluate(self, statements: list[object]) -> None:
        try:
            self._execute_all(statements, self.env)
        except (_BreakSignal, _ContinueSignal) as signal:
            # 🔁 Parser が弾く形だが、AST を直接渡された場合も
            # 日本語の実行エラーにする。
            raise AslRuntimeError(
                f"line {signal.line}: break / continue は繰り返し"
                "（repeat / while）の中で使ってください"
            ) from None
        except _ServeSignal as signal:
            # 🍳 Parser が弾く形だが、AST を直接渡された場合も
            # 日本語の実行エラーにする。
            raise AslRuntimeError(
                f"line {signal.line}: serve はレシピの中で使ってください"
            ) from None

    def _execute_all(
        self, statements: list[object], env: Environment
    ) -> None:
        for statement in statements:
            self._execute(statement, env)

    def _execute(self, statement: object, env: Environment) -> None:
        if isinstance(statement, SayStatement):
            value = self._value(statement.expression, env)
            print(f"AURORA: {self._display(value)}")
            return
        if isinstance(statement, AddStatement):
            env.define(
                statement.name,
                self._value(statement.expression, env),
                statement.line,
            )
            return
        if isinstance(statement, AssignStatement):
            env.assign(
                statement.name,
                self._value(statement.expression, env),
                statement.line,
            )
            return
        if isinstance(statement, IndexAssignStatement):
            target = self._value(statement.target, env)
            index = self._checked_index(
                target,
                statement.index,
                env,
                statement.line,
                for_assign=True,
            )
            if isinstance(target, str):
                # 🔤 文字列は書き換えられない。位置の確認の後・右辺の
                # 評価の前に弾く（ask の入力を無駄に消費しないため）。
                raise AslRuntimeError(
                    f"line {statement.line}: "
                    "文字列の文字は書き換えられません"
                    "（replace で新しい文字列を作ってください）"
                )
            # 🧺 位置が正しいと分かってから値を評価する
            # （ask の入力を無駄に消費しないため）。辞書は無いキーへの
            # 代入で新しい組が増え、あるキーでは値だけが変わる。
            assert isinstance(target, (list, dict))
            target[index] = self._value(statement.expression, env)
            return
        if isinstance(statement, IfStatement):
            self._execute_if(statement, env)
            return
        if isinstance(statement, RepeatStatement):
            self._execute_repeat(statement, env)
            return
        if isinstance(statement, RecipeDef):
            self._define_recipe(statement)
            return
        if isinstance(statement, ImportStatement):
            self._execute_import(statement, env)
            return
        if isinstance(statement, CallStatement):
            # 🍳 呼び出し文では戻り値を使わない（serve が無くてもよい）。
            self._call(statement.call, env)
            return
        if isinstance(statement, ExprStatement):
            # 💬 対話モードの式文は値をそのまま表示する。呼び出し
            # だけの場合は serve が無ければ何も表示しない。
            if isinstance(statement.expression, CallExpr):
                value = self._call(statement.expression, env)
                if value is not _NO_VALUE:
                    print(self._display(value))
                return
            value = self._value(statement.expression, env)
            print(self._display(value))
            return
        if isinstance(statement, TryStatement):
            self._execute_try(statement, env)
            return
        if isinstance(statement, WhileStatement):
            self._execute_while(statement, env)
            return
        if isinstance(statement, BreakStatement):
            raise _BreakSignal(statement.line)
        if isinstance(statement, ContinueStatement):
            raise _ContinueSignal(statement.line)
        if isinstance(statement, ServeStatement):
            raise _ServeSignal(
                self._value(statement.expression, env), statement.line
            )

        raise RuntimeError("unknown AST node")

    def _execute_try(
        self, statement: TryStatement, env: Environment
    ) -> None:
        try:
            self._execute_all(statement.body, env)
        except AslRuntimeError as error:
            # 🛟 受け止めるのは言語の実行エラーだけ。serve / break /
            # continue の合図・構文エラー・Ctrl-C・深すぎる再帰は
            # ここを通らず、そのまま外へ進む。エラーまでに実行された
            # 文の効果は残り、rescue の後は次の文へ進む。
            self._execute_rescue(statement, env, error)

    def _execute_rescue(
        self,
        statement: TryStatement,
        env: Environment,
        error: AslRuntimeError,
    ) -> None:
        name = statement.error_name
        if name is None:
            self._execute_all(statement.rescue_body, env)
            return
        # 🛟 エラーメッセージは rescue の中だけ、その名前で読める。
        # 同名の変数があっても一時的に隠し、終わったら元へ戻す
        # （rescue の中でその名前へ代入しても外へは残らない）。
        had_value = name in env.bindings
        previous = env.bindings.get(name)
        env.bindings[name] = str(error)
        try:
            self._execute_all(statement.rescue_body, env)
        finally:
            if had_value:
                env.bindings[name] = previous
            else:
                env.bindings.pop(name, None)

    def _execute_import(
        self, statement: ImportStatement, env: Environment
    ) -> None:
        line = statement.line
        if not statement.path.strip():
            raise AslRuntimeError(
                f"line {line}: import のファイル名は空にできません"
            )
        candidate = Path(statement.path)
        if not candidate.suffix:
            # 📚 拡張子を省略したら .asl を補う。
            candidate = candidate.with_suffix(".asl")
        base = self._dir_stack[-1] if self._dir_stack else Path.cwd()
        resolved = (
            candidate if candidate.is_absolute() else base / candidate
        ).resolve()
        if resolved in self._imported:
            # 📚 同じファイルは 1 回だけ取り込む（2 回目は何もしない）。
            return
        if resolved in self._import_stack:
            chain = " → ".join(
                [path.name for path in self._import_stack]
                + [resolved.name]
            )
            raise AslRuntimeError(
                f"line {line}: ファイルの取り込みが循環しています"
                f"（{chain}）"
            )
        try:
            source = resolved.read_text(encoding="utf-8")
        except FileNotFoundError:
            raise AslRuntimeError(
                f"line {line}: 取り込むファイルが見つかりません: "
                f"{statement.path}"
            ) from None
        except IsADirectoryError:
            raise AslRuntimeError(
                f"line {line}: 取り込めません"
                f"（ディレクトリです）: {statement.path}"
            ) from None
        except UnicodeDecodeError:
            raise AslRuntimeError(
                f"line {line}: 取り込むファイルの文字コードが "
                f"UTF-8 ではありません: {statement.path}"
            ) from None
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: 取り込むファイルを開けません: "
                f"{statement.path} ({error})"
            ) from None
        display = self._display_path(resolved)
        try:
            program = Parser(Lexer(source).tokenize()).parse()
        except SyntaxError as error:
            # 📚 取り込んだファイルの構文エラーは、どのファイルの
            # 何行目か分かる形にする（try では受け止められない）。
            raise SyntaxError(
                self._with_source(str(error), display)
            ) from None
        self._import_stack.append(resolved)
        self._dir_stack.append(resolved.parent)
        self._source_stack.append(display)
        try:
            self._execute_all(program, env)
        except AslRuntimeError as error:
            # 📚 実行エラーもファイル名付きにする。入力終了などの
            # 種類は保つ（対話モードの終了判定に使うため）。
            raise type(error)(
                self._with_source(str(error), display)
            ) from None
        finally:
            self._import_stack.pop()
            self._dir_stack.pop()
            self._source_stack.pop()
        # 📚 成功したときだけ取り込み済みにする。失敗した場合は
        # 直してからもう一度取り込める（対話モードでも同じ）。
        self._imported.add(resolved)

    @staticmethod
    def _display_path(resolved: Path) -> str:
        # 📚 エラー表示用のパス。作業フォルダの中なら相対パス、
        # 外なら絶対パスで示す（同名ファイルの区別が付く形）。
        try:
            return str(resolved.relative_to(Path.cwd()))
        except ValueError:
            return str(resolved)

    @staticmethod
    def _with_source(message: str, display: str | None) -> str:
        # 📚 「line N: ...」を「ファイル名:N: ...」に直す。すでに
        # ファイル名が付いているメッセージ（入れ子の取り込みや
        # 別ファイルのレシピ内エラー）はそのままにする。
        if display is None:
            return message
        return re.sub(
            r"^line (\d+):", f"{display}:\\1:", message, count=1
        )

    def _define_recipe(self, statement: RecipeDef) -> None:
        if statement.name in self.recipes:
            raise AslRuntimeError(
                f"line {statement.line}: "
                f"レシピ '{statement.name}' はすでに定義されています"
            )
        self.recipes[statement.name] = statement
        self._recipe_sources[statement.name] = self._source_stack[-1]

    def _call(self, call: CallExpr, env: Environment) -> object:
        recipe = self.recipes.get(call.name)
        if recipe is None and call.name in _BUILTIN_ARITY:
            return self._builtin(call, env)
        if recipe is None:
            raise AslRuntimeError(
                f"line {call.line}: "
                f"レシピ '{call.name}' は定義されていません"
            )
        if len(call.arguments) != len(recipe.parameters):
            raise AslRuntimeError(
                f"line {call.line}: レシピ '{call.name}' の引数は "
                f"{len(recipe.parameters)} 個ですが、"
                f"{len(call.arguments)} 個渡されています"
            )
        # 🍳 引数は呼び出し側のスコープで評価してから渡す。
        values = [self._value(argument, env) for argument in call.arguments]
        local = Environment(parent=self.env)
        for parameter, value in zip(recipe.parameters, values, strict=True):
            local.bindings[parameter] = value
        try:
            self._execute_all(recipe.body, local)
        except AslRuntimeError as error:
            # 📚 取り込んだファイルのレシピで起きたエラーは、その
            # ファイル名と行番号で示す（呼び出し元の try でも同じ）。
            raise type(error)(
                self._with_source(
                    str(error), self._recipe_sources.get(call.name)
                )
            ) from None
        except (_BreakSignal, _ContinueSignal) as signal:
            # 🔁 レシピの中の break / continue は、呼び出し元の
            # 繰り返しには効かない（Parser が弾く形の保険）。
            raise AslRuntimeError(
                f"line {signal.line}: break / continue は繰り返し"
                "（repeat / while）の中で使ってください"
            ) from None
        except _ServeSignal as signal:
            return signal.value
        return _NO_VALUE

    def _builtin(self, call: CallExpr, env: Environment) -> object:
        arity = _BUILTIN_ARITY[call.name]
        if isinstance(arity, str) and arity.endswith("+"):
            # 🧾 format は書式文字列 1 個以上、join_path はパスの
            # 部分 2 個以上ならいくつでもよい。
            minimum = int(arity[:-1])
            if len(call.arguments) < minimum:
                raise AslRuntimeError(
                    f"line {call.line}: {call.name} の引数は "
                    f"{minimum} 個以上ですが、"
                    f"{len(call.arguments)} 個渡されています"
                )
        else:
            allowed = arity if isinstance(arity, tuple) else (arity,)
            if len(call.arguments) not in allowed:
                expected = " 個か ".join(str(count) for count in allowed)
                raise AslRuntimeError(
                    f"line {call.line}: {call.name} の引数は "
                    f"{expected} 個ですが、"
                    f"{len(call.arguments)} 個渡されています"
                )
        values = [self._value(argument, env) for argument in call.arguments]
        line = call.line
        name = call.name

        if name == "args":
            # ⌨️ 引数は文字列のリストで返す。呼び出すたびに新しい
            # リストにする（push や要素の書き換えが次に受け取る
            # 引数へ届かない）。
            return list(self._arguments)
        if name in ("env", "has_env"):
            return self._env_builtin(name, values, line)
        if name == "wait":
            return self._wait_builtin(values[0], line)
        if name in _TYPE_BUILTINS:
            return self._type_builtin(name, values[0])
        if name == "format":
            return self._format_builtin(values, line)
        if name == "count":
            # 🔤 要素数・文字数・組の数は同じ count で数える。
            if isinstance(values[0], (list, str, dict)):
                return len(values[0])
            raise AslRuntimeError(
                f"line {line}: count に渡せるのは"
                "リストか文字列か辞書だけです"
            )
        if name in ("keys", "values", "has", "remove"):
            # 📖 キーは入れた順に並ぶ。keys / values は新しいリストで
            # 返す（元の辞書を変えても、返したリストは変わらない）。
            target = self._require_dict(values[0], line, name)
            if name == "keys":
                return list(target.keys())
            if name == "values":
                return list(target.values())
            key = self._require_key(values[1], line, name)
            if name == "has":
                return key in target
            # 📖 remove は取り除いた値を返す（pop と同じ流儀）。
            if key not in target:
                raise AslRuntimeError(
                    f"line {line}: キー '{key}' は辞書にありません"
                )
            return target.pop(key)
        if name in ("push", "pop"):
            target = self._require_list(values[0], line, name)
            if name == "push":
                # 🧺 末尾へ足して、更新後のリストそのものを返す
                # （文としても式としても使える）。
                target.append(values[1])
                return target
            # 🧺 pop は末尾の要素を取り除いて返す。
            if not target:
                raise AslRuntimeError(
                    f"line {line}: 空のリストから pop はできません"
                )
            return target.pop()
        if name in _FILE_BUILTINS:
            return self._file_builtin(name, values, line)
        if name in _LIST_BUILTINS:
            return self._list_builtin(name, values, line)
        if name in _STATISTICS_BUILTINS:
            try:
                return self._statistics_builtin(name, values, line)
            except OverflowError:
                # 📈 巨大な値の対数・逆数・2 乗などで生じる
                # あふれを、行番号付き日本語エラーへそろえる。
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in _COLLECTION_BUILTINS:
            return self._collection_builtin(name, values, line)
        if name in (
            "parse_json",
            "to_json",
            "is_valid_json",
            "format_json",
            "minify_json",
            "to_json_pretty",
            "parse_json_lines",
            "to_json_lines",
            "is_valid_json_lines",
            "sort_json",
            "to_json_sorted",
            "json_keys",
        ):
            return self._json_builtin(name, values, line)
        if name in (
            "parse_csv",
            "to_csv",
            "parse_csv_records",
            "to_csv_records",
            "is_valid_csv",
            "csv_header",
            "csv_shape",
        ):
            return self._csv_builtin(name, values, line)
        if name in (
            "csv_to_json",
            "json_to_csv",
            "parse_query_string",
            "to_query_string",
            "parse_key_values",
            "to_key_values",
            "parse_markdown_table",
            "to_markdown_table",
            "is_valid_query_string",
            "is_valid_key_values",
            "is_valid_markdown_table",
            "parse_ini",
            "to_ini",
            "is_valid_ini",
            "json_lines_to_json",
            "json_to_json_lines",
            "csv_to_markdown_table",
            "markdown_table_to_csv",
            "format_csv",
            "sort_csv",
            "json_depth",
            "parse_toml",
            "to_toml",
            "is_valid_toml",
            "ini_to_json",
            "json_to_ini",
            "key_values_to_json",
            "json_to_key_values",
            "format_ini",
            "sort_ini",
            "sort_key_values",
            "format_query_string",
            "csv_column",
            "markdown_table_shape",
            "toml_to_json",
            "json_to_toml",
            "format_toml",
            "sort_toml",
            "query_string_to_json",
            "json_to_query_string",
            "markdown_table_to_json",
            "json_to_markdown_table",
            "format_markdown_table",
            "sort_markdown_table",
            "markdown_table_column",
            "transpose_csv",
            "reverse_csv_rows",
            "ini_to_toml",
            "toml_to_ini",
            "query_string_to_key_values",
            "key_values_to_query_string",
            "format_key_values",
            "format_json_lines",
            "sort_json_lines",
            "transpose_markdown_table",
            "reverse_markdown_table_rows",
            "reverse_csv_columns",
            "count_csv_rows",
            "count_markdown_table_rows",
            "ini_sections",
            "csv_to_json_lines",
            "json_lines_to_csv",
            "markdown_table_to_json_lines",
            "json_lines_to_markdown_table",
            "ini_to_csv",
            "csv_to_ini",
            "reverse_json_lines",
            "reverse_key_values",
            "reverse_query_string",
            "count_json_lines",
            "count_ini_keys",
            "ini_key_counts",
            "toml_keys",
            "key_values_to_csv",
            "csv_to_key_values",
            "query_string_to_csv",
            "csv_to_query_string",
            "ini_to_json_lines",
            "json_lines_to_ini",
            "json_lines_keys",
            "markdown_table_header",
            "count_csv_columns",
            "count_markdown_table_columns",
            "count_ini_sections",
            "count_toml_keys",
            "toml_sections",
            "key_values_to_json_lines",
            "json_lines_to_key_values",
            "query_string_to_json_lines",
            "json_lines_to_query_string",
            "toml_to_csv",
            "csv_to_toml",
            "query_string_keys",
            "key_values_keys",
            "toml_section_keys",
            "json_lines_values",
            "count_query_string_pairs",
            "count_key_values",
            "count_toml_sections",
        ):
            return self._data_format_builtin(name, values, line)
        if name in _PATTERN_BUILTINS:
            return self._pattern_builtin(name, values, line)
        if name in _ENCODING_BUILTINS:
            return self._encoding_builtin(name, values, line)
        if name in _DATE_BUILTINS:
            return self._date_builtin(name, values, line)
        if name in (
            "floor",
            "ceil",
            "trunc",
            "round",
            "abs",
            "min",
            "max",
            "sqrt",
            "power",
            "divide_trunc",
            "sign",
            "clamp",
            "between",
            "lerp",
            "inverse_lerp",
            "map_range",
            "gcd",
            "lcm",
            "is_even",
            "is_odd",
            "round_to",
            "factorial",
            "is_prime",
            "divisors",
            "prime_factors",
            "digit_sum",
            "digit_count",
            "is_multiple_of",
            "is_coprime",
            "percent_of",
            "percent_change",
            "increase_by_percent",
            "decrease_by_percent",
            "is_perfect_square",
            "is_perfect_cube",
            "integer_sqrt",
            "next_prime",
            "prev_prime",
            "prime_count",
            "to_base",
            "from_base",
            "digits_of",
            "from_digits",
            "simplify_fraction",
            "percent_to_fraction",
            "compound_percent",
            "is_triangular_number",
            "triangular_number",
            "combinations",
            "permutations",
            "totient",
            "divisor_count",
            "divisor_sum",
            "is_perfect_number",
            "digital_root",
            "reverse_digits",
            "is_palindrome_number",
            "fraction_to_percent",
            "percent_difference",
            "is_abundant_number",
            "is_deficient_number",
            "aliquot_sum",
            "mobius_function",
            "liouville_function",
            "integer_log2",
            "bit_count",
            "bit_length",
            "trailing_zeros",
            "one_bit_ratio",
            "percent_point_change",
            "percent_to_ratio",
            "remaining_percent",
            "is_fibonacci_number",
            "is_harshad_number",
            "is_armstrong_number",
            "is_squarefree",
            "fibonacci_number",
            "catalan_number",
            "double_factorial",
            "primorial",
            "partition_count",
            "ratio_to_percent",
            "percent_of_percent",
            "add_fractions",
            "multiply_fractions",
            "is_pentagonal_number",
            "is_hexagonal_number",
            "is_pronic_number",
            "pentagonal_number",
            "hexagonal_number",
            "lucas_number",
            "bell_number",
            "derangement_count",
            "subtract_fractions",
            "divide_fractions",
            "compare_fractions",
            "percent_to_per_mille",
            "per_mille_to_percent",
            "is_heptagonal_number",
            "is_octagonal_number",
            "is_sphenic_number",
            "heptagonal_number",
            "octagonal_number",
            "tetrahedral_number",
            "lazy_caterer_number",
            "cake_number",
            "percent_to_basis_points",
            "basis_points_to_percent",
            "ratio_to_per_mille",
            "per_mille_to_ratio",
            "per_mille_to_fraction",
            "is_nonagonal_number",
            "is_decagonal_number",
            "is_semiprime_number",
            "nonagonal_number",
            "decagonal_number",
            "square_pyramidal_number",
            "jacobsthal_number",
            "pell_number",
            "ratio_to_basis_points",
            "basis_points_to_ratio",
            "basis_points_to_fraction",
            "fraction_to_per_mille",
            "fraction_to_basis_points",
            "is_hendecagonal_number",
            "is_dodecagonal_number",
            "is_practical_number",
            "hendecagonal_number",
            "dodecagonal_number",
            "pentagonal_pyramidal_number",
            "jacobsthal_lucas_number",
            "pell_lucas_number",
            "ratio_to_parts_per_million",
            "parts_per_million_to_ratio",
            "percent_to_parts_per_million",
            "parts_per_million_to_percent",
            "fraction_to_parts_per_million",
            "pi",
            "e",
            "tau",
            "sin",
            "cos",
            "tan",
            "asin",
            "acos",
            "atan",
            "atan2",
            "hypot",
            "degrees",
            "radians",
            "exp",
            "log",
            "log10",
            "log2",
        ):
            return self._numeric_builtin(name, values, line)
        if name in _RANDOM_BUILTINS:
            return self._random_builtin(name, values, line)
        if name == "number":
            return self._to_number(values[0], line)
        if name == "text":
            # 🔤 表示形式そのままを文字列にする（真偽値は true / false、
            # リストは [1, "卵"] 形式）。文字列はそのまま返す。
            return self._display(values[0])
        if name == "join":
            items = self._require_list(values[0], line, name)
            separator = self._require_string(values[1], line, name)
            return separator.join(self._display(item) for item in items)
        if name == "join_lines":
            # 🔤 行のリストを改行でつなぐ（split_lines の逆）。
            # 最後の行の後ろに改行は付けず、空のリストは空の
            # 文字列。要素に改行が入っていると行の境目が
            # 分からなくなるため知らせる。
            items = self._require_list(values[0], line, name)
            for index, item in enumerate(items, start=1):
                if not isinstance(item, str):
                    raise AslRuntimeError(
                        f"line {line}: join_lines の {index} 番目は"
                        "文字列で書いてください"
                    )
                if "\n" in item or "\r" in item:
                    raise AslRuntimeError(
                        f"line {line}: join_lines の {index} 番目に"
                        "改行は入れられません"
                    )
            result = "\n".join(items)
            if len(result) > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: join_lines の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            return result

        if name == "contains" and isinstance(values[0], list):
            # 🧺 リストの contains は、== と同じ比べ方で要素を探す
            # （入れ子のリスト・辞書も中身で比べ、1 と true は別）。
            return any(
                self._equal(item, values[1], set())
                for item in values[0]
            )
        if name == "contains" and not isinstance(values[0], str):
            raise AslRuntimeError(
                f"line {line}: contains に渡せるのは"
                "文字列かリストだけです"
            )

        # 🔤 ここから先は文字列が主役の操作。
        text = self._require_string(values[0], line, name)
        if name == "trim":
            return text.strip()
        if name == "upper":
            return text.upper()
        if name == "lower":
            return text.lower()
        if name == "contains":
            part = self._require_string(values[1], line, name)
            return part in text
        if name == "replace":
            old = self._require_string(values[1], line, name)
            new = self._require_string(values[2], line, name)
            if not old:
                raise AslRuntimeError(
                    f"line {line}: replace の探す文字列は空にできません"
                )
            return text.replace(old, new)
        if name == "slice":
            start = self._slice_position(values[1], line, "開始位置")
            end = self._slice_position(values[2], line, "終了位置")
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: slice の開始位置は終了位置以下で"
                    "書いてください"
                )
            if end > len(text):
                raise AslRuntimeError(
                    f"line {line}: slice の終了位置 {end} は範囲外です"
                    f"（文字は {len(text)} 文字です）"
                )
            # 🔤 終了位置の文字は含めない（添字と同じ 0 始まり）。
            return text[start:end]
        if name == "repeat_text":
            times = self._require_integer(
                values[1], line, name, "回数"
            )
            if times < 0:
                raise AslRuntimeError(
                    f"line {line}: repeat_text の回数は "
                    "0 以上で書いてください"
                )
            if text and times > _TEXT_RESULT_LIMIT // len(text):
                raise AslRuntimeError(
                    f"line {line}: repeat_text の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            return text * times
        if name in ("pad_left", "pad_right", "pad_center"):
            width = self._require_integer(values[1], line, name, "幅")
            if width < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の幅は "
                    "0 以上で書いてください"
                )
            if width > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の幅は "
                    f"{_TEXT_RESULT_LIMIT} までです"
                )
            fill = " "
            if len(values) == 3:
                if not isinstance(values[2], str):
                    raise AslRuntimeError(
                        f"line {line}: {name} の埋める文字は"
                        "文字列で書いてください"
                    )
                fill = values[2]
                if len(fill) != 1:
                    raise AslRuntimeError(
                        f"line {line}: {name} の埋める文字は "
                        "1 文字で書いてください"
                    )
            # 🔤 幅は表示幅ではなく文字数で数える。すでに幅以上
            # なら切り詰めず、そのまま返す。
            padding = width - len(text)
            if padding <= 0:
                return text
            if name == "pad_left":
                return fill * padding + text
            if name == "pad_right":
                return text + fill * padding
            # 🔤 中央へ埋めるとき、余りが奇数なら右側を 1 文字
            # 多くする（format の中央寄せと同じ）。
            left = padding // 2
            return fill * left + text + fill * (padding - left)
        if name == "split_lines":
            return self._split_lines(text)
        if name in ("starts_with", "ends_with"):
            part = self._require_string(values[1], line, name)
            # 🔤 空の文字列は、どの文字列の先頭・末尾にもある
            # ものとして扱う（contains の空の部分と同じ考え方）。
            if name == "starts_with":
                return text.startswith(part)
            return text.endswith(part)
        if name in ("count_text", "find_text"):
            part = self._require_string(values[1], line, name)
            if not part:
                raise AslRuntimeError(
                    f"line {line}: {name} の探す文字列は"
                    "空にできません"
                )
            # 🔤 出現回数は重ならないように左から数える
            # （"aaa" の中の "aa" は 1 回）。位置は添字と同じ
            # 0 始まりで、無ければ -1 を返す。
            if name == "count_text":
                return text.count(part)
            return text.find(part)
        if name in ("take_text", "drop_text"):
            count = self._require_integer(
                values[1], line, name, "文字数"
            )
            if count < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の文字数は "
                    "0 以上で書いてください"
                )
            # 🔤 文字数より多く指定したら、ある分だけを返す
            # （リストの take / drop と同じ流儀）。
            if name == "take_text":
                return text[:count]
            return text[count:]
        if name == "split_words":
            # 🔤 空白（半角・全角の空白、タブ、改行）の連続を
            # 区切りにし、前後の空白は読み飛ばす。空白だけの
            # 文字列と空の文字列は、どちらも空のリスト。
            return text.split()
        if name == "wrap_text":
            width = self._require_integer(values[1], line, name, "幅")
            if width < 1:
                raise AslRuntimeError(
                    f"line {line}: wrap_text の幅は "
                    "1 以上で書いてください"
                )
            if width > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: wrap_text の幅は "
                    f"{_TEXT_RESULT_LIMIT} までです"
                )
            return self._wrap_text(text, width)
        if name == "count_lines":
            # 🔤 行数は split_lines と同じ分け方で数える
            # （空の文字列は 0 行、最後の改行の後ろに空の行は
            # 作らない）。
            return len(self._split_lines(text))
        if name == "count_words":
            # 🔤 単語数は split_words と同じ分け方で数える
            # （空白だけの文字列は 0 語）。
            return len(text.split())
        if name == "find_last_text":
            part = self._require_string(values[1], line, name)
            if not part:
                raise AslRuntimeError(
                    f"line {line}: find_last_text の探す文字列は"
                    "空にできません"
                )
            # 🔤 最後に見つかった位置（添字と同じ 0 始まり）。
            # 無ければ find_text と同じく -1 を返す。
            return text.rfind(part)
        if name == "replace_times":
            old = self._require_string(values[1], line, name)
            new = self._require_string(values[2], line, name)
            times = self._require_integer(
                values[3], line, name, "回数"
            )
            if not old:
                raise AslRuntimeError(
                    f"line {line}: replace_times の探す文字列は"
                    "空にできません"
                )
            if times < 0:
                raise AslRuntimeError(
                    f"line {line}: replace_times の回数は "
                    "0 以上で書いてください"
                )
            # 🔤 左から重ならないように、指定した回数まで
            # 置き換える。0 回はそのまま、見つかった数より
            # 多い回数はある分だけ置き換える。
            replaced = min(times, text.count(old))
            result_length = len(text) + replaced * (
                len(new) - len(old)
            )
            if result_length > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: replace_times の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            return text.replace(old, new, times)
        if name in ("remove_prefix", "remove_suffix"):
            part = self._require_string(values[1], line, name)
            # 🔤 先頭・末尾にその部分があるときだけ取り除く。
            # 無い場合と空の部分は、そのまま返す。
            if name == "remove_prefix":
                return text.removeprefix(part)
            return text.removesuffix(part)
        if name == "trim_left":
            # 🔤 先頭の空白だけを取り除く（trim の片側版）。
            return text.lstrip()
        if name == "trim_right":
            # 🔤 末尾の空白だけを取り除く（trim の片側版）。
            return text.rstrip()
        if name == "indent_lines":
            prefix = self._require_string(values[1], line, name)
            if "\n" in prefix or "\r" in prefix:
                raise AslRuntimeError(
                    f"line {line}: indent_lines の行頭に付ける"
                    "文字列に改行は入れられません"
                )
            # 🔤 空でない行の先頭にだけ付け、空行は空のままに
            # する。改行は LF にそろえ、最後の改行は付けない
            # （split_lines と同じ分け方）。空の文字列はそのまま。
            lines = self._split_lines(text)
            result = "\n".join(
                prefix + entry if entry else entry
                for entry in lines
            )
            if len(result) > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: indent_lines の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            return result
        if name == "dedent_lines":
            return self._dedent_lines(text)
        if name == "number_lines":
            # 🔤 行の先頭に「1. 」のような番号を付ける。空行は
            # 番号だけ（末尾の空白は付けない）。改行は LF に
            # そろえ、最後の改行は付けない。空の文字列はそのまま。
            lines = self._split_lines(text)
            result = "\n".join(
                f"{index}. {entry}" if entry else f"{index}."
                for index, entry in enumerate(lines, start=1)
            )
            if len(result) > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: number_lines の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            return result
        if name in ("is_blank", "is_digits", "is_letters", "is_palindrome"):
            # 🔤 空白だけか、数字だけか、文字だけか、回文かの判定。
            # 数字は全角を含む十進数字、文字は仮名・漢字・
            # アルファベットなどの文字カテゴリで見る。空の文字列は
            # is_blank と is_palindrome だけ true で、数字だけ・
            # 文字だけとは言わない。回文は大小・空白も含めて
            # そのまま比べる。
            if name == "is_blank":
                return not text.strip()
            if name == "is_digits":
                return bool(text) and all(
                    unicodedata.category(char) == "Nd" for char in text
                )
            if name == "is_letters":
                return bool(text) and all(
                    unicodedata.category(char).startswith("L")
                    for char in text
                )
            return text == text[::-1]
        if name == "capitalize_text":
            # 🔤 先頭の 1 文字だけを大文字にし、残りは変えない
            # （空の文字列はそのまま）。
            return text[:1].upper() + text[1:]
        if name == "title_case":
            # 🔤 空白で区切られた単語ごとに、先頭を大文字・残りを
            # 小文字にする。区切りの空白はそのまま保つ。
            return "".join(
                part
                if part.isspace()
                else part[:1].upper() + part[1:].lower()
                for part in re.split(r"(\s+)", text)
            )
        if name == "swap_case":
            # 🔤 大文字と小文字を入れ替える。
            return text.swapcase()
        if name == "reverse_text":
            # 🔤 文字の並びを逆にする（文字単位。結合文字や
            # 絵文字のつながりは分けられることがある）。
            return text[::-1]
        if name == "collapse_spaces":
            # 🔤 空白（改行や全角空白を含む）の連続を半角空白
            # 1 つにそろえ、前後の空白は取り除く。
            return " ".join(text.split())
        if name == "truncate_text":
            length = self._require_integer(
                values[1], line, name, "文字数"
            )
            if length < 0:
                raise AslRuntimeError(
                    f"line {line}: truncate_text の文字数は "
                    "0 以上で書いてください"
                )
            if length > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: truncate_text の文字数は "
                    f"{_TEXT_RESULT_LIMIT} までです"
                )
            marker = "…"
            if len(values) == 3:
                marker = self._require_string(values[2], line, name)
            # 🔤 収まる場合はそのまま返し、超える場合だけ省略
            # 記号を含めて指定の文字数に切り詰める。
            if len(text) <= length:
                return text
            if length < len(marker):
                raise AslRuntimeError(
                    f"line {line}: truncate_text の文字数は省略記号の"
                    "長さ以上で書いてください"
                )
            return text[: length - len(marker)] + marker
        if name in ("ensure_prefix", "ensure_suffix"):
            part = self._require_string(values[1], line, name)
            # 🔤 先頭・末尾にその部分が無ければ付け、あれば
            # そのまま返す（remove_prefix / remove_suffix の逆）。
            # 空の部分は何もしない。
            if name == "ensure_prefix":
                result = text if text.startswith(part) else part + text
            else:
                result = text if text.endswith(part) else text + part
            if len(result) > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            return result
        if name in ("snake_case", "camel_case", "kebab_case"):
            # 🔤 空白・記号の区切りと、大文字で始まる単語の境目
            # （HTTPServer のような略語の終わりも含む）で分けた
            # 単語を、識別子の形式へそろえる。単語が無ければ
            # 空の文字列。
            words = self._case_words(text)
            if name == "snake_case":
                return "_".join(word.lower() for word in words)
            if name == "kebab_case":
                return "-".join(word.lower() for word in words)
            if not words:
                return ""
            return words[0].lower() + "".join(
                word[:1].upper() + word[1:].lower()
                for word in words[1:]
            )
        if name == "normalize_text":
            form = "NFC"
            if len(values) == 2:
                form = self._require_string(values[1], line, name)
                if form not in ("NFC", "NFD", "NFKC", "NFKD"):
                    raise AslRuntimeError(
                        f"line {line}: normalize_text の形式は "
                        '"NFC" / "NFD" / "NFKC" / "NFKD" '
                        "のどれかで書いてください"
                    )
            # 🔤 Unicode 正規化で、見た目が同じ文字列の内部の
            # 形をそろえる。省略時は NFC（合成形）。
            return unicodedata.normalize(form, text)
        if name == "strip_accents":
            # 🔤 分解してから結合記号（アクセントや濁点）だけを
            # 取り除き、合成形へ戻す。é は e に、が は か に
            # なる。
            decomposed = unicodedata.normalize("NFKD", text)
            return unicodedata.normalize(
                "NFC",
                "".join(
                    char
                    for char in decomposed
                    if unicodedata.category(char) != "Mn"
                ),
            )
        if name == "squeeze_chars":
            targets = None
            if len(values) == 2:
                targets = self._require_string(values[1], line, name)
                if not targets:
                    raise AslRuntimeError(
                        f"line {line}: squeeze_chars の対象文字は"
                        "空にできません"
                    )
            # 🔤 同じ文字の連続を 1 文字に圧縮する。対象文字を
            # 書いた場合は、その文字の連続だけを圧縮する。
            squeezed: list[str] = []
            for char in text:
                if (
                    squeezed
                    and squeezed[-1] == char
                    and (targets is None or char in targets)
                ):
                    continue
                squeezed.append(char)
            return "".join(squeezed)
        if name == "rotate_text":
            count = self._require_integer(
                values[1], line, name, "回す文字数"
            )
            # 🔤 先頭の文字を末尾へ回す（負の数は逆向き）。
            # 文字数以上の指定は一周した分を差し引く。
            if not text:
                return text
            shift = count % len(text)
            return text[shift:] + text[:shift]
        if name == "split_chunks":
            size = self._require_integer(
                values[1], line, name, "塊の文字数"
            )
            if size < 1:
                raise AslRuntimeError(
                    f"line {line}: split_chunks の塊の文字数は "
                    "1 以上で書いてください"
                )
            if size > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: split_chunks の塊の文字数は "
                    f"{_TEXT_RESULT_LIMIT} までです"
                )
            # 🔤 先頭から指定の文字数ずつの塊に分ける。最後の
            # 塊は短くなることがあり、空の文字列は空のリスト。
            return [
                text[start : start + size]
                for start in range(0, len(text), size)
            ]
        if name == "split_sentences":
            # 🔤 文末の記号（。！？.!?）で分けて、記号は文に
            # 残す。数字に挟まれたピリオド（小数点）は文の
            # 区切りにしない。文の前後の空白は取り除き、
            # 空の文字列・空白だけの文字列は空のリスト。
            sentences: list[str] = []
            start = 0
            for index, char in enumerate(text):
                if char not in "。！？.!?":
                    continue
                if (
                    char == "."
                    and 0 < index < len(text) - 1
                    and text[index - 1].isdigit()
                    and text[index + 1].isdigit()
                ):
                    continue
                # 🔤 「...」や「！？」のように文末の記号が続く
                # 場合は、最後の記号までを 1 つの文にする。
                if text[index + 1 : index + 2] in (
                    "。",
                    "！",
                    "？",
                    ".",
                    "!",
                    "?",
                ):
                    continue
                sentence = text[start : index + 1].strip()
                if sentence:
                    sentences.append(sentence)
                start = index + 1
            tail = text[start:].strip()
            if tail:
                sentences.append(tail)
            return sentences
        if name in ("partition_text", "rpartition_text"):
            separator = self._require_string(values[1], line, name)
            if not separator:
                raise AslRuntimeError(
                    f"line {line}: {name} の区切りは"
                    "空にできません"
                )
            # 🔤 区切りの最初（rpartition_text は最後）の場所で
            # [前, 区切り, 後ろ] の 3 つに分ける。区切りが
            # 無ければ、区切りと後ろ（前側の場合は前と区切り）
            # が空の文字列になる。
            if name == "partition_text":
                before, found, after = text.partition(separator)
            else:
                before, found, after = text.rpartition(separator)
            return [before, found, after]
        if name == "is_ascii":
            # 🔤 ASCII の文字だけか。空の文字列は true。
            return text.isascii()
        if name in ("pascal_case", "constant_case"):
            # 🔤 snake_case と同じ単語分けで、単語の先頭を大文字に
            # してつなぐ PascalCase と、大文字を下線でつなぐ
            # CONSTANT_CASE へそろえる。単語が無ければ空の文字列。
            words = self._case_words(text)
            if name == "constant_case":
                return "_".join(word.upper() for word in words)
            return "".join(
                word[:1].upper() + word[1:].lower() for word in words
            )
        if name == "sentence_case":
            # 🔤 前後の空白を取り除き、先頭の文字だけを大文字に、
            # 残りを小文字にそろえる。空の文字列はそのまま。
            stripped = text.strip()
            if not stripped:
                return ""
            return stripped[:1].upper() + stripped[1:].lower()
        if name == "initials":
            separator = ""
            if len(values) == 2:
                separator = self._require_string(values[1], line, name)
            # 🔤 split_words と同じ分け方の各単語の先頭の文字を
            # 大文字にして、区切り（省略時は無し）でつなぐ。
            # 単語が無ければ空の文字列。
            result = separator.join(
                word[:1].upper() for word in text.split()
            )
            if len(result) > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: initials の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            return result
        if name in (
            "first_word",
            "last_word",
            "longest_word",
            "shortest_word",
        ):
            # 🔤 split_words と同じ分け方で単語を取り出す。
            # 最長・最短の同点は先に現れた単語、単語が
            # 無ければ空の文字列。
            words = text.split()
            if not words:
                return ""
            if name == "first_word":
                return words[0]
            if name == "last_word":
                return words[-1]
            if name == "longest_word":
                return max(words, key=len)
            return min(words, key=len)
        if name == "char_counts":
            # 🔤 文字ごとの出現回数を、最初に現れた順の辞書で
            # 返す。空の文字列は空の辞書。
            counts: dict[str, int] = {}
            for char in text:
                counts[char] = counts.get(char, 0) + 1
            return counts
        if name == "most_common_char":
            # 🔤 最も多く現れる文字。同点は先に現れた文字で、
            # 空の文字列には対象が無いためエラー。
            if not text:
                raise AslRuntimeError(
                    f"line {line}: most_common_char は空の文字列には"
                    "使えません"
                )
            counts = {}
            for char in text:
                counts[char] = counts.get(char, 0) + 1
            return max(counts, key=lambda char: counts[char])
        if name == "edit_distance":
            other = self._require_string(values[1], line, name)
            # 🔤 1 文字の挿入・削除・置換を 1 手として、相手の
            # 文字列へ変える最少の手数（編集距離）。計算量が
            # 膨らみすぎないよう、長さの積に上限を置く。
            if len(text) * len(other) > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: edit_distance は長さの積が "
                    f"{_TEXT_RESULT_LIMIT} までの文字列に使えます"
                )
            previous = list(range(len(other) + 1))
            for index, char in enumerate(text, start=1):
                current = [index]
                for position, other_char in enumerate(other, start=1):
                    current.append(
                        min(
                            previous[position] + 1,
                            current[position - 1] + 1,
                            previous[position - 1]
                            + (char != other_char),
                        )
                    )
                previous = current
            return previous[-1]
        if name in ("contains_any", "contains_all"):
            parts = self._require_list(values[1], line, name)
            checked: list[str] = []
            for part in parts:
                if not isinstance(part, str) or not part:
                    raise AslRuntimeError(
                        f"line {line}: {name} の候補は空でない"
                        "文字列のリストで書いてください"
                    )
                checked.append(part)
            # 🔤 候補のどれか 1 つでも含むか（contains_any）、
            # 全部含むか（contains_all）。候補が空のリストなら
            # 前者は false、後者は true。
            if name == "contains_any":
                return any(part in text for part in checked)
            return all(part in text for part in checked)
        if name in ("dot_case", "train_case"):
            # 🔤 snake_case と同じ単語分けで、小文字を点でつなぐ
            # dot.case と、先頭を大文字にしてハイフンでつなぐ
            # Train-Case へそろえる。単語が無ければ空の文字列。
            words = self._case_words(text)
            if name == "dot_case":
                return ".".join(word.lower() for word in words)
            return "-".join(
                word[:1].upper() + word[1:].lower() for word in words
            )
        if name in ("reverse_words", "sort_words"):
            # 🔤 split_words と同じ分け方の単語を、逆順にして
            # 半角空白でつなぐか、文字コード順のリストで返す。
            # 単語が無ければ空の文字列・空のリスト。
            words = text.split()
            if name == "reverse_words":
                return " ".join(reversed(words))
            return sorted(words)
        if name == "nth_word":
            # 🔤 split_words と同じ分け方の n 番目（1 始まり）の
            # 単語。範囲外は黙って空にせず知らせる。
            number = self._require_integer(
                values[1], line, name, "何番目か"
            )
            words = text.split()
            if not 1 <= number <= len(words):
                raise AslRuntimeError(
                    f"line {line}: nth_word の何番目かは "
                    f"1 から {len(words)} までで書いてください"
                )
            return words[number - 1]
        if name in ("first_line", "last_line"):
            # 🔤 split_lines と同じ分け方の最初・最後の行。
            # 行が無ければ空の文字列。
            lines = self._split_lines(text)
            if not lines:
                return ""
            return lines[0] if name == "first_line" else lines[-1]
        if name in ("word_counts", "most_common_word"):
            # 🔤 単語ごとの出現回数を最初に現れた順の辞書で
            # 返す。最も多い単語の同点は先に現れた単語で、
            # 単語が無ければ対象が無いためエラー。
            counts: dict[str, int] = {}
            for word in text.split():
                counts[word] = counts.get(word, 0) + 1
            if name == "word_counts":
                return counts
            if not counts:
                raise AslRuntimeError(
                    f"line {line}: most_common_word は単語の無い"
                    "文字列には使えません"
                )
            return max(counts, key=lambda word: counts[word])
        if name == "least_common_char":
            # 🔤 最も少なく現れる文字。同点は先に現れた文字で、
            # 空の文字列には対象が無いためエラー。
            if not text:
                raise AslRuntimeError(
                    f"line {line}: least_common_char は空の文字列には"
                    "使えません"
                )
            counts = {}
            for char in text:
                counts[char] = counts.get(char, 0) + 1
            return min(counts, key=lambda char: counts[char])
        if name == "average_word_length":
            # 🔤 split_words と同じ分け方の単語の文字数の平均。
            # 単語が無ければ平均は求められないためエラー。
            words = text.split()
            if not words:
                raise AslRuntimeError(
                    f"line {line}: average_word_length は単語の無い"
                    "文字列には使えません"
                )
            return sum(len(word) for word in words) / len(words)
        if name == "is_anagram":
            # 🔤 文字の並び替えだけで相手になるか。大文字小文字と
            # 空白もそのまま比べる（どちらも空なら true）。
            other = self._require_string(values[1], line, name)
            return sorted(text) == sorted(other)
        if name == "hamming_distance":
            # 🔤 同じ文字数同士で、違う文字になっている位置の数。
            # 文字数が違う場合は比べられないためエラー。
            other = self._require_string(values[1], line, name)
            if len(text) != len(other):
                raise AslRuntimeError(
                    f"line {line}: hamming_distance は同じ文字数の"
                    "文字列同士で書いてください"
                )
            return sum(
                1 for char, other_char in zip(text, other)
                if char != other_char
            )
        if name in ("starts_with_any", "ends_with_any"):
            parts = self._require_list(values[1], line, name)
            checked: list[str] = []
            for part in parts:
                if not isinstance(part, str) or not part:
                    raise AslRuntimeError(
                        f"line {line}: {name} の候補は空でない"
                        "文字列のリストで書いてください"
                    )
                checked.append(part)
            # 🔤 候補のどれかで始まるか・終わるか。候補が空の
            # リストなら false（contains_any と同じ流儀）。
            if name == "starts_with_any":
                return any(text.startswith(part) for part in checked)
            return any(text.endswith(part) for part in checked)
        if name in ("first_unique_char", "last_unique_char"):
            # 🔤 1 回だけ現れる文字の最初・最後のもの。大文字
            # 小文字と空白もそのまま数え、無ければ空の文字列。
            counts: dict[str, int] = {}
            for char in text:
                counts[char] = counts.get(char, 0) + 1
            unique = [char for char in text if counts[char] == 1]
            if not unique:
                return ""
            return unique[0] if name == "first_unique_char" else unique[-1]
        if name == "alternating_case":
            # 🔤 文字だけを小文字・大文字の順に交互にそろえる。
            # 文字でないものはそのまま残し、順番も進めない。
            result: list[str] = []
            upper_next = False
            for char in text:
                if char.isalpha():
                    result.append(
                        char.upper() if upper_next else char.lower()
                    )
                    upper_next = not upper_next
                else:
                    result.append(char)
            return "".join(result)
        if name in ("rot13_text", "caesar_shift"):
            # 🔤 ASCII のアルファベットだけをずらす。大文字小文字
            # は保ち、それ以外はそのまま。ずらす数は 26 で割った
            # 余りで考え、負の数や大きな数も受け付ける。
            shift = 13
            if name == "caesar_shift":
                shift = self._require_integer(
                    values[1], line, name, "ずらす数"
                ) % 26
            result = []
            for char in text:
                if "a" <= char <= "z":
                    result.append(
                        chr((ord(char) - ord("a") + shift) % 26 + ord("a"))
                    )
                elif "A" <= char <= "Z":
                    result.append(
                        chr((ord(char) - ord("A") + shift) % 26 + ord("A"))
                    )
                else:
                    result.append(char)
            return "".join(result)
        if name == "mask_text":
            # 🔤 先頭と末尾の指定した文字数（省略時は 1 文字）を
            # 残し、間を同じ文字数の * で伏せる。残す分で全体が
            # 覆われてしまう短さなら、全部を伏せる。
            keep = 1
            if len(values) == 2:
                keep = self._require_integer(
                    values[1], line, name, "残す文字数"
                )
                if keep < 0:
                    raise AslRuntimeError(
                        f"line {line}: mask_text の残す文字数は "
                        "0 以上で書いてください"
                    )
            if len(text) <= keep * 2:
                return "*" * len(text)
            if keep == 0:
                return "*" * len(text)
            return (
                text[:keep]
                + "*" * (len(text) - keep * 2)
                + text[-keep:]
            )
        if name in ("remove_empty_lines", "sort_lines", "unique_lines"):
            # 🔤 split_lines と同じ分け方の行を整理して、改行で
            # つなぎ直す。空行は空白だけの行も含めて取り除き、
            # 並び替えは文字コード順、重複の除去は最初に現れた
            # 行を残す。行が無ければ空の文字列。
            lines = self._split_lines(text)
            if name == "remove_empty_lines":
                lines = [row for row in lines if row.strip()]
            elif name == "sort_lines":
                lines = sorted(lines)
            else:
                seen: set[str] = set()
                kept: list[str] = []
                for row in lines:
                    if row not in seen:
                        seen.add(row)
                        kept.append(row)
                lines = kept
            return "\n".join(lines)
        if name == "is_pangram":
            # 🔤 ASCII のアルファベット 26 文字が全部現れるか。
            # 大文字小文字は区別しない。
            letters = {
                char.lower()
                for char in text
                if "a" <= char.lower() <= "z" and char.isascii()
            }
            return len(letters) == 26
        if name == "is_isogram":
            # 🔤 文字が 1 つも重なっていないか。大文字小文字は
            # 区別せず、文字でないものは数えない。文字が無ければ
            # 重なりも無いものとして true。
            letters = [
                char.lower() for char in text if char.isalpha()
            ]
            return len(letters) == len(set(letters))
        if name in (
            "find_any",
            "find_last_any",
            "count_any",
            "replace_any",
            "remove_any",
            "split_any",
        ):
            candidates = self._require_candidates(
                values[1], line, name
            )
            # 🔤 候補は重複を取り除き、左から重ならないように
            # 探す。同じ位置では一番長い候補を優先する。
            # 候補が空のリストなら、見つからず・0 回で、
            # 置き換えと取り除きはそのまま、分割は全体が
            # 1 つの要素になる。
            matches = self._find_any_matches(text, candidates)
            if name == "find_any":
                return matches[0][0] if matches else -1
            if name == "find_last_any":
                # 🔤 最後の出現は開始位置が一番後ろのもの。
                # 重なる出現も開始位置の候補にする。
                positions = [
                    index
                    for index in range(len(text))
                    if any(
                        text.startswith(candidate, index)
                        for candidate in candidates
                    )
                ]
                return positions[-1] if positions else -1
            if name == "count_any":
                return len(matches)
            if name == "split_any":
                # 🔤 区切りの前後に空の要素ができてもそのまま
                # 残す（split と同じ流儀）。
                parts: list[str] = []
                start = 0
                for index, candidate in matches:
                    parts.append(text[start:index])
                    start = index + len(candidate)
                parts.append(text[start:])
                return parts
            replacement = ""
            if name == "replace_any":
                replacement = self._require_string(
                    values[2], line, name
                )
            result_parts: list[str] = []
            result_length = 0
            start = 0
            for index, candidate in matches:
                result_parts.append(text[start:index])
                result_parts.append(replacement)
                result_length += index - start + len(replacement)
                start = index + len(candidate)
            result_parts.append(text[start:])
            result_length += len(text) - start
            if result_length > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            return "".join(result_parts)
        if name in (
            "trim_chars",
            "trim_left_chars",
            "trim_right_chars",
        ):
            chars = self._require_string(values[1], line, name)
            # 🔤 指定した文字のどれかである間だけ、先頭・末尾
            # から取り除く。空の文字列なら何も取り除かない。
            if not chars:
                return text
            if name == "trim_chars":
                return text.strip(chars)
            if name == "trim_left_chars":
                return text.lstrip(chars)
            return text.rstrip(chars)
        if name in (
            "hiragana_to_katakana",
            "katakana_to_hiragana",
        ):
            # 🔤 ひらがなとカタカナの対応する文字だけを変換
            # し、長音符・漢字・英字などはそのまま残す。
            result = []
            for char in text:
                code = ord(char)
                if name == "hiragana_to_katakana" and (
                    0x3041 <= code <= 0x3096
                    or 0x309D <= code <= 0x309F
                ):
                    result.append(chr(code + 0x60))
                elif name == "katakana_to_hiragana" and (
                    0x30A1 <= code <= 0x30FA
                    or 0x30FD <= code <= 0x30FF
                ):
                    result.append(chr(code - 0x60))
                else:
                    result.append(char)
            return "".join(result)
        if name in ("is_hiragana", "is_katakana"):
            # 🔤 全ての文字がひらがな・カタカナだけか。長音符
            # と中黒はどちらの文字でもないものとして扱い、
            # 空の文字列は false（is_digits などと同じ流儀）。
            if not text:
                return False
            if name == "is_hiragana":
                return all(
                    0x3041 <= ord(char) <= 0x3096
                    or 0x309D <= ord(char) <= 0x309F
                    for char in text
                )
            return all(
                0x30A1 <= ord(char) <= 0x30FA
                or 0x30FD <= ord(char) <= 0x30FF
                for char in text
            )
        if name in (
            "take_words",
            "drop_words",
            "take_lines",
            "drop_lines",
        ):
            # 🔤 split_words / split_lines と同じ分け方で先頭
            # から取り出す・取り除く。単語は半角空白、行は
            # 改行でつなぎ直す。個数は 0 以上で、ある分より
            # 多く指定したらある分だけを返す（take / drop と
            # 同じ流儀）。
            label = (
                "単語数"
                if name in ("take_words", "drop_words")
                else "行数"
            )
            count = self._require_integer(
                values[1], line, name, label
            )
            if count < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の{label}は "
                    "0 以上で書いてください"
                )
            if name in ("take_words", "drop_words"):
                words = text.split()
                if name == "take_words":
                    return " ".join(words[:count])
                return " ".join(words[count:])
            lines = self._split_lines(text)
            if name == "take_lines":
                return "\n".join(lines[:count])
            return "\n".join(lines[count:])
        if name == "reverse_lines":
            # 🔤 split_lines と同じ分け方の行を逆順にして、
            # 改行でつなぎ直す。行が無ければ空の文字列。
            return "\n".join(reversed(self._split_lines(text)))
        if name == "sort_chars":
            # 🔤 文字を文字コード順に並び替える。空の文字列は
            # そのまま。
            return "".join(sorted(text))
        if name in ("unique_words", "unique_chars"):
            # 🔤 重複を取り除き、最初に現れた順のまま返す。
            # 単語はリスト、文字は文字列。単語の分け方は
            # split_words と同じで、大文字小文字は区別する。
            if name == "unique_words":
                seen_words: set[str] = set()
                kept_words: list[str] = []
                for word in text.split():
                    if word not in seen_words:
                        seen_words.add(word)
                        kept_words.append(word)
                return kept_words
            seen_chars: set[str] = set()
            kept_chars: list[str] = []
            for char in text:
                if char not in seen_chars:
                    seen_chars.add(char)
                    kept_chars.append(char)
            return "".join(kept_chars)
        if name in ("longest_line", "shortest_line"):
            # 🔤 split_lines と同じ分け方の最長・最短の行。
            # 同点は先に現れた行、行が無ければ空の文字列
            # （longest_word / shortest_word と同じ流儀）。
            lines = self._split_lines(text)
            if not lines:
                return ""
            if name == "longest_line":
                return max(lines, key=len)
            return min(lines, key=len)
        if name == "line_lengths":
            # 🔤 split_lines と同じ分け方の各行の文字数。
            # 行が無ければ空のリスト。
            return [
                len(row) for row in self._split_lines(text)
            ]
        if name == "word_lengths":
            # 🔤 split_words と同じ分け方の各単語の文字数。
            # 単語が無ければ空のリスト。
            return [len(word) for word in text.split()]
        if name == "count_unique_words":
            # 🔤 split_words と同じ分け方の単語の種類数。
            # 大文字小文字は区別し、単語が無ければ 0。
            return len(set(text.split()))
        if name in ("center_chars", "center_words"):
            # 🔤 center_elements と同じ流儀で、奇数個なら
            # 真ん中の 1 つ、偶数個なら真ん中の 2 つを返す。
            # 文字は文字列、単語はリスト。空なら取り出せない。
            if name == "center_chars":
                if not text:
                    raise AslRuntimeError(
                        f"line {line}: 空の文字列のcenter_charsは"
                        "取り出せません"
                    )
                middle = len(text) // 2
                if len(text) % 2:
                    return text[middle : middle + 1]
                return text[middle - 1 : middle + 1]
            words = text.split()
            if not words:
                raise AslRuntimeError(
                    f"line {line}: 単語の無い文字列のcenter_wordsは"
                    "取り出せません"
                )
            middle = len(words) // 2
            if len(words) % 2:
                return words[middle : middle + 1]
            return words[middle - 1 : middle + 1]
        if name in ("every_nth_word", "every_nth_char"):
            # 🔤 every_nth と同じ流儀で、先頭から間隔ごとに
            # 取り出す。間隔は 1 以上。単語は半角空白でつなぐ。
            step = self._require_integer(
                values[1], line, name, "間隔"
            )
            if step < 1:
                raise AslRuntimeError(
                    f"line {line}: {name} の間隔は "
                    "1 以上で書いてください"
                )
            if name == "every_nth_word":
                return " ".join(text.split()[::step])
            return text[::step]
        if name in (
            "words_at_least_length",
            "words_at_most_length",
        ):
            # 🔤 split_words と同じ分け方の単語から、長さが
            # 指定以上・以下のものだけを元の順のリストで返す。
            # 長さは 0 以上で、同じ長さの単語も含める。
            length = self._require_integer(
                values[1], line, name, "長さ"
            )
            if length < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の長さは "
                    "0 以上で書いてください"
                )
            if name == "words_at_least_length":
                return [
                    word
                    for word in text.split()
                    if len(word) >= length
                ]
            return [
                word
                for word in text.split()
                if len(word) <= length
            ]
        if name == "reverse_range_chars":
            # 🔤 reverse_range と同じ流儀で、開始位置から
            # 終了位置の手前までの文字だけを逆順にする。
            # 位置は 0 始まりで、空の範囲は写しになる。
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(
                values[2], line, name, "終了位置"
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: reverse_range_chars の"
                    "開始位置は 0 以上で書いてください"
                )
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: reverse_range_chars の"
                    "開始位置は終了位置以下で書いてください"
                )
            if end > len(text):
                raise AslRuntimeError(
                    f"line {line}: reverse_range_chars の"
                    f"終了位置 {end} は範囲外です"
                    f"（文字は {len(text)} 個です）"
                )
            return (
                text[:start]
                + text[start:end][::-1]
                + text[end:]
            )
        if name == "reverse_each_word":
            # 🔤 split_words と同じ分け方の単語ごとに文字を
            # 逆順にして、半角空白でつなぐ。単語の並びは
            # 変えず、単語が無ければ空の文字列。
            return " ".join(
                word[::-1] for word in text.split()
            )
        if name == "sort_words_by_length":
            # 🔤 sort_words と同じくリストで返し、長さの
            # 短い順に並び替える。同じ長さは元の順のまま。
            return sorted(text.split(), key=len)
        if name == "wrap_words":
            # 🔤 wrap_values の単語版で、各単語の前後に
            # 文字列を付けて半角空白でつなぐ。付ける文字列は
            # 空でもよく、単語が無ければ空の文字列。
            prefix = self._require_string(values[1], line, name)
            suffix = self._require_string(values[2], line, name)
            words = text.split()
            result_length = sum(
                len(prefix) + len(word) + len(suffix)
                for word in words
            ) + max(len(words) - 1, 0)
            if result_length > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: wrap_words の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            return " ".join(
                prefix + word + suffix for word in words
            )
        if name in ("count_vowels", "count_consonants"):
            # 🔤 英字の母音（a e i o u、大文字も同じ）と
            # 子音（母音以外の英字）の件数。y は子音として
            # 数え、英字以外は数えない。
            vowels = set("aeiouAEIOU")
            if name == "count_vowels":
                return sum(
                    1 for char in text if char in vowels
                )
            return sum(
                1
                for char in text
                if char.isascii()
                and char.isalpha()
                and char not in vowels
            )
        if name == "is_all_same_char":
            # 🔤 全ての文字が同じか。1 文字は true、空の
            # 文字列は false（is_digits などと同じ流儀）。
            return bool(text) and len(set(text)) == 1
        if name in ("first_half_chars", "second_half_chars"):
            # 🔤 first_half と同じ流儀で、奇数個では真ん中の
            # 文字を前半に入れる。空の文字列はどちらも空。
            middle = (len(text) + 1) // 2
            if name == "first_half_chars":
                return text[:middle]
            return text[middle:]
        if name in ("even_index_chars", "odd_index_chars"):
            # 🔤 位置は 0 始まり。偶数位置は先頭の文字から、
            # 奇数位置は 2 番目の文字から 1 つおきに取る。
            start = 0 if name == "even_index_chars" else 1
            return text[start::2]
        if name in ("even_index_words", "odd_index_words"):
            # 🔤 split_words と同じ分け方の単語を、位置が
            # 偶数・奇数のものだけ元の順のリストで返す。
            start = 0 if name == "even_index_words" else 1
            return text.split()[start::2]
        if name in (
            "remove_shortest_word",
            "remove_longest_word",
        ):
            # 🔤 最も短い・長い単語を 1 個だけ取り除き、
            # 残りを半角空白でつなぐ。同じ長さが複数ある
            # 場合は最初に現れたものを取る。
            words = text.split()
            if not words:
                raise AslRuntimeError(
                    f"line {line}: 単語の無い文字列には {name} "
                    "できる単語がありません"
                )
            if name == "remove_shortest_word":
                index = min(
                    range(len(words)),
                    key=lambda i: len(words[i]),
                )
            else:
                index = max(
                    range(len(words)),
                    key=lambda i: len(words[i]),
                )
            return " ".join(
                words[:index] + words[index + 1 :]
            )
        if name in ("sort_range_chars", "rotate_range_chars"):
            # 🔤 終了位置の文字は範囲に含めない
            # （reverse_range_chars と同じ流儀）。
            # 空の範囲は写し。
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(
                values[2], line, name, "終了位置"
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の開始位置は "
                    "0 以上で書いてください"
                )
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: {name} の開始位置は"
                    "終了位置以下で書いてください"
                )
            if end > len(text):
                raise AslRuntimeError(
                    f"line {line}: {name} の終了位置 {end} は"
                    f"範囲外です（文字は {len(text)} 個です）"
                )
            segment = text[start:end]
            if name == "sort_range_chars":
                # 🔤 範囲の中だけを文字コード順に並び替える
                # （sort_chars と同じ順）。
                segment = "".join(sorted(segment))
            else:
                # 🔤 正の数だけ左へ、負の数だけ右へ回す。
                # 範囲の長さで割った余りだけずらす。
                shift = self._require_integer(
                    values[3], line, name, "ずらす数"
                )
                if segment:
                    shift %= len(segment)
                    segment = segment[shift:] + segment[:shift]
            return text[:start] + segment + text[end:]
        if name in (
            "words_between_lengths",
            "count_words_between",
        ):
            # 🔤 長さが下限から上限まで（両端を含む）の単語と
            # その件数。下限・上限は 0 以上で、下限は上限
            # 以下。並びは元の順のまま。
            low = self._require_integer(
                values[1], line, name, "下限"
            )
            high = self._require_integer(
                values[2], line, name, "上限"
            )
            if low < 0 or high < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の下限と上限は "
                    "0 以上で書いてください"
                )
            if low > high:
                raise AslRuntimeError(
                    f"line {line}: {name} の下限は"
                    "上限以下で書いてください"
                )
            words = [
                word
                for word in text.split()
                if low <= len(word) <= high
            ]
            if name == "words_between_lengths":
                return words
            return len(words)
        if name == "count_distinct_chars":
            # 🔤 文字の種類数（count_unique_words の文字版）。
            # 大文字小文字は区別し、空の文字列は 0。
            return len(set(text))
        if name == "is_alphanumeric":
            # 🔤 文字（仮名・漢字・アルファベットなど）と十進
            # 数字だけか。空の文字列は false（is_digits /
            # is_letters と同じ流儀）。
            return bool(text) and all(
                unicodedata.category(char).startswith("L")
                or unicodedata.category(char) == "Nd"
                for char in text
            )
        # 🔤 split は区切りで分けてリストにする。空の区切りは弾く。
        separator = self._require_string(values[1], line, name)
        if not separator:
            raise AslRuntimeError(
                f"line {line}: split の区切りは空にできません"
            )
        return text.split(separator)

    # 📌 文字列の整形（Phase 19）
    def _format_builtin(self, values: list[object], line: int) -> object:
        # 🧾 format(書式, 値...) は書式文字列の {} に値を順番に
        # 埋め込む。{0} のように位置を指定すれば、並び替えや
        # 同じ値の繰り返しもできる（{} と {0} の混在は誤り）。
        # {{ と }} は波括弧そのもの。値が足りない・余る、波括弧
        # が閉じていないなどの誤りは行番号付き日本語エラー。
        template = values[0]
        if not isinstance(template, str):
            raise AslRuntimeError(
                f"line {line}: format の書式は文字列で書いてください"
            )
        arguments = values[1:]
        result: list[str] = []
        used: set[int] = set()
        mode: str | None = None
        auto_index = 0
        position = 0
        while position < len(template):
            char = template[position]
            if char == "{":
                if template[position + 1 : position + 2] == "{":
                    result.append("{")
                    position += 2
                    continue
                end = template.find("}", position + 1)
                if end == -1:
                    raise AslRuntimeError(
                        f"line {line}: format の波括弧が"
                        "閉じていません"
                    )
                content = template[position + 1 : end]
                index_text, _, spec = content.partition(":")
                if index_text == "":
                    if mode == "explicit":
                        raise AslRuntimeError(
                            f"line {line}: format では {{}} と"
                            "{{0}} のような位置指定を混ぜられません"
                        )
                    mode = "auto"
                    index = auto_index
                    auto_index += 1
                elif index_text.isascii() and index_text.isdigit():
                    if mode == "auto":
                        raise AslRuntimeError(
                            f"line {line}: format では {{}} と"
                            "{{0}} のような位置指定を混ぜられません"
                        )
                    mode = "explicit"
                    index = (
                        int(index_text) if len(index_text) <= 9 else -1
                    )
                else:
                    raise AslRuntimeError(
                        f"line {line}: format の波括弧の中は"
                        "空か、0 から始まる位置の数で書いてください"
                    )
                if index < 0 or index >= len(arguments):
                    raise AslRuntimeError(
                        f"line {line}: format に渡した値が"
                        "足りません"
                    )
                used.add(index)
                result.append(
                    self._format_value(arguments[index], spec, line)
                )
                position = end + 1
            elif char == "}":
                if template[position + 1 : position + 2] == "}":
                    result.append("}")
                    position += 2
                    continue
                raise AslRuntimeError(
                    f"line {line}: format の波括弧が"
                    "対応していません（}} は }} と書きます）"
                )
            else:
                result.append(char)
                position += 1
        if len(used) != len(arguments):
            raise AslRuntimeError(
                f"line {line}: format に渡した値が "
                f"{len(arguments) - len(used)} 個余っています"
            )
        return "".join(result)

    def _format_value(self, value: object, spec: str, line: int) -> str:
        # 🧾 書式指定 1 つ分を値に適用する。種類は f（小数）・
        # %（百分率）・d（整数）・s（文字列）で、省略した場合は
        # 表示形式そのまま。小数と百分率は小数点以下の桁数を
        # 省略すると 2 桁で、丸めは round と同じ四捨五入
        # （0 から離れる向き）にする。幅は文字数で数える。
        match = _FORMAT_SPEC.fullmatch(spec)
        if match is None or match.group(1) in ("{", "}"):
            raise AslRuntimeError(
                f"line {line}: format の書式指定 ':{spec}' が"
                "正しくありません"
            )
        fill, align, sign, zero, width_text, group, prec_text, kind = (
            match.groups()
        )
        width = (
            int(width_text) if width_text and len(width_text) <= 4 else None
        )
        if width_text and (
            len(width_text) > 4 or width > _FORMAT_WIDTH_LIMIT
        ):
            raise AslRuntimeError(
                f"line {line}: format の幅は "
                f"{_FORMAT_WIDTH_LIMIT} までです"
            )
        precision = (
            int(prec_text)
            if prec_text is not None and len(prec_text) <= 3
            else None
        )
        if prec_text is not None and (
            len(prec_text) > 3 or precision > _FORMAT_PRECISION_LIMIT
        ):
            raise AslRuntimeError(
                f"line {line}: format の小数点以下の桁数は "
                f"{_FORMAT_PRECISION_LIMIT} までです"
            )
        if zero and (fill is not None or align is not None):
            raise AslRuntimeError(
                f"line {line}: format の 0 埋めは寄せ方や"
                "埋める文字と同時には書けません"
            )
        numeric = _is_number(value)
        if kind in ("f", "%", "d") and not numeric:
            raise AslRuntimeError(
                f"line {line}: format の :{kind} は"
                "数値にだけ使えます"
            )
        if kind == "d" and precision is not None:
            raise AslRuntimeError(
                f"line {line}: format の :d に小数点以下の"
                "桁数は書けません"
            )
        if kind == "s" and (sign or zero or group):
            raise AslRuntimeError(
                f"line {line}: format の符号・0 埋め・桁区切りは"
                "数値にだけ使えます"
            )
        if not numeric and (sign or zero or group):
            raise AslRuntimeError(
                f"line {line}: format の符号・0 埋め・桁区切りは"
                "数値にだけ使えます"
            )
        if numeric and kind in (None, "s") and precision is not None:
            raise AslRuntimeError(
                f"line {line}: format で数値の小数点以下の"
                "桁数を決めるときは :.2f のように f か % を"
                "付けてください"
            )
        if (
            numeric
            and (sign or zero or group or kind in ("f", "%", "d"))
            and not math.isfinite(value)
        ):
            raise AslRuntimeError(
                f"line {line}: format で整形できるのは"
                "有限の数値だけです"
            )

        sign_text = ""
        if numeric and kind != "s":
            negative = value < 0 or math.copysign(1.0, value) < 0
            if negative:
                sign_text = "-"
            elif sign == "+":
                sign_text = "+"
            elif sign == " ":
                sign_text = " "
            magnitude = abs(value)
            if kind in ("f", "%"):
                digits = 2 if precision is None else precision
                decimal = (
                    Decimal(str(magnitude))
                    if isinstance(magnitude, float)
                    else Decimal(magnitude)
                )
                with localcontext() as context:
                    context.prec = max(
                        50,
                        len(decimal.as_tuple().digits) + digits + 10,
                        decimal.adjusted() + digits + 10,
                    )
                    if kind == "%":
                        decimal *= 100
                    quantized = decimal.quantize(
                        Decimal(1).scaleb(-digits),
                        rounding=ROUND_HALF_UP,
                    )
                core = format(quantized, "f")
            elif kind == "d":
                if isinstance(magnitude, float) and not (
                    magnitude.is_integer()
                ):
                    raise AslRuntimeError(
                        f"line {line}: format の :d は整数の"
                        "値にだけ使えます"
                    )
                core = str(int(magnitude))
            elif group and isinstance(magnitude, float):
                # 🧾 大きな小数は 1e+20 のような表示になるため、
                # 桁区切りを付けるときは通常の数字の並びにする。
                core = format(Decimal(str(magnitude)), "f")
            else:
                core = self._display(magnitude)
            if group:
                integer_part, dot, fraction_part = core.partition(".")
                grouped = f"{int(integer_part):,}"
                core = grouped + dot + fraction_part
            if kind == "%":
                core += "%"
        else:
            core = self._display(value)
            if precision is not None:
                # 🧾 文字列（と表示形式）は桁数で切り詰める。
                core = core[:precision]

        if width is None or width <= len(sign_text) + len(core):
            return sign_text + core
        padding = width - len(sign_text) - len(core)
        if zero:
            # 🧾 0 埋めは符号の後ろ、数字の前に 0 を並べる。
            return sign_text + "0" * padding + core
        fill_char = fill if fill is not None else " "
        effective_align = align
        if effective_align is None:
            effective_align = ">" if numeric and kind != "s" else "<"
        if effective_align == "<":
            return sign_text + core + fill_char * padding
        if effective_align == ">":
            return fill_char * padding + sign_text + core
        left = padding // 2
        return (
            fill_char * left
            + sign_text
            + core
            + fill_char * (padding - left)
        )

    # 📌 型の確認（Phase 18）
    def _type_builtin(self, name: str, value: object) -> object:
        # 🔍 type_of は型名を日本語の文字列で返す（数値・文字列・
        # 真偽値・リスト・辞書の 5 種）。判定は真偽値で返す。
        # 数値は整数と小数を区別しない型のままなので、type_of は
        # どちらも「数値」。is_integer / is_decimal は値の形だけを
        # 見て、2.0 は整数、2.5 は小数として扱う。真偽値は数値
        # ではないので、is_number / is_integer / is_decimal は
        # すべて false になる。
        if name == "type_of":
            if isinstance(value, bool):
                return "真偽値"
            if _is_number(value):
                return "数値"
            if isinstance(value, str):
                return "文字列"
            if isinstance(value, list):
                return "リスト"
            return "辞書"
        if name == "is_number":
            return _is_number(value)
        if name == "is_text":
            return isinstance(value, str)
        if name == "is_boolean":
            return isinstance(value, bool)
        if name == "is_list":
            return isinstance(value, list)
        if name == "is_dict":
            return isinstance(value, dict)
        if not _is_number(value) or not math.isfinite(value):
            return False
        integral = isinstance(value, int) or value.is_integer()
        return integral if name == "is_integer" else not integral

    # 📌 時間待ち（Phase 17）
    def _wait_builtin(self, value: object, line: int) -> object:
        # ⏳ 指定した秒数だけ待って、待った秒数をそのまま返す
        # （文としても式としても使える）。0 秒は待たずに進む。
        # 負の数・上限（3600 秒）超え・数値でない値は行番号付き
        # 日本語エラーで、try / rescue で受け止められる。
        # 待っている間の Ctrl-C は中断としてそのまま外へ出す。
        if not _is_number(value) or not math.isfinite(value):
            raise AslRuntimeError(
                f"line {line}: wait の秒数は数値で書いてください"
            )
        if value < 0:
            raise AslRuntimeError(
                f"line {line}: wait の秒数は 0 以上で書いてください"
            )
        if value > _WAIT_LIMIT:
            raise AslRuntimeError(
                f"line {line}: wait で待てるのは {_WAIT_LIMIT} 秒"
                "（1 時間）までです"
            )
        self._sleeper(float(value))
        return value

    # 📌 環境変数の読み取り（Phase 16）
    def _env_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🌡️ 名前を指定して値を文字列で受け取る。書き換えは
        # しない（読み取り専用）。無いときは、env は空の文字列
        # （2 つ目の引数があればその既定値）を返し、has_env は
        # false を返す。空の文字列が設定されている場合は「ある」
        # として扱い、既定値は使わない。
        var_name = self._require_string(values[0], line, name)
        if not var_name or "=" in var_name or "\x00" in var_name:
            raise AslRuntimeError(
                f"line {line}: {name} の名前は空でない文字列で"
                "書いてください（= は含められません）"
            )
        source = os.environ if self._environ is None else self._environ
        if name == "has_env":
            return var_name in source
        default = ""
        if len(values) == 2:
            default = self._require_string(values[1], line, name)
        return source.get(var_name, default)

    # 📌 並び替えの指定（Phase 20）
    def _sort_builtin(
        self,
        name: str,
        target: list[object],
        values: list[object],
        line: int,
    ) -> list[object]:
        # 🧺 sort は要素そのもの、sort_by は辞書のキーの値を
        # 比べて並び替える。向きは省略・"asc" で小さい順、
        # "desc" で大きい順。元のリストは変えず、同じ値の
        # 並びは元の順のまま（降順でも安定した並び替え）。
        if name == "sort":
            direction = values[1] if len(values) == 2 else "asc"
            keys = list(target)
            subject = "sort できるのは数値だけか文字列だけのリストです"
        else:
            key = values[1]
            if not isinstance(key, str):
                raise AslRuntimeError(
                    f"line {line}: sort_by のキーは文字列で"
                    "書いてください"
                )
            direction = values[2] if len(values) == 3 else "asc"
            keys = []
            for item in target:
                if not isinstance(item, dict):
                    raise AslRuntimeError(
                        f"line {line}: sort_by できるのは"
                        "辞書だけのリストです"
                    )
                if key not in item:
                    raise AslRuntimeError(
                        f"line {line}: キー '{key}' は辞書にありません"
                    )
                keys.append(item[key])
            subject = (
                "sort_by できるのは、キーの値が数値だけか"
                "文字列だけの辞書のリストです"
            )
        if direction not in ("asc", "desc"):
            raise AslRuntimeError(
                f'line {line}: {name} の向きは "asc" か "desc" で'
                "書いてください"
            )
        if not (
            all(_is_number(item) for item in keys)
            or all(isinstance(item, str) for item in keys)
        ):
            raise AslRuntimeError(f"line {line}: {subject}")
        # 🧺 文字列は文字コード順（辞書式）。降順は reverse で
        # 並び替えるため、同じ値同士は元の順のまま残る
        # （reverse(list) でひっくり返すのとは違う）。
        order = sorted(
            range(len(target)),
            key=lambda index: keys[index],
            reverse=direction == "desc",
        )
        return [target[index] for index in order]

    # 📌 重複除去と集合演算（Phase 21）
    def _set_builtin(
        self,
        name: str,
        target: list[object],
        values: list[object],
        line: int,
    ) -> list[object]:
        # 🧺 比べ方は == と同じ（入れ子は中身で比べ、1 と 1.0 は
        # 同じ、1 と true は別）。並びは最初に現れた順を保ち、
        # 元のリストは変えず新しいリストを返す。中身は元の
        # 要素そのもの（参照で受け渡す既存の流儀）。
        if name == "unique":
            return self._unique_items(target)
        other = self._require_list(values[1], line, name)
        if name == "union":
            # 🧺 左の要素を先に、右にだけある要素を後ろに並べる。
            return self._unique_items([*target, *other])
        if name == "intersection":
            return self._unique_items(
                [
                    item
                    for item in target
                    if self._contains_equal(other, item)
                ]
            )
        if name == "difference":
            return self._unique_items(
                [
                    item
                    for item in target
                    if not self._contains_equal(other, item)
                ]
            )
        # 🧺 symmetric_difference は、どちらか一方にだけある
        # 要素を、左だけのものから右だけのものの順に並べる。
        return [
            *self._unique_items(
                [
                    item
                    for item in target
                    if not self._contains_equal(other, item)
                ]
            ),
            *self._unique_items(
                [
                    item
                    for item in other
                    if not self._contains_equal(target, item)
                ]
            ),
        ]

    # 📌 集計（グループ化・数え上げ）（Phase 22）
    def _aggregate_builtin(
        self,
        name: str,
        target: list[object],
        values: list[object],
        line: int,
    ) -> list[object]:
        # 🧺 tally は値ごとの件数、group_by は辞書リストを
        # キーの値でまとめた要素、count_by はキーごとの件数を
        # 返す。辞書のキーは文字列だけのため、数値や入れ子も
        # そのまま扱えるよう、結果は辞書のリストで返す
        # （tally は value / count、group_by は key / items、
        # count_by は key / count）。並びは最初に現れた順で、
        # 比べ方は == と同じ（1 と 1.0 は同じ、1 と true は別）。
        # 元のリストは変えず、要素は元のものそのもの。
        if name == "tally":
            entries: list[object] = []
            for item in target:
                entry = self._find_entry(entries, "value", item)
                if entry is None:
                    entries.append({"value": item, "count": 1})
                else:
                    entry["count"] += 1
            return entries
        key = self._require_key(values[1], line, name)
        entries = []
        for item in target:
            if not isinstance(item, dict):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "辞書だけのリストです"
                )
            if key not in item:
                raise AslRuntimeError(
                    f"line {line}: キー '{key}' は辞書にありません"
                )
            entry = self._find_entry(entries, "key", item[key])
            if entry is None:
                if name == "group_by":
                    entry = {"key": item[key], "items": []}
                else:
                    entry = {"key": item[key], "count": 0}
                entries.append(entry)
            if name == "group_by":
                entry["items"].append(item)
            else:
                entry["count"] += 1
        return entries

    def _find_entry(
        self, entries: list[object], field: str, wanted: object
    ) -> dict | None:
        # 🧺 集計結果の中から、== と同じ比べ方で合う項目を探す。
        for entry in entries:
            if self._equal(entry[field], wanted, set()):
                return entry
        return None

    def _unique_items(self, items: list[object]) -> list[object]:
        # 🧺 最初に現れた要素だけを、現れた順のまま残す。
        result: list[object] = []
        for item in items:
            if not self._contains_equal(result, item):
                result.append(item)
        return result

    def _contains_equal(
        self, items: list[object], wanted: object
    ) -> bool:
        # 🧺 == と同じ比べ方で含むか確かめる。自分自身を含む
        # リスト・辞書でも止まるよう、比べるたびに組を数え直す。
        return any(
            self._equal(item, wanted, set()) for item in items
        )

    # 📌 リスト操作の拡充（Phase 14）
    def _list_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧺 並び替え・逆順・検索・合計・平均。push / pop と違い、
        # 元のリストは変えず、新しいリストや値を返す（参照で
        # 受け渡した先にも影響しない）。並び替えは数値だけ・
        # 文字列だけのリストで、混ざった型や真偽値・リスト・
        # 辞書の要素は順番を決められないため日本語エラー。
        target = self._require_list(values[0], line, name)
        if name == "reverse":
            return list(reversed(target))
        if name in ("sort", "sort_by"):
            return self._sort_builtin(name, target, values, line)
        if name in (
            "unique",
            "union",
            "intersection",
            "difference",
            "symmetric_difference",
        ):
            return self._set_builtin(name, target, values, line)
        if name in ("tally", "group_by", "count_by"):
            return self._aggregate_builtin(name, target, values, line)
        if name == "index_of":
            # 🧺 最初に見つかった位置（0 始まり）。無ければ -1。
            # 比べ方は == と同じ（中身の比較、1 と true は別）。
            for position, item in enumerate(target):
                if self._equal(item, values[1], set()):
                    return position
            return -1
        # 🧺 ここから先は合計と平均。要素は数値だけ（真偽値は除く）。
        for item in target:
            if not _is_number(item):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "数値だけのリストです"
                )
        if name == "average" and not target:
            raise AslRuntimeError(
                f"line {line}: 空のリストの平均は求められません"
            )
        try:
            total = sum(target)
        except OverflowError:
            # 🧺 巨大な整数と小数の混合など、float 化できない合計。
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None
        if name == "sum":
            # 🧺 空のリストの合計は 0。整数だけなら整数のまま。
            return total
        try:
            return total / len(target)
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None

    # 📌 統計の拡充（Phase 32）
    def _statistics_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📈 中央値・最頻値・分散・標準偏差・四分位数・百分位数と
        # リストの最小・最大。対象は数値だけ（真偽値は除く）の
        # 空でないリストで、有限でない数値（無限大・NaN）は
        # 並び順や平均を決められないため受け付けない。並び替えは
        # 写しに対して行い、元のリストは変えない。
        target = self._require_numeric_list(values[0], line, name)
        if name in ("mode", "modes"):
            # 📈 最頻値。1 と 1.0 は同じ値として数える（== と同じ）。
            # mode は最も多い値のうち一番小さいものを返し、modes は
            # 最も多い値をすべて小さい順のリストで返す（同点の
            # 取りこぼしを避けたいときはこちら）。すべて 1 回ずつ
            # なら、mode は最小値、modes は全部の値になる。
            counts: dict[int | float, int] = {}
            for item in target:
                counts[item] = counts.get(item, 0) + 1
            highest = max(counts.values())
            winners = sorted(
                value
                for value, count in counts.items()
                if count == highest
            )
            return winners[0] if name == "mode" else winners
        ordered = sorted(target)
        if name == "minimum":
            return ordered[0]
        if name == "maximum":
            return ordered[-1]
        if name == "median":
            return self._percentile_value(ordered, 50, line)
        if name == "quartiles":
            # 📈 第 1 四分位数・中央値・第 3 四分位数のリスト。
            # 百分位数と同じ線形補間で求めるので、真ん中は
            # median と必ず一致する。
            return [
                self._percentile_value(ordered, 25, line),
                self._percentile_value(ordered, 50, line),
                self._percentile_value(ordered, 75, line),
            ]
        if name == "percentile":
            percent = values[1]
            if not _is_number(percent) or (
                isinstance(percent, float)
                and not math.isfinite(percent)
            ):
                raise AslRuntimeError(
                    f"line {line}: percentile の百分位は"
                    "有限の数値で書いてください"
                )
            if percent < 0 or percent > 100:
                raise AslRuntimeError(
                    f"line {line}: percentile の百分位は "
                    "0 から 100 の間で書いてください"
                )
            return self._percentile_value(ordered, percent, line)
        if name == "cumulative_average":
            # 📈 先頭からその位置までの平均を順に返す。
            # 最後の値は全体の平均と一致する。
            try:
                result = []
                total = 0
                for position, item in enumerate(target, start=1):
                    total += item
                    result.append(
                        self._finite_statistic(
                            total / position, line
                        )
                    )
                return result
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in (
            "cumulative_product",
            "cumulative_maximum",
            "cumulative_minimum",
            "successive_differences",
            "relative_frequencies",
        ):
            try:
                if name == "successive_differences":
                    # 📈 隣り合う値の差（後ろ - 前）を順に返す。
                    # 要素が 1 個なら空のリスト。
                    return [
                        self._finite_statistic(
                            target[position + 1]
                            - target[position],
                            line,
                        )
                        for position in range(len(target) - 1)
                    ]
                if name == "relative_frequencies":
                    # 📈 値ごとの割合を、値の小さい順に
                    # [値, 割合] の組のリストで返す。割合の
                    # 合計は 1。1 と 1.0 は同じ値として数える。
                    counts: dict[int | float, int] = {}
                    for item in target:
                        counts[item] = counts.get(item, 0) + 1
                    return [
                        [value, counts[value] / len(target)]
                        for value in sorted(counts)
                    ]
                # 📈 先頭からその位置までの積・最大・最小を
                # 順に返す。最後の値は全体の積・最大・最小。
                result = []
                current = target[0]
                for item in target:
                    if name == "cumulative_product":
                        if result:
                            current = current * item
                    elif name == "cumulative_maximum":
                        current = max(current, item)
                    else:
                        current = min(current, item)
                    result.append(
                        self._finite_statistic(current, line)
                    )
                return result
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in (
            "five_number_summary",
            "quartile_deviation",
            "bowley_skewness",
        ):
            first = self._percentile_value(ordered, 25, line)
            center = self._percentile_value(ordered, 50, line)
            third = self._percentile_value(ordered, 75, line)
            if name == "five_number_summary":
                # 📈 最小値・第 1 四分位数・中央値・第 3
                # 四分位数・最大値。四分位数は quartiles と
                # 同じ線形補間で求める。
                return [
                    ordered[0],
                    first,
                    center,
                    third,
                    ordered[-1],
                ]
            if name == "quartile_deviation":
                # 📈 四分位範囲の半分。中央の半分の散らばり。
                return self._finite_statistic(
                    (third - first) / 2, line
                )
            # 📈 四分位数から求める歪み。-1 から 1 の範囲で、
            # 正なら右に裾が長い。四分位範囲が 0 では
            # 割る数が無く求められない。
            if third == first:
                raise AslRuntimeError(
                    f"line {line}: 四分位範囲が 0 のリストの"
                    "bowley_skewness は求められません"
                )
            result = (third + first - 2 * center) / (
                third - first
            )
            return max(
                -1.0,
                min(1.0, self._finite_statistic(result, line)),
            )
        if name == "median_skewness":
            # 📈 平均と中央値の差を標準偏差で割った歪み
            # （ピアソンの第 2 歪度）。正なら平均が中央値より
            # 大きく右に裾が長い。一定の値だけなら求められない。
            try:
                mean = self._sum_statistic(target) / len(target)
                squared = self._sum_statistic(
                    (item - mean) ** 2 for item in target
                ) / len(target)
                if squared == 0:
                    raise AslRuntimeError(
                        f"line {line}: 一定の値だけのリストの"
                        "median_skewness は求められません"
                    )
                center = self._percentile_value(ordered, 50, line)
                return self._finite_statistic(
                    3 * (mean - center) / math.sqrt(squared),
                    line,
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in (
            "herfindahl_index",
            "simpson_diversity",
            "top_share",
            "bottom_share",
        ):
            if any(item < 0 for item in target):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "0 以上の数値だけのリストです"
                )
            try:
                total = self._sum_statistic(target)
                if total == 0:
                    raise AslRuntimeError(
                        f"line {line}: {name} の合計は"
                        "正の数値にしてください"
                    )
                if name in ("top_share", "bottom_share"):
                    count = self._require_integer(
                        values[1], line, name, "個数"
                    )
                    if count < 1 or count > len(target):
                        raise AslRuntimeError(
                            f"line {line}: {name} の個数は "
                            "1 以上で要素数以下にしてください"
                        )
                    # 📈 大きい方から数えた上位（top_share）と
                    # 小さい方から数えた下位（bottom_share）の
                    # 合計が全体に占める割合。全部数えれば 1。
                    part = (
                        ordered[-count:]
                        if name == "top_share"
                        else ordered[:count]
                    )
                    return self._finite_statistic(
                        self._sum_statistic(part) / total, line
                    )
                # 📈 割合の 2 乗の合計が集中度（1 つに集まれば
                # 1、均等なら要素数の逆数）。1 から引いたものが
                # 多様さで、1 つに集まれば 0。
                concentration = self._sum_statistic(
                    (item / total) ** 2 for item in target
                )
                if name == "herfindahl_index":
                    return self._finite_statistic(
                        concentration, line
                    )
                return self._finite_statistic(
                    1 - concentration, line
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "minkowski_distance":
            return self._minkowski_distance(
                target, values[1], values[2], line
            )
        if name == "linear_predict":
            return self._linear_predict(
                target, values[1], values[2], line
            )
        if name in (
            "covariance",
            "sample_covariance",
            "correlation",
            "linear_slope",
            "linear_intercept",
            "r_squared",
            "spearman_correlation",
            "kendall_tau",
            "mann_whitney_u",
            "cliffs_delta",
            "pooled_standard_deviation",
            "cohens_d",
            "hedges_g",
            "dot_product",
            "euclidean_distance",
            "manhattan_distance",
            "cosine_similarity",
            "glass_delta",
            "chebyshev_distance",
            "theil_sen_slope",
            "gamma_correlation",
            "kolmogorov_smirnov_statistic",
            "wasserstein_distance",
            "common_language_effect_size",
        ):
            return self._paired_statistics(
                name, target, values[1], line
            )
        if name == "value_range":
            return self._finite_statistic(
                ordered[-1] - ordered[0], line
            )
        if name == "interquartile_range":
            return self._finite_statistic(
                self._percentile_value(ordered, 75, line)
                - self._percentile_value(ordered, 25, line),
                line,
            )
        if name == "deciles":
            # 📈 10% 刻みの 9 個。percentile と同じ線形補間。
            return [
                self._percentile_value(ordered, percent, line)
                for percent in range(10, 100, 10)
            ]
        if name == "quintiles":
            # 📈 20% 刻みの 4 個。percentile と同じ線形補間。
            return [
                self._percentile_value(ordered, percent, line)
                for percent in range(20, 100, 20)
            ]
        if name == "midrange":
            # 📈 最小値と最大値の真ん中。
            return self._finite_statistic(
                (ordered[0] + ordered[-1]) / 2, line
            )
        if name in ("midhinge", "trimean", "iqr_outliers"):
            first = self._percentile_value(ordered, 25, line)
            third = self._percentile_value(ordered, 75, line)
            if name == "midhinge":
                # 📈 第 1・第 3 四分位数の真ん中。
                return self._finite_statistic(
                    (first + third) / 2, line
                )
            if name == "trimean":
                # 📈 中央値を 2 倍の重みで数えた四分位数の平均。
                center = self._percentile_value(ordered, 50, line)
                return self._finite_statistic(
                    (first + 2 * center + third) / 4, line
                )
            # 📈 四分位範囲の 1.5 倍を超えた値を、元の順で返す。
            spread = third - first
            return [
                item
                for item in target
                if item < first - 1.5 * spread
                or item > third + 1.5 * spread
            ]
        if name in ("ranks", "dense_ranks", "competition_ranks"):
            # 📈 小さい順に 1 から数えた順位を元の順で返す。
            # ranks は同じ値に占める順位の平均（2.5 のような
            # 小数も可）、dense_ranks は同点の次も 1 つだけ
            # 進む順位（1、2、2、3）、competition_ranks は
            # 同点の人数分だけ次が飛ぶ順位（1、2、2、4）。
            if name == "ranks":
                return self._average_ranks(target)
            distinct = sorted(set(target))
            if name == "dense_ranks":
                dense = {
                    value: position + 1
                    for position, value in enumerate(distinct)
                }
                return [dense[item] for item in target]
            competition = {
                value: 1
                + sum(1 for item in target if item < value)
                for value in distinct
            }
            return [competition[item] for item in target]
        if name == "percentile_rank":
            value = values[1]
            if not _is_number(value) or (
                isinstance(value, float)
                and not math.isfinite(value)
            ):
                raise AslRuntimeError(
                    f"line {line}: percentile_rank の値は"
                    "有限の数値で書いてください"
                )
            # 📈 値より小さい個数に、同じ値の半分を足した割合。
            below = sum(1 for item in target if item < value)
            equal = sum(1 for item in target if item == value)
            return (below + equal / 2) / len(target) * 100
        if name in ("skewness", "excess_kurtosis", "z_scores"):
            try:
                mean = self._sum_statistic(target) / len(target)
                squared = self._sum_statistic(
                    (item - mean) ** 2 for item in target
                ) / len(target)
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
            if name == "z_scores":
                # 📈 平均を 0、母集団の標準偏差を 1 にそろえる。
                # 一定の値だけなら、ばらつきが無いので全部 0。
                if squared == 0:
                    return [0.0] * len(target)
                deviation = math.sqrt(squared)
                return [
                    self._finite_statistic(
                        (item - mean) / deviation, line
                    )
                    for item in target
                ]
            if squared == 0:
                raise AslRuntimeError(
                    f"line {line}: 一定の値だけのリストの"
                    f"{name}は求められません"
                )
            try:
                if name == "skewness":
                    # 📈 母集団の 3 次モーメントを標準偏差の
                    # 3 乗で割る。正なら右に裾が長い。
                    moment = self._sum_statistic(
                        (item - mean) ** 3 for item in target
                    ) / len(target)
                    return self._finite_statistic(
                        moment / squared**1.5, line
                    )
                # 📈 母集団の 4 次モーメントから正規分布の 3 を
                # 引いた超過尖度。正なら裾が重い。
                moment = self._sum_statistic(
                    (item - mean) ** 4 for item in target
                ) / len(target)
                return self._finite_statistic(
                    moment / squared**2 - 3, line
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in (
            "rolling_sum",
            "rolling_minimum",
            "rolling_maximum",
            "rolling_median",
        ):
            window = self._require_integer(
                values[1], line, name, "窓の大きさ"
            )
            if window < 1 or window > len(target):
                raise AslRuntimeError(
                    f"line {line}: {name} の窓の大きさは "
                    "1 以上で要素数以下にしてください"
                )
            # 📈 先頭から窓を 1 つずつずらした合計・最小・
            # 最大・中央値のリスト。結果の個数は
            # 要素数 - 窓の大きさ + 1。
            try:
                result = []
                for start in range(len(target) - window + 1):
                    part = target[start : start + window]
                    if name == "rolling_sum":
                        value = self._sum_statistic(part)
                    elif name == "rolling_minimum":
                        value = min(part)
                    elif name == "rolling_maximum":
                        value = max(part)
                    else:
                        value = self._percentile_value(
                            sorted(part), 50, line
                        )
                    result.append(
                        self._finite_statistic(value, line)
                    )
                return result
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "quantiles":
            parts = self._require_integer(
                values[1], line, name, "分ける数"
            )
            if parts < 2 or parts > 10000:
                raise AslRuntimeError(
                    f"line {line}: quantiles の分ける数は "
                    "2 から 10000 までの整数で書いてください"
                )
            # 📈 小さい順に分ける数だけ等分する境目の値。
            # 2 なら中央値だけ、4 なら四分位数と同じ 3 個。
            # 百分位数と同じ線形補間で求める。
            return [
                self._percentile_value(
                    ordered, 100 * position / parts, line
                )
                for position in range(1, parts)
            ]
        if name == "min_max_normalize":
            # 📈 最小値を 0、最大値を 1 にそろえた並び。
            # 一定の値だけなら散らばりが無いので全部 0。
            low = ordered[0]
            spread = ordered[-1] - low
            if spread == 0:
                return [0.0] * len(target)
            try:
                return [
                    self._finite_statistic(
                        (item - low) / spread, line
                    )
                    for item in target
                ]
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "robust_z_scores":
            # 📈 中央値を 0、中央絶対偏差を正規分布の
            # 標準偏差に合わせた 1.4826 倍を 1 にそろえた
            # 標準化。外れ値に引っ張られにくい。
            center = self._percentile_value(ordered, 50, line)
            deviations = sorted(
                abs(item - center) for item in target
            )
            scale = 1.4826 * self._percentile_value(
                deviations, 50, line
            )
            if scale == 0:
                if all(item == center for item in target):
                    return [0.0] * len(target)
                raise AslRuntimeError(
                    f"line {line}: 中央絶対偏差が 0 のリストの"
                    "robust_z_scores は求められません"
                )
            try:
                return [
                    self._finite_statistic(
                        (item - center) / scale, line
                    )
                    for item in target
                ]
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "quartile_coefficient_of_dispersion":
            # 📈 四分位範囲を第 1・第 3 四分位数の合計で
            # 割った散らばり。0 以上の数値だけが対象で、
            # 0 から 1 の範囲になる。
            if any(item < 0 for item in target):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "0 以上の数値だけのリストです"
                )
            first = self._percentile_value(ordered, 25, line)
            third = self._percentile_value(ordered, 75, line)
            if first + third == 0:
                raise AslRuntimeError(
                    f"line {line}: 第 1・第 3 四分位数が"
                    "どちらも 0 のリストの"
                    "quartile_coefficient_of_dispersion は"
                    "求められません"
                )
            result = (third - first) / (third + first)
            return max(
                0.0,
                min(1.0, self._finite_statistic(result, line)),
            )
        if name == "mean_difference":
            # 📈 全ての組の差の絶対値の平均（同じ要素同士の
            # 0 も数えるため、順序を区別した組の平均）。
            # 一定の値だけなら 0。組が膨らみすぎる場合は
            # 知らせる。
            if len(target) * (len(target) - 1) // 2 > 1000000:
                raise AslRuntimeError(
                    f"line {line}: mean_difference の要素数が"
                    "多すぎます"
                )
            try:
                total = self._sum_statistic(
                    abs(target[first] - target[second])
                    for first in range(len(target))
                    for second in range(first + 1, len(target))
                )
                return self._finite_statistic(
                    2 * total / len(target) ** 2, line
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "power_mean":
            exponent = values[1]
            if not _is_number(exponent) or (
                isinstance(exponent, float)
                and not math.isfinite(exponent)
            ):
                raise AslRuntimeError(
                    f"line {line}: power_mean の指数は"
                    "有限の数値で書いてください"
                )
            if any(item < 0 for item in target):
                raise AslRuntimeError(
                    f"line {line}: power_mean できるのは"
                    "0 以上の数値だけのリストです"
                )
            if exponent <= 0 and any(
                item == 0 for item in target
            ):
                raise AslRuntimeError(
                    f"line {line}: 指数が 0 以下の power_mean "
                    "には 0 を含められません"
                )
            # 📈 指数 1 で相加平均、2 で二乗平均平方根、
            # -1 で調和平均、0 で幾何平均になる一般化平均。
            try:
                if exponent == 0:
                    result = math.exp(
                        self._sum_statistic(math.log(item) for item in target)
                        / len(target)
                    )
                else:
                    result = (
                        self._sum_statistic(
                            item**exponent for item in target
                        )
                        / len(target)
                    ) ** (1 / exponent)
                return self._finite_statistic(result, line)
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "contraharmonic_mean":
            # 📈 二乗和を合計で割る平均。相加平均以上で、
            # 大きい値に引っ張られる。0 以上の数値だけ。
            if any(item < 0 for item in target):
                raise AslRuntimeError(
                    f"line {line}: contraharmonic_mean "
                    "できるのは 0 以上の数値だけのリストです"
                )
            try:
                total = self._sum_statistic(target)
                if total == 0:
                    raise AslRuntimeError(
                        f"line {line}: contraharmonic_mean の"
                        "合計は正の数値にしてください"
                    )
                return self._finite_statistic(
                    self._sum_statistic(item**2 for item in target) / total,
                    line,
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in ("interquartile_mean", "olympic_mean"):
            if name == "olympic_mean" and len(target) < 3:
                raise AslRuntimeError(
                    f"line {line}: olympic_mean には "
                    "3 個以上の数値が必要です"
                )
            # 📈 interquartile_mean は小さい順の両端 4 分の
            # 1 ずつ（切り捨て）を取り除いた中央の平均。
            # olympic_mean は最小値と最大値を 1 つずつ
            # 取り除いた平均。外れ値に引っ張られにくい。
            if name == "olympic_mean":
                kept = ordered[1:-1]
            else:
                cut = len(ordered) // 4
                kept = (
                    ordered[cut : len(ordered) - cut]
                    if cut
                    else ordered
                )
            try:
                return self._finite_statistic(
                    self._sum_statistic(kept) / len(kept), line
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "octiles":
            # 📈 12.5% 刻みの 7 個。percentile と同じ線形補間。
            return [
                self._percentile_value(
                    ordered, percent, line
                )
                for percent in (
                    12.5,
                    25,
                    37.5,
                    50,
                    62.5,
                    75,
                    87.5,
                )
            ]
        if name in (
            "interdecile_range",
            "kelly_skewness",
            "moors_kurtosis",
        ):
            tenth = self._percentile_value(ordered, 10, line)
            ninetieth = self._percentile_value(
                ordered, 90, line
            )
            if name == "interdecile_range":
                # 📈 中央 80% の幅。第 1・第 9 十分位数の差。
                return self._finite_statistic(
                    ninetieth - tenth, line
                )
            if name == "kelly_skewness":
                # 📈 十分位数から求める歪み。-1 から 1 で、
                # 正なら右に裾が長い。幅が 0 では求められない。
                if ninetieth == tenth:
                    raise AslRuntimeError(
                        f"line {line}: 第 1・第 9 十分位数が"
                        "同じリストの kelly_skewness は"
                        "求められません"
                    )
                center = self._percentile_value(
                    ordered, 50, line
                )
                result = (
                    ninetieth + tenth - 2 * center
                ) / (ninetieth - tenth)
                return max(
                    -1.0,
                    min(
                        1.0,
                        self._finite_statistic(result, line),
                    ),
                )
            # 📈 八分位数から求める尖り（ムーアズ尖度）。
            # 正規分布では約 1.23 で、大きいほど裾が重い。
            first = self._percentile_value(ordered, 25, line)
            third = self._percentile_value(ordered, 75, line)
            if third == first:
                raise AslRuntimeError(
                    f"line {line}: 四分位範囲が 0 のリストの"
                    "moors_kurtosis は求められません"
                )
            result = (
                (
                    self._percentile_value(
                        ordered, 87.5, line
                    )
                    - self._percentile_value(
                        ordered, 62.5, line
                    )
                )
                + (
                    self._percentile_value(
                        ordered, 37.5, line
                    )
                    - self._percentile_value(
                        ordered, 12.5, line
                    )
                )
            ) / (third - first)
            return self._finite_statistic(result, line)
        if name == "cumulative_frequencies":
            # 📈 値ごとの累積割合を、値の小さい順に
            # [値, その値以下の割合] の組のリストで返す。
            # 最後は 1。1 と 1.0 は同じ値として数える。
            counts: dict[int | float, int] = {}
            for item in target:
                counts[item] = counts.get(item, 0) + 1
            result = []
            cumulative = 0
            for value in sorted(counts):
                cumulative += counts[value]
                result.append(
                    [value, cumulative / len(target)]
                )
            return result
        if name == "lorenz_curve":
            # 📈 小さい順に並べたときの、人数の割合と
            # 合計の割合の組のリスト。偏りが無いほど
            # 対角線に近づく。0 以上の数値だけが対象。
            if any(item < 0 for item in target):
                raise AslRuntimeError(
                    f"line {line}: lorenz_curve できるのは"
                    "0 以上の数値だけのリストです"
                )
            try:
                total = self._sum_statistic(target)
                if total == 0:
                    raise AslRuntimeError(
                        f"line {line}: lorenz_curve の合計は"
                        "正の数値にしてください"
                    )
                result = [[0.0, 0.0]]
                cumulative = 0
                for position, item in enumerate(
                    ordered, start=1
                ):
                    cumulative += item
                    result.append(
                        [
                            position / len(target),
                            self._finite_statistic(
                                cumulative / total, line
                            ),
                        ]
                    )
                return result
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in ("frequency_table", "mode_count"):
            # 📈 値ごとの個数を値の小さい順に [値, 個数] の組で
            # 返す度数表と、最頻値の個数。1 と 1.0 は同じ値
            # として数える。
            counts: dict[int | float, int] = {}
            for item in target:
                counts[item] = counts.get(item, 0) + 1
            if name == "mode_count":
                return max(counts.values())
            return [
                [value, counts[value]]
                for value in sorted(counts)
            ]
        if name in (
            "percentage_below",
            "percentage_above",
            "percentage_between",
        ):
            bounds = []
            for value in values[1:]:
                if not _is_number(value) or (
                    isinstance(value, float)
                    and not math.isfinite(value)
                ):
                    raise AslRuntimeError(
                        f"line {line}: {name} の境界は"
                        "有限の数値で書いてください"
                    )
                bounds.append(value)
            if name == "percentage_between" and (
                bounds[0] > bounds[1]
            ):
                raise AslRuntimeError(
                    f"line {line}: percentage_between の下限は"
                    "上限以下にしてください"
                )
            # 📈 境界より小さい・大きい割合と、下限から上限まで
            # （両端を含む）に入る割合。0 から 100 の百分率で、
            # 境界と等しい値は小さい・大きいには数えない。
            if name == "percentage_below":
                count = self._sum_statistic(
                    1 for item in target if item < bounds[0]
                )
            elif name == "percentage_above":
                count = self._sum_statistic(
                    1 for item in target if item > bounds[0]
                )
            else:
                count = self._sum_statistic(
                    1
                    for item in target
                    if bounds[0] <= item <= bounds[1]
                )
            return count / len(target) * 100
        if name in ("trimmed_values", "winsorized_values"):
            percent = values[1]
            if not _is_number(percent) or (
                isinstance(percent, float)
                and not math.isfinite(percent)
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} の割合は"
                    "有限の数値で書いてください"
                )
            if percent < 0 or percent >= 50:
                raise AslRuntimeError(
                    f"line {line}: {name} の割合は "
                    "0 以上 50 未満で書いてください"
                )
            # 📈 両端から切り取る・寄せる個数は trimmed_mean /
            # winsorized_mean と同じく割合から切り捨てで決める。
            # trimmed_values は小さい順の中央だけを返し、
            # winsorized_values は元の順のまま残る端の値へ寄せる。
            cut = math.floor(len(ordered) * percent / 100)
            if name == "trimmed_values":
                if cut == 0:
                    return list(ordered)
                return ordered[cut : len(ordered) - cut]
            if cut == 0:
                return list(target)
            low = ordered[cut]
            high = ordered[-cut - 1]
            return [
                min(max(item, low), high) for item in target
            ]
        if name in (
            "rolling_variance",
            "rolling_standard_deviation",
            "rolling_range",
        ):
            window = self._require_integer(
                values[1], line, name, "窓の大きさ"
            )
            if window < 1 or window > len(target):
                raise AslRuntimeError(
                    f"line {line}: {name} の窓の大きさは "
                    "1 以上で要素数以下にしてください"
                )
            # 📈 先頭から窓を 1 つずつずらした母集団の分散・
            # 標準偏差・範囲（最大 - 最小）のリスト。結果の
            # 個数は要素数 - 窓の大きさ + 1 で、窓が 1 なら
            # 分散と標準偏差と範囲は全部 0。
            try:
                result = []
                for start in range(len(target) - window + 1):
                    part = target[start : start + window]
                    if name == "rolling_range":
                        value = max(part) - min(part)
                    else:
                        mean = self._sum_statistic(part) / window
                        value = self._sum_statistic(
                            (item - mean) ** 2 for item in part
                        ) / window
                        if (
                            name
                            == "rolling_standard_deviation"
                        ):
                            value = math.sqrt(value)
                    result.append(
                        self._finite_statistic(value, line)
                    )
                return result
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in (
            "cumulative_variance",
            "cumulative_standard_deviation",
        ):
            # 📈 先頭からその位置までの母集団の分散・標準偏差を
            # 順に返す。最初の値はばらつきが無いので 0 で、
            # 最後の値は全体の variance /
            # standard_deviation と一致する。
            try:
                result = []
                for end in range(1, len(target) + 1):
                    part = target[:end]
                    mean = self._sum_statistic(part) / end
                    value = self._sum_statistic(
                        (item - mean) ** 2 for item in part
                    ) / end
                    if (
                        name
                        == "cumulative_standard_deviation"
                    ):
                        value = math.sqrt(value)
                    result.append(
                        self._finite_statistic(value, line)
                    )
                return result
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "hoover_index":
            # 📈 均等な分け方にするために移す必要のある割合
            # （フーバー指数）。全部同じなら 0、1 つに集まる
            # ほど 1 に近づく。0 以上の数値だけが対象。
            if any(item < 0 for item in target):
                raise AslRuntimeError(
                    f"line {line}: hoover_index できるのは"
                    "0 以上の数値だけのリストです"
                )
            try:
                total = self._sum_statistic(target)
                if total == 0:
                    raise AslRuntimeError(
                        f"line {line}: hoover_index の合計は"
                        "正の数値にしてください"
                    )
                result = (
                    self._sum_statistic(
                        abs(
                            item / total
                            - 1 / len(target)
                        )
                        for item in target
                    )
                    / 2
                )
                return max(
                    0.0,
                    min(
                        1.0,
                        self._finite_statistic(result, line),
                    ),
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in (
            "atkinson_index",
            "theil_index",
            "palma_ratio",
            "index_of_dispersion",
        ):
            # 📈 不平等と散らばりの指数。対象は 0 以上の数値で
            # 合計は正。全部同じならアトキンソン指数とタイル
            # 指数は 0、パルマ比は上位 10% と下位 40% の
            # 割合の比なので 0.25 になる。
            if any(item < 0 for item in target):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "0 以上の数値だけのリストです"
                )
            try:
                total = self._sum_statistic(target)
                if total == 0:
                    raise AslRuntimeError(
                        f"line {line}: {name} の合計は"
                        "正の数値にしてください"
                    )
                mean = total / len(target)
                if name == "index_of_dispersion":
                    # 📈 母集団の分散を平均で割る。平均と分散が
                    # 同じ大きさなら 1。
                    variance = self._sum_statistic(
                        (item - mean) ** 2 for item in target
                    ) / len(target)
                    return self._finite_statistic(
                        variance / mean, line
                    )
                if name == "theil_index":
                    # 📈 平均に対する比の対数を重み付けする。
                    # 0 の要素は寄与しないものとして数えない。
                    result = self._sum_statistic(
                        (item / mean) * math.log(item / mean)
                        for item in target
                        if item > 0
                    ) / len(target)
                    return max(
                        0.0,
                        self._finite_statistic(result, line),
                    )
                if name == "palma_ratio":
                    # 📈 人数の割合で切り分け、境目の要素は
                    # 必要な分だけ数える。下位 40% の合計が
                    # 0 では割る数が無く求められない。
                    def share(fraction, from_top):
                        values = (
                            reversed(ordered)
                            if from_top
                            else ordered
                        )
                        remaining = len(target) * fraction
                        part = 0.0
                        for item in values:
                            taken = min(1.0, remaining)
                            part += item * taken
                            remaining -= taken
                            if remaining <= 0:
                                break
                        return part / total

                    bottom = share(0.4, False)
                    if bottom == 0:
                        raise AslRuntimeError(
                            f"line {line}: 下位 40% の合計が 0 の"
                            "リストの palma_ratio は"
                            "求められません"
                        )
                    return self._finite_statistic(
                        share(0.1, True) / bottom, line
                    )
                epsilon = values[1]
                if not _is_number(epsilon) or (
                    isinstance(epsilon, float)
                    and not math.isfinite(epsilon)
                ):
                    raise AslRuntimeError(
                        f"line {line}: atkinson_index の"
                        "不平等回避度は有限の数値で"
                        "書いてください"
                    )
                if epsilon < 0:
                    raise AslRuntimeError(
                        f"line {line}: atkinson_index の"
                        "不平等回避度は 0 以上で"
                        "書いてください"
                    )
                # 📈 不平等回避度が大きいほど小さい値の不足を
                # 重く見る。0 なら常に 0、1 なら幾何平均と
                # 平均の差、1 以上で 0 を含むと 1 になる。
                if epsilon == 0:
                    return 0.0
                if epsilon >= 1 and any(
                    item == 0 for item in target
                ):
                    return 1.0
                if epsilon == 1:
                    equivalent = math.exp(
                        self._sum_statistic(
                            math.log(item / mean)
                            for item in target
                        )
                        / len(target)
                    )
                else:
                    equivalent = (
                        self._sum_statistic(
                            (item / mean) ** (1 - epsilon)
                            for item in target
                        )
                        / len(target)
                    ) ** (1 / (1 - epsilon))
                return max(
                    0.0,
                    min(
                        1.0,
                        self._finite_statistic(
                            1 - equivalent, line
                        ),
                    ),
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "percentile_ratio":
            percents = []
            for value in values[1:]:
                if not _is_number(value) or (
                    isinstance(value, float)
                    and not math.isfinite(value)
                ):
                    raise AslRuntimeError(
                        f"line {line}: percentile_ratio の"
                        "百分位は有限の数値で書いてください"
                    )
                if value < 0 or value > 100:
                    raise AslRuntimeError(
                        f"line {line}: percentile_ratio の"
                        "百分位は 0 から 100 の間で"
                        "書いてください"
                    )
                percents.append(value)
            if percents[0] < percents[1]:
                raise AslRuntimeError(
                    f"line {line}: percentile_ratio の"
                    "高い側の百分位は低い側以上に"
                    "してください"
                )
            # 📈 高い側の百分位数を低い側の百分位数で割る。
            # percentile と同じ線形補間で求める。
            denominator = self._percentile_value(
                ordered, percents[1], line
            )
            if denominator == 0:
                raise AslRuntimeError(
                    f"line {line}: 低い側の百分位数が 0 の"
                    "リストの percentile_ratio は"
                    "求められません"
                )
            return self._finite_statistic(
                self._percentile_value(
                    ordered, percents[0], line
                )
                / denominator,
                line,
            )
        if name in (
            "relative_mean_deviation",
            "pearson_mode_skewness",
        ):
            try:
                mean = self._sum_statistic(target) / len(target)
                if name == "relative_mean_deviation":
                    # 📈 平均絶対偏差を平均の大きさで割る。
                    if mean == 0:
                        raise AslRuntimeError(
                            f"line {line}: 平均が 0 のリストの"
                            "relative_mean_deviation は"
                            "求められません"
                        )
                    return self._finite_statistic(
                        self._sum_statistic(
                            abs(item - mean)
                            for item in target
                        )
                        / len(target)
                        / abs(mean),
                        line,
                    )
                # 📈 平均と最頻値の差を母集団の標準偏差で
                # 割る。正なら平均が最頻値より大きい。
                variance = self._sum_statistic(
                    (item - mean) ** 2 for item in target
                ) / len(target)
                if variance == 0:
                    raise AslRuntimeError(
                        f"line {line}: 一定の値だけのリストの"
                        "pearson_mode_skewness は"
                        "求められません"
                    )
                counts: dict[int | float, int] = {}
                for item in target:
                    counts[item] = counts.get(item, 0) + 1
                highest = max(counts.values())
                mode = min(
                    value
                    for value, count in counts.items()
                    if count == highest
                )
                return self._finite_statistic(
                    (mean - mode) / math.sqrt(variance),
                    line,
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "hodges_lehmann_estimator":
            # 📈 自分自身との組も含めた全ての組の平均の
            # 中央値。外れ値に強い代表値で、組の数が
            # 膨らみすぎる場合は知らせる。
            if (
                len(target) * (len(target) + 1) // 2
                > 1000000
            ):
                raise AslRuntimeError(
                    f"line {line}: hodges_lehmann_estimator "
                    "の要素数が多すぎます"
                )
            try:
                averages = sorted(
                    (target[first] + target[second]) / 2
                    for first in range(len(target))
                    for second in range(first, len(target))
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
            return self._percentile_value(averages, 50, line)
        if name == "shorth_mean":
            # 📈 小さい順に並べ、要素の半分より 1 個多い
            # 値が入る最も短い区間の平均。同点なら小さい
            # 側の区間を使う。
            width = len(ordered) // 2 + 1
            start = min(
                range(len(ordered) - width + 1),
                key=lambda position: (
                    ordered[position + width - 1]
                    - ordered[position]
                ),
            )
            part = ordered[start : start + width]
            try:
                return self._finite_statistic(
                    self._sum_statistic(part) / width, line
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in (
            "autocorrelation",
            "durbin_watson_statistic",
        ):
            if len(target) < 2:
                raise AslRuntimeError(
                    f"line {line}: {name} には "
                    "2 個以上の数値が必要です"
                )
            lag = 1
            if name == "autocorrelation":
                lag = self._require_integer(
                    values[1], line, name, "ずらす数"
                )
                if lag < 1 or lag >= len(target):
                    raise AslRuntimeError(
                        f"line {line}: autocorrelation の"
                        "ずらす数は 1 以上で要素数未満に"
                        "してください"
                    )
            try:
                mean = self._sum_statistic(target) / len(target)
                squared = self._sum_statistic(
                    (item - mean) ** 2 for item in target
                )
                if squared == 0:
                    raise AslRuntimeError(
                        f"line {line}: 一定の値だけのリストの"
                        f"{name} は求められません"
                    )
                if name == "autocorrelation":
                    # 📈 ずらした位置同士のずれの積の合計を、
                    # 全体のずれの 2 乗の合計で割る。
                    result = self._sum_statistic(
                        (target[position] - mean)
                        * (target[position - lag] - mean)
                        for position in range(
                            lag, len(target)
                        )
                    ) / squared
                    return max(
                        -1.0,
                        min(
                            1.0,
                            self._finite_statistic(
                                result, line
                            ),
                        ),
                    )
                # 📈 隣り合う値の差の 2 乗の合計を、平均
                # からのずれの 2 乗の合計で割る。滑らかに
                # 変わるほど小さく、上下に振れるほど大きい。
                result = self._sum_statistic(
                    (target[position] - target[position - 1])
                    ** 2
                    for position in range(1, len(target))
                ) / squared
                return self._finite_statistic(result, line)
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "weighted_moving_average":
            window = self._require_integer(
                values[1], line, name, "窓の大きさ"
            )
            if window < 1 or window > len(target):
                raise AslRuntimeError(
                    f"line {line}: weighted_moving_average の"
                    "窓の大きさは 1 以上で要素数以下に"
                    "してください"
                )
            # 📈 窓の中で古い値から新しい値へ 1、2、…と
            # 大きくなる重みを付ける。窓が 1 なら元の並び。
            try:
                denominator = window * (window + 1) / 2
                return [
                    self._finite_statistic(
                        self._sum_statistic(
                            (offset + 1)
                            * target[start + offset]
                            for offset in range(window)
                        )
                        / denominator,
                        line,
                    )
                    for start in range(
                        len(target) - window + 1
                    )
                ]
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "cumulative_median":
            # 📈 先頭からその位置までの中央値を順に返す。
            # 最後の値は全体の median と一致する。
            return [
                self._percentile_value(
                    sorted(target[:end]), 50, line
                )
                for end in range(1, len(target) + 1)
            ]
        if name == "moving_average":
            window = self._require_integer(
                values[1], line, name, "窓の大きさ"
            )
            if window < 1 or window > len(target):
                raise AslRuntimeError(
                    f"line {line}: moving_average の窓の大きさは "
                    "1 以上で要素数以下にしてください"
                )
            # 📈 先頭から窓を 1 つずつずらした平均のリスト。
            # 結果の個数は要素数 - 窓の大きさ + 1。
            try:
                return [
                    self._finite_statistic(
                        self._sum_statistic(target[start : start + window])
                        / window,
                        line,
                    )
                    for start in range(len(target) - window + 1)
                ]
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "exponential_moving_average":
            alpha = values[1]
            if not _is_number(alpha) or (
                isinstance(alpha, float)
                and not math.isfinite(alpha)
            ):
                raise AslRuntimeError(
                    f"line {line}: exponential_moving_average の"
                    "重みは有限の数値で書いてください"
                )
            if alpha <= 0 or alpha > 1:
                raise AslRuntimeError(
                    f"line {line}: exponential_moving_average の"
                    "重みは 0 より大きく 1 以下で書いてください"
                )
            # 📈 最初の値はそのまま、次からは新しい値に重みを
            # 掛けて前の結果と混ぜる。重みが 1 なら元の並び。
            try:
                result = [float(target[0])]
                for item in target[1:]:
                    result.append(
                        self._finite_statistic(
                            alpha * item
                            + (1 - alpha) * result[-1],
                            line,
                        )
                    )
                return result
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name in ("gini_coefficient", "shannon_entropy"):
            if any(item < 0 for item in target):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "0 以上の数値だけのリストです"
                )
            try:
                total = self._sum_statistic(target)
                if name == "gini_coefficient":
                    # 📈 分布の偏り。全部同じなら 0、1 つに
                    # 集まるほど 1 に近づく。全部 0 なら偏りは
                    # 無いものとして 0。
                    if total == 0:
                        return 0.0
                    weighted = self._sum_statistic(
                        (position + 1) * item
                        for position, item in enumerate(ordered)
                    )
                    result = (
                        2 * weighted / (len(target) * total)
                        - (len(target) + 1) / len(target)
                    )
                    return max(
                        0.0,
                        min(
                            1.0,
                            self._finite_statistic(result, line),
                        ),
                    )
                # 📈 割合に直したときの散らばり（ビット）。
                # 0 の要素は数えず、1 つに集まれば 0。
                if total == 0:
                    raise AslRuntimeError(
                        f"line {line}: shannon_entropy の合計は"
                        "正の数値にしてください"
                    )
                return self._finite_statistic(
                    -self._sum_statistic(
                        (item / total)
                        * math.log2(item / total)
                        for item in target
                        if item > 0
                    )
                    + 0.0,
                    line,
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "standard_error":
            if len(target) < 2:
                raise AslRuntimeError(
                    f"line {line}: standard_error には "
                    "2 個以上の数値が必要です"
                )
            # 📈 標本の標準偏差を要素数の平方根で割る。
            # 一定の値だけなら 0。
            try:
                mean = self._sum_statistic(target) / len(target)
                squared = self._sum_statistic(
                    (item - mean) ** 2 for item in target
                )
                return self._finite_statistic(
                    math.sqrt(
                        squared
                        / (len(target) - 1)
                        / len(target)
                    ),
                    line,
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "winsorized_mean":
            percent = values[1]
            if not _is_number(percent) or (
                isinstance(percent, float)
                and not math.isfinite(percent)
            ):
                raise AslRuntimeError(
                    f"line {line}: winsorized_mean の割合は"
                    "有限の数値で書いてください"
                )
            if percent < 0 or percent >= 50:
                raise AslRuntimeError(
                    f"line {line}: winsorized_mean の割合は "
                    "0 以上 50 未満で書いてください"
                )
            # 📈 両端を切り取る代わりに、残る端の値へ寄せる。
            # 寄せる個数は trimmed_mean と同じく切り捨て。
            cut = math.floor(len(ordered) * percent / 100)
            if cut == 0:
                kept = ordered
            else:
                kept = (
                    [ordered[cut]] * cut
                    + ordered[cut : len(ordered) - cut]
                    + [ordered[-cut - 1]] * cut
                )
            return self._finite_statistic(
                self._sum_statistic(kept) / len(kept), line
            )
        if name in (
            "weighted_mean",
            "weighted_variance",
            "weighted_standard_deviation",
            "weighted_median",
        ):
            weights = self._require_numeric_list(
                values[1], line, name
            )
            if len(weights) != len(target):
                raise AslRuntimeError(
                    f"line {line}: {name} の値と重みは"
                    "同じ長さにしてください"
                )
            if any(weight < 0 for weight in weights):
                raise AslRuntimeError(
                    f"line {line}: {name} の重みは"
                    "0 以上の数値で書いてください"
                )
            total_weight = self._sum_statistic(weights)
            if total_weight == 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の重みの合計は"
                    "正の数値にしてください"
                )
            if name == "weighted_median":
                # 📈 小さい順に重みを積み上げ、合計の半分へ
                # 初めて届いた値を返す（重み 0 の値は届く
                # きっかけにならない）。重みが全部同じなら、
                # 偶数個では小さい方の真ん中になる。
                accumulated = 0
                for item, weight in sorted(
                    zip(target, weights, strict=True)
                ):
                    accumulated += weight
                    if accumulated * 2 >= total_weight:
                        return item
                raise AssertionError("到達しない")
            try:
                # 📈 小数の合計は math.fsum で求める。組み込みの
                # sum は Python 3.12 から補償付き加算になり、
                # 3.11 と末尾の桁がずれるため、版によらず
                # 同じ結果になる形へそろえる。
                weighted_mean = (
                    math.fsum(
                        item * weight
                        for item, weight in zip(
                            target, weights, strict=True
                        )
                    )
                    / total_weight
                )
                if name == "weighted_mean":
                    return self._finite_statistic(
                        weighted_mean, line
                    )
                # 📈 重み付き平均からのずれの 2 乗を重みで
                # 平均した母集団の分散と、その平方根。
                # 重みが全部同じなら variance と一致する。
                weighted_variance = (
                    math.fsum(
                        weight * (item - weighted_mean) ** 2
                        for item, weight in zip(
                            target, weights, strict=True
                        )
                    )
                    / total_weight
                )
                if name == "weighted_variance":
                    return self._finite_statistic(
                        weighted_variance, line
                    )
                return self._finite_statistic(
                    math.sqrt(weighted_variance), line
                )
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
        if name == "histogram_counts":
            bins = values[1]
            if (
                not _is_number(bins)
                or int(bins) != bins
                or bins < 1
                or bins > 10000
            ):
                raise AslRuntimeError(
                    f"line {line}: histogram_counts の区間数は "
                    "1 から 10000 までの整数で書いてください"
                )
            # 📈 最小値から最大値までを同じ幅に分け、各区間の
            # 個数を返す。最大値は最後の区間に入れ、一定の
            # 値だけなら全部が最初の区間に入る。
            counts = [0] * int(bins)
            low = ordered[0]
            width = (ordered[-1] - low) / int(bins)
            for item in target:
                if width == 0:
                    counts[0] += 1
                else:
                    index = min(
                        int((item - low) / width), int(bins) - 1
                    )
                    counts[index] += 1
            return counts
        if name == "trimmed_mean":
            percent = values[1]
            if not _is_number(percent) or (
                isinstance(percent, float)
                and not math.isfinite(percent)
            ):
                raise AslRuntimeError(
                    f"line {line}: trimmed_mean の割合は"
                    "有限の数値で書いてください"
                )
            if percent < 0 or percent >= 50:
                raise AslRuntimeError(
                    f"line {line}: trimmed_mean の割合は "
                    "0 以上 50 未満で書いてください"
                )
            # 📈 両端から切り取る個数は割合から切り捨てで決める。
            # 50% 未満なので、真ん中が必ず残る。
            cut = math.floor(len(ordered) * percent / 100)
            kept = ordered[cut : len(ordered) - cut]
            return self._finite_statistic(
                self._sum_statistic(kept) / len(kept), line
            )
        if name in ("geometric_mean", "harmonic_mean"):
            if any(item <= 0 for item in target):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "正の数値だけのリストです"
                )
            if name == "geometric_mean":
                if all(item == target[0] for item in target):
                    # 📈 すべて同じ値なら幾何平均もその値。
                    # 対数を経由する丸め誤差を避ける。
                    return float(target[0])
                # 📈 積を直接作らず対数の平均から戻し、大きな値
                # でも途中であふれにくくする。
                return self._finite_statistic(
                    math.exp(
                        self._sum_statistic(math.log(item) for item in target)
                        / len(target)
                    ),
                    line,
                )
            return self._finite_statistic(
                len(target)
                / self._sum_statistic(1 / item for item in target),
                line,
            )
        if name == "root_mean_square":
            return self._finite_statistic(
                math.sqrt(
                    self._sum_statistic(item * item for item in target)
                    / len(target)
                ),
                line,
            )
        if name == "median_absolute_deviation":
            center = self._percentile_value(ordered, 50, line)
            deviations = sorted(
                abs(item - center) for item in target
            )
            return self._finite_statistic(
                self._percentile_value(deviations, 50, line),
                line,
            )
        if name in (
            "mean_absolute_deviation",
            "coefficient_of_variation",
        ):
            mean = self._sum_statistic(target) / len(target)
            if name == "mean_absolute_deviation":
                return self._finite_statistic(
                    self._sum_statistic(abs(item - mean) for item in target)
                    / len(target),
                    line,
                )
            if mean == 0:
                raise AslRuntimeError(
                    f"line {line}: 平均が 0 のリストの"
                    "coefficient_of_variation は"
                    "求められません"
                )
            deviation = math.sqrt(
                self._sum_statistic((item - mean) ** 2 for item in target)
                / len(target)
            )
            return self._finite_statistic(
                deviation / abs(mean), line
            )
        # 📈 ここから先は分散と標準偏差。variance /
        # standard_deviation は母集団として要素数で割り、
        # sample_ の付く方は標本として要素数 - 1 で割る
        # （要素が 1 個では標本のばらつきを決められない）。
        sample = name.startswith("sample_")
        if sample and len(target) < 2:
            raise AslRuntimeError(
                f"line {line}: {name} には "
                "2 個以上の数値が必要です"
            )
        try:
            mean = self._sum_statistic(target) / len(target)
            squared = self._sum_statistic((item - mean) ** 2 for item in target)
            divisor = len(target) - 1 if sample else len(target)
            variance = squared / divisor
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None
        if isinstance(variance, float) and not math.isfinite(variance):
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            )
        if name.endswith("variance"):
            return variance
        return math.sqrt(variance)

    def _require_numeric_list(
        self, value: object, line: int, name: str
    ) -> list[int | float]:
        # 📈 統計の対象は数値だけ（真偽値は除く）の空でない
        # リスト。有限でない数値は並び順や平均を決められない。
        target = self._require_list(value, line, name)
        if not target:
            raise AslRuntimeError(
                f"line {line}: 空のリストの{name}は求められません"
            )
        for item in target:
            if not _is_number(item):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "数値だけのリストです"
                )
            if isinstance(item, float) and not math.isfinite(item):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "有限の数値だけのリストです"
                )
        return target

    @staticmethod
    def _sum_statistic(values) -> int | float:
        # 📈 統計の合計。整数だけなら整数のまま正確に足し、
        # 小数が混ざる場合は math.fsum で足す。組み込みの
        # sum は Python 3.12 から補償付き加算になり、3.11 と
        # 末尾の桁がずれるため、版によらず同じ結果にする。
        items = list(values)
        if all(isinstance(item, int) for item in items):
            return sum(items)
        return math.fsum(items)

    @staticmethod
    def _finite_statistic(
        value: int | float, line: int
    ) -> int | float:
        # 📈 巨大な整数と小数の混合や 2 乗で生じるあふれを、
        # 行番号付き日本語エラーへそろえる。
        if isinstance(value, float) and not math.isfinite(value):
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            )
        return value

    @staticmethod
    def _average_ranks(
        target: list[int | float],
    ) -> list[int | float]:
        # 📈 小さい順に 1 から数えた順位を元の順で返す。
        # 同じ値は占める順位の平均（2.5 のような小数も可で、
        # 整数になる順位は整数のまま）。
        ordered = sorted(target)
        result: list[int | float] = [0] * len(target)
        start = 0
        while start < len(ordered):
            end = start
            while (
                end + 1 < len(ordered)
                and ordered[end + 1] == ordered[start]
            ):
                end += 1
            rank = (start + 1 + end + 1) / 2
            if rank == int(rank):
                rank = int(rank)
            for position, item in enumerate(target):
                if item == ordered[start]:
                    result[position] = rank
            start = end + 1
        return result

    def _paired_statistics(
        self,
        name: str,
        target: list[int | float],
        other_value: object,
        line: int,
    ) -> int | float:
        # 📈 共分散と相関。2 つのリストは同じ長さで、位置ごとに
        # 対応付ける。covariance は母集団として要素数で割り、
        # sample_covariance は要素数 - 1 で割る。correlation は
        # -1 から 1 の範囲で、どちらかが一定の値だけなら
        # ばらつきが無く求められない。回帰と順位相関も位置ごと
        # に対応付け、プールした標準偏差と効果量だけは長さの
        # 違う 2 つの集まりを比べる。
        other = self._require_numeric_list(other_value, line, name)
        if name in (
            "mann_whitney_u",
            "cliffs_delta",
            "common_language_effect_size",
        ):
            return self._group_rank_statistics(
                name, target, other, line
            )
        if name in (
            "pooled_standard_deviation",
            "cohens_d",
            "hedges_g",
        ):
            if len(target) < 2 or len(other) < 2:
                raise AslRuntimeError(
                    f"line {line}: {name} のリストには"
                    "どちらも 2 個以上の数値が必要です"
                )
            return self._pooled_statistics(
                name, target, other, line
            )
        if name == "glass_delta":
            return self._glass_delta(target, other, line)
        if name in (
            "kolmogorov_smirnov_statistic",
            "wasserstein_distance",
        ):
            return self._distribution_distance(
                name, target, other, line
            )
        if len(target) != len(other):
            raise AslRuntimeError(
                f"line {line}: {name} の 2 つのリストは"
                "同じ長さにしてください"
            )
        if name in (
            "dot_product",
            "euclidean_distance",
            "manhattan_distance",
            "cosine_similarity",
            "chebyshev_distance",
        ):
            return self._vector_statistics(
                name, target, other, line
            )
        if name == "sample_covariance" and len(target) < 2:
            raise AslRuntimeError(
                f"line {line}: {name} には "
                "2 個以上の数値が必要です"
            )
        if name == "kendall_tau":
            return self._kendall_tau(target, other, line)
        if name == "gamma_correlation":
            return self._gamma_correlation(target, other, line)
        if name == "theil_sen_slope":
            return self._theil_sen_slope(target, other, line)
        if name in (
            "linear_slope",
            "linear_intercept",
            "r_squared",
            "spearman_correlation",
        ):
            return self._regression_statistics(
                name, target, other, line
            )
        try:
            mean = self._sum_statistic(target) / len(target)
            other_mean = self._sum_statistic(other) / len(other)
            paired = self._sum_statistic(
                (item - mean) * (pair - other_mean)
                for item, pair in zip(target, other, strict=True)
            )
            if name != "correlation":
                divisor = (
                    len(target) - 1
                    if name == "sample_covariance"
                    else len(target)
                )
                return self._finite_statistic(
                    paired / divisor, line
                )
            spread = math.sqrt(
                self._sum_statistic((item - mean) ** 2 for item in target)
                * self._sum_statistic(
                    (pair - other_mean) ** 2 for pair in other
                )
            )
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None
        if spread == 0:
            raise AslRuntimeError(
                f"line {line}: 一定の値だけのリストを含む"
                "correlation は求められません"
            )
        result = self._finite_statistic(paired / spread, line)
        # 📈 丸め誤差で範囲をわずかに超えたら端へ寄せる。
        return max(-1.0, min(1.0, result))

    def _regression_statistics(
        self,
        name: str,
        target: list[int | float],
        other: list[int | float],
        line: int,
    ) -> int | float:
        # 📈 最小二乗法の直線（傾きと切片）、当てはまりの
        # 割合、順位に直してから求める相関。1 つ目のリストを
        # 横軸、2 つ目を縦軸として位置ごとに対応付ける。
        if len(target) < 2:
            raise AslRuntimeError(
                f"line {line}: {name} には "
                "2 個以上の数値が必要です"
            )
        if name == "spearman_correlation":
            # 📈 値そのものではなく順位の相関。どちらかが
            # 一定の値だけなら順位にもばらつきが無く、
            # correlation と同じく求められない。
            if all(item == target[0] for item in target) or all(
                item == other[0] for item in other
            ):
                raise AslRuntimeError(
                    f"line {line}: 一定の値だけのリストを含む"
                    "spearman_correlation は求められません"
                )
            ranked = self._average_ranks(target)
            ranked_other = self._average_ranks(other)
            return self._paired_statistics(
                "correlation", ranked, ranked_other, line
            )
        try:
            mean = self._sum_statistic(target) / len(target)
            other_mean = self._sum_statistic(other) / len(other)
            spread = self._sum_statistic((item - mean) ** 2 for item in target)
            if spread == 0:
                raise AslRuntimeError(
                    f"line {line}: 一定の値だけのリストを"
                    f"横軸にした{name}は求められません"
                )
            paired = self._sum_statistic(
                (item - mean) * (pair - other_mean)
                for item, pair in zip(target, other, strict=True)
            )
            slope = paired / spread
            if name == "linear_slope":
                return self._finite_statistic(slope, line)
            if name == "linear_intercept":
                return self._finite_statistic(
                    other_mean - slope * mean, line
                )
            # 📈 縦軸が一定なら直線はその値にぴったり重なる
            # ため、当てはまりは 1 とする。それ以外は相関の
            # 2 乗で、0 から 1 の範囲に収まる。
            total = self._sum_statistic(
                (pair - other_mean) ** 2 for pair in other
            )
            if total == 0:
                return 1.0
            result = paired * paired / (spread * total)
            return max(
                0.0,
                min(1.0, self._finite_statistic(result, line)),
            )
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None

    def _pooled_statistics(
        self,
        name: str,
        target: list[int | float],
        other: list[int | float],
        line: int,
    ) -> int | float:
        # 📈 2 つの集まりのばらつきを 1 つにまとめた標準偏差と、
        # 平均の差をそれで割った効果量（正なら 1 つ目の平均が
        # 大きい）。長さは違っていてもよい。
        try:
            mean = self._sum_statistic(target) / len(target)
            other_mean = self._sum_statistic(other) / len(other)
            squared = self._sum_statistic(
                (item - mean) ** 2 for item in target
            ) + self._sum_statistic((item - other_mean) ** 2 for item in other)
            pooled = math.sqrt(
                squared / (len(target) + len(other) - 2)
            )
            if name == "pooled_standard_deviation":
                return self._finite_statistic(pooled, line)
            if pooled == 0:
                # 📈 どちらも一定の値だけなら、平均が同じときは
                # 差が無いので 0、違うときは割る数が無く
                # 求められない。
                if mean == other_mean:
                    return 0.0
                raise AslRuntimeError(
                    f"line {line}: ばらつきの無いリスト同士の"
                    f"{name} は求められません"
                )
            effect = (mean - other_mean) / pooled
            if name == "hedges_g":
                # 📈 要素数が少ないときの偏りを補正した効果量。
                # cohens_d より少し小さく、要素数が増えるほど
                # 近づく。
                effect *= 1 - 3 / (
                    4 * (len(target) + len(other)) - 9
                )
            return self._finite_statistic(effect, line)
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None

    def _kendall_tau(
        self,
        target: list[int | float],
        other: list[int | float],
        line: int,
    ) -> int | float:
        # 📈 2 つの値の組ごとに大小の向きがそろうかを見る
        # 順位相関（tau-b）。-1 から 1 の範囲で、同点の組は
        # そろったとも逆とも数えず、分母で割り引く。どちらか
        # が全部同点なら求められない。組の数が膨らみすぎる
        # 場合は知らせる。
        if len(target) < 2:
            raise AslRuntimeError(
                f"line {line}: kendall_tau には "
                "2 個以上の数値が必要です"
            )
        if len(target) * (len(target) - 1) // 2 > 1000000:
            raise AslRuntimeError(
                f"line {line}: kendall_tau の要素数が"
                "多すぎます"
            )
        concordant = 0
        discordant = 0
        tied_target = 0
        tied_other = 0
        for first in range(len(target)):
            for second in range(first + 1, len(target)):
                target_order = (target[first] > target[second]) - (
                    target[first] < target[second]
                )
                other_order = (other[first] > other[second]) - (
                    other[first] < other[second]
                )
                if target_order == 0 and other_order == 0:
                    continue
                if target_order == 0:
                    tied_target += 1
                elif other_order == 0:
                    tied_other += 1
                elif target_order == other_order:
                    concordant += 1
                else:
                    discordant += 1
        pairs = concordant + discordant
        denominator = math.sqrt(
            (pairs + tied_target) * (pairs + tied_other)
        )
        if denominator == 0:
            raise AslRuntimeError(
                f"line {line}: 一定の値だけのリストを含む"
                "kendall_tau は求められません"
            )
        result = (concordant - discordant) / denominator
        return max(-1.0, min(1.0, result))

    def _distribution_distance(
        self,
        name: str,
        target: list[int | float],
        other: list[int | float],
        line: int,
    ) -> int | float:
        # 📈 2 つの集まりの分布の離れ具合。長さは違っていて
        # よい。kolmogorov_smirnov_statistic は累積割合の
        # 差の最大（0 から 1）、wasserstein_distance は
        # 累積割合の差を値の幅で積み上げた距離で、同じ
        # 分布ならどちらも 0。
        points = sorted(set(target) | set(other))
        try:
            if name == "kolmogorov_smirnov_statistic":
                return max(
                    abs(
                        self._sum_statistic(
                            1
                            for item in target
                            if item <= point
                        )
                        / len(target)
                        - self._sum_statistic(
                            1
                            for item in other
                            if item <= point
                        )
                        / len(other)
                    )
                    for point in points
                )
            total = 0.0
            for position in range(len(points) - 1):
                point = points[position]
                difference = abs(
                    self._sum_statistic(
                        1 for item in target if item <= point
                    )
                    / len(target)
                    - self._sum_statistic(
                        1 for item in other if item <= point
                    )
                    / len(other)
                )
                total += difference * (
                    points[position + 1] - point
                )
            return self._finite_statistic(total, line)
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None

    def _group_rank_statistics(
        self,
        name: str,
        target: list[int | float],
        other: list[int | float],
        line: int,
    ) -> int | float:
        # 📈 2 つの集まりの全ての組み合わせで大小を比べる。
        # mann_whitney_u は 1 つ目の値が大きい組み合わせの
        # 数（同じ値の組み合わせは 0.5 と数える）。
        # cliffs_delta は大きい組み合わせと小さい組み合わせ
        # の差の割合で、-1 から 1 の範囲。長さは違っていて
        # もよい。組み合わせが膨らみすぎる場合は知らせる。
        if len(target) * len(other) > 1000000:
            raise AslRuntimeError(
                f"line {line}: {name} の要素数が多すぎます"
            )
        greater = 0
        less = 0
        equal = 0
        for item in target:
            for pair in other:
                if item > pair:
                    greater += 1
                elif item < pair:
                    less += 1
                else:
                    equal += 1
        if name == "mann_whitney_u":
            return greater + equal / 2
        if name == "common_language_effect_size":
            # 📈 1 つ目から無作為に選んだ値が 2 つ目より
            # 大きい割合（同じ値は半分と数える）。0 から 1。
            return (greater + equal / 2) / (
                len(target) * len(other)
            )
        return (greater - less) / (len(target) * len(other))

    def _vector_statistics(
        self,
        name: str,
        target: list[int | float],
        other: list[int | float],
        line: int,
    ) -> int | float:
        # 📈 位置ごとに対応付けた 2 つのリストの内積・距離・
        # 向きの近さ。cosine_similarity は -1 から 1 の範囲で、
        # どちらかが全部 0 なら向きを決められない。
        try:
            if name == "dot_product":
                return self._finite_statistic(
                    self._sum_statistic(
                        item * pair
                        for item, pair in zip(
                            target, other, strict=True
                        )
                    ),
                    line,
                )
            if name == "manhattan_distance":
                return self._finite_statistic(
                    self._sum_statistic(
                        abs(item - pair)
                        for item, pair in zip(
                            target, other, strict=True
                        )
                    ),
                    line,
                )
            if name == "chebyshev_distance":
                # 📈 位置ごとの差の絶対値のうち一番大きいもの。
                return self._finite_statistic(
                    max(
                        abs(item - pair)
                        for item, pair in zip(
                            target, other, strict=True
                        )
                    ),
                    line,
                )
            if name == "euclidean_distance":
                return self._finite_statistic(
                    math.sqrt(
                        self._sum_statistic(
                            (item - pair) ** 2
                            for item, pair in zip(
                                target, other, strict=True
                            )
                        )
                    ),
                    line,
                )
            target_length = math.sqrt(
                self._sum_statistic(item * item for item in target)
            )
            other_length = math.sqrt(
                self._sum_statistic(item * item for item in other)
            )
            if target_length == 0 or other_length == 0:
                raise AslRuntimeError(
                    f"line {line}: 全部 0 のリストを含む"
                    "cosine_similarity は求められません"
                )
            result = (
                self._sum_statistic(
                    item * pair
                    for item, pair in zip(
                        target, other, strict=True
                    )
                )
                / target_length
                / other_length
            )
            # 📈 丸め誤差で範囲をわずかに超えたら端へ寄せる。
            return max(
                -1.0,
                min(1.0, self._finite_statistic(result, line)),
            )
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None

    def _gamma_correlation(
        self,
        target: list[int | float],
        other: list[int | float],
        line: int,
    ) -> int | float:
        # 📈 2 つの値の組ごとに大小の向きがそろうかを見る
        # 順位相関（グッドマンとクラスカルのガンマ）。
        # kendall_tau と違い同点の組は数えず、そろった組と
        # 逆の組だけの割合で決める。-1 から 1 の範囲。
        if len(target) < 2:
            raise AslRuntimeError(
                f"line {line}: gamma_correlation には "
                "2 個以上の数値が必要です"
            )
        if len(target) * (len(target) - 1) // 2 > 1000000:
            raise AslRuntimeError(
                f"line {line}: gamma_correlation の要素数が"
                "多すぎます"
            )
        concordant = 0
        discordant = 0
        for first in range(len(target)):
            for second in range(first + 1, len(target)):
                target_order = (target[first] > target[second]) - (
                    target[first] < target[second]
                )
                other_order = (other[first] > other[second]) - (
                    other[first] < other[second]
                )
                if target_order == 0 or other_order == 0:
                    continue
                if target_order == other_order:
                    concordant += 1
                else:
                    discordant += 1
        if concordant + discordant == 0:
            raise AslRuntimeError(
                f"line {line}: 同点でない組の無いリスト同士の"
                "gamma_correlation は求められません"
            )
        result = (concordant - discordant) / (
            concordant + discordant
        )
        return max(-1.0, min(1.0, result))

    def _theil_sen_slope(
        self,
        target: list[int | float],
        other: list[int | float],
        line: int,
    ) -> int | float:
        # 📈 2 点ずつの組から求めた傾きの中央値。最小二乗法
        # の linear_slope と違い、外れ値に引っ張られにくい。
        # 横軸が同じ組は傾きを決められないので数えない。
        if len(target) < 2:
            raise AslRuntimeError(
                f"line {line}: theil_sen_slope には "
                "2 個以上の数値が必要です"
            )
        if len(target) * (len(target) - 1) // 2 > 1000000:
            raise AslRuntimeError(
                f"line {line}: theil_sen_slope の要素数が"
                "多すぎます"
            )
        try:
            slopes = sorted(
                (other[second] - other[first])
                / (target[second] - target[first])
                for first in range(len(target))
                for second in range(first + 1, len(target))
                if target[second] != target[first]
            )
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None
        if not slopes:
            raise AslRuntimeError(
                f"line {line}: 一定の値だけのリストを"
                "横軸にしたtheil_sen_slopeは求められません"
            )
        return self._finite_statistic(
            self._percentile_value(slopes, 50, line), line
        )

    def _minkowski_distance(
        self,
        target: list[int | float],
        other_value: object,
        exponent: object,
        line: int,
    ) -> int | float:
        # 📈 位置ごとの差の絶対値を指数乗して合計し、
        # 指数乗根を取った距離。指数 1 で
        # manhattan_distance、2 で euclidean_distance と
        # 一致し、大きくするほど chebyshev_distance に
        # 近づく。一番大きい差で割ってから計算し、途中で
        # あふれにくくする。
        other = self._require_numeric_list(
            other_value, line, "minkowski_distance"
        )
        if len(target) != len(other):
            raise AslRuntimeError(
                f"line {line}: minkowski_distance の 2 つの"
                "リストは同じ長さにしてください"
            )
        if not _is_number(exponent) or (
            isinstance(exponent, float)
            and not math.isfinite(exponent)
        ):
            raise AslRuntimeError(
                f"line {line}: minkowski_distance の指数は"
                "有限の数値で書いてください"
            )
        if exponent < 1:
            raise AslRuntimeError(
                f"line {line}: minkowski_distance の指数は "
                "1 以上で書いてください"
            )
        try:
            differences = [
                abs(item - pair)
                for item, pair in zip(target, other, strict=True)
            ]
            largest = max(differences)
            if largest == 0:
                return 0.0
            scaled = self._sum_statistic(
                (difference / largest) ** exponent
                for difference in differences
            )
            return self._finite_statistic(
                largest * scaled ** (1 / exponent), line
            )
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None

    def _glass_delta(
        self,
        target: list[int | float],
        other: list[int | float],
        line: int,
    ) -> int | float:
        # 📈 平均の差を 2 つ目（対照群）の標本標準偏差で
        # 割った効果量。正なら 1 つ目の平均が大きい。
        # 長さは違っていてもよいが、対照群はばらつきを
        # 決めるため 2 個以上が必要。
        if len(other) < 2:
            raise AslRuntimeError(
                f"line {line}: glass_delta の 2 つ目の"
                "リストには 2 個以上の数値が必要です"
            )
        try:
            mean = self._sum_statistic(target) / len(target)
            other_mean = self._sum_statistic(other) / len(other)
            deviation = math.sqrt(
                self._sum_statistic(
                    (item - other_mean) ** 2 for item in other
                )
                / (len(other) - 1)
            )
            if deviation == 0:
                # 📈 対照群が一定の値だけなら、平均が同じ
                # ときは差が無いので 0、違うときは割る数が
                # 無く求められない。
                if mean == other_mean:
                    return 0.0
                raise AslRuntimeError(
                    f"line {line}: ばらつきの無い対照群との"
                    "glass_delta は求められません"
                )
            return self._finite_statistic(
                (mean - other_mean) / deviation, line
            )
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None

    def _linear_predict(
        self,
        target: list[int | float],
        other_value: object,
        value: object,
        line: int,
    ) -> int | float:
        # 📈 回帰直線（linear_slope / linear_intercept と同じ
        # 直線）で、横軸の値に対する縦軸の予測値を返す。
        other = self._require_numeric_list(
            other_value, line, "linear_predict"
        )
        if len(target) != len(other):
            raise AslRuntimeError(
                f"line {line}: linear_predict の 2 つのリストは"
                "同じ長さにしてください"
            )
        if not _is_number(value) or (
            isinstance(value, float) and not math.isfinite(value)
        ):
            raise AslRuntimeError(
                f"line {line}: linear_predict の値は"
                "有限の数値で書いてください"
            )
        if len(target) < 2:
            raise AslRuntimeError(
                f"line {line}: linear_predict には "
                "2 個以上の数値が必要です"
            )
        try:
            mean = self._sum_statistic(target) / len(target)
            other_mean = self._sum_statistic(other) / len(other)
            spread = self._sum_statistic((item - mean) ** 2 for item in target)
            if spread == 0:
                raise AslRuntimeError(
                    f"line {line}: 一定の値だけのリストを"
                    "横軸にしたlinear_predictは求められません"
                )
            paired = self._sum_statistic(
                (item - mean) * (pair - other_mean)
                for item, pair in zip(target, other, strict=True)
            )
            slope = paired / spread
            return self._finite_statistic(
                other_mean + slope * (value - mean), line
            )
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None

    @staticmethod
    def _percentile_value(
        ordered: list[int | float],
        percent: int | float,
        line: int,
    ) -> int | float:
        # 📈 並び替えたリストの百分位数。位置は
        # （要素数 - 1）× 百分位 ÷ 100 で、要素と要素の間は
        # 線形補間する。ちょうど要素の上ならその要素そのもの
        # （整数なら整数のまま）を返す。0 は最小値、100 は
        # 最大値になる。
        position = (len(ordered) - 1) * percent / 100
        lower = math.floor(position)
        fraction = position - lower
        if fraction == 0 or ordered[lower] == ordered[lower + 1]:
            # 📈 隣り合う要素が同じ値なら、補間してもその値。
            return ordered[lower]
        try:
            result = ordered[lower] + fraction * (
                ordered[lower + 1] - ordered[lower]
            )
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None
        if isinstance(result, float) and not math.isfinite(result):
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            )
        return result

    # 📌 辞書とリストの拡充（Phase 30 / 36）
    def _collection_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の結合・絞り込みと、リストの変換・絞り込み。
        # push / pop / remove と違い、どれも元の辞書・リストは
        # 変えず、新しい辞書・リストや値を返す。中身の値は
        # 添字で取り出すのと同じく参照で受け渡す。無いキーや
        # 形の違う要素は、黙って飛ばさず行番号付き日本語エラー
        # にする（書き間違いに気付けるようにするため）。
        if name in (
            "map_list",
            "filter_list_type",
            "partition_value",
            "split_at",
            "windows",
            "concat_lists",
            "interleave",
            "transpose",
            "unzip_lists",
            "enumerate_list",
            "cumulative_sum",
            "differences",
        ):
            return self._list_expansion3_builtin(name, values, line)
        if name in (
            "dedupe_adjacent",
            "runs_of",
            "split_by_value",
            "indices_of",
            "starts_with_list",
            "ends_with_list",
            "common_prefix",
            "common_suffix",
            "move_to_front",
            "move_to_back",
            "insert_sorted",
            "is_sorted_list",
            "pair_up",
        ):
            return self._list_expansion4_builtin(name, values, line)
        if name in (
            "take_while_value",
            "drop_while_value",
            "every_nth",
            "pad_start_list",
            "pad_end_list",
            "remove_range",
            "insert_list_at",
            "arg_min",
            "arg_max",
            "longest_run",
            "all_equal",
            "prefixes",
            "flatten_deep",
        ):
            return self._list_expansion5_builtin(name, values, line)
        if name in (
            "suffixes",
            "take_last",
            "drop_last",
            "take_until_value",
            "drop_until_value",
            "repeat_list",
            "replace_range",
            "count_distinct",
            "mode_value",
            "least_common_value",
            "value_ratio",
            "is_palindrome_list",
            "contains_sublist",
        ):
            return self._list_expansion6_builtin(name, values, line)
        if name in (
            "index_of_sublist",
            "last_index_of_sublist",
            "count_sublist",
            "replace_sublist",
            "remove_sublist",
            "duplicate_values",
            "singleton_values",
            "values_with_count",
            "has_duplicates",
            "all_distinct",
            "adjacent_pairs",
            "expand_runs",
            "nth_from_end",
        ):
            return self._list_expansion7_builtin(name, values, line)
        if name in (
            "remove_last_value",
            "replace_first_value",
            "replace_last_value",
            "trim_start_value",
            "trim_end_value",
            "group_consecutive",
            "split_into",
            "windows_with_step",
            "run_lengths",
            "run_values",
            "count_common",
            "is_subset",
            "is_disjoint",
        ):
            return self._list_expansion8_builtin(name, values, line)
        if name in (
            "take_at_indices",
            "drop_at_indices",
            "replace_at_indices",
            "move_element",
            "remove_values",
            "keep_values",
            "count_runs",
            "longest_run_length",
            "shortest_run_length",
            "most_common_values",
            "least_common_values",
            "zip_longest_lists",
            "transpose_padded",
        ):
            return self._list_expansion9_builtin(name, values, line)
        if name in (
            "swap_elements",
            "reverse_range",
            "center_elements",
            "count_inversions",
            "longest_ascending_run",
            "longest_descending_run",
            "split_ascending_runs",
            "split_descending_runs",
            "count_ascending_pairs",
            "count_descending_pairs",
            "count_equal_pairs",
            "adjacent_sums",
            "adjacent_products",
        ):
            return self._list_expansion10_builtin(name, values, line)
        if name in (
            "first_half",
            "second_half",
            "even_index_elements",
            "odd_index_elements",
            "local_maxima",
            "local_minima",
            "remove_min_element",
            "remove_max_element",
            "sort_range",
            "rotate_range",
            "adjacent_ratios",
            "count_sign_changes",
            "count_between",
        ):
            return self._list_expansion11_builtin(name, values, line)
        if name == "range_list":
            return self._range_list_builtin(values, line)
        if name == "repeat_value":
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 0:
                raise AslRuntimeError(
                    f"line {line}: repeat_value の個数は "
                    "0 以上で書いてください"
                )
            if count > _LIST_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: repeat_value の結果は "
                    f"{_LIST_RESULT_LIMIT} 個までです"
                )
            # 🧺 同じ値を繰り返す。中身がリスト・辞書なら、
            # 添字で取り出すのと同じく参照で受け渡す。
            return [values[0]] * count
        if name in (
            "merge_dicts",
            "get_or",
            "pick",
            "omit",
            "entries",
        ):
            return self._dict_expansion_builtin(name, values, line)
        if name == "from_entries":
            return self._from_entries_builtin(values[0], line)
        if name in (
            "map_values",
            "filter_type",
            "keep_value",
            "drop_value",
            "invert_dict",
            "rename_keys",
            "fill_defaults",
            "get_path",
            "get_path_or",
            "has_value",
            "keys_with_value",
            "zip_dict",
            "sort_dict_by_key",
            "sort_dict_by_value",
        ):
            return self._dict_expansion2_builtin(name, values, line)
        if name in (
            "sum_values",
            "average_values",
            "min_entry",
            "max_entry",
            "type_counts",
            "common_keys",
            "diff_keys",
            "changed_keys",
            "deep_merge",
            "flatten_dict",
            "prefix_keys",
            "scale_values",
        ):
            return self._dict_expansion3_builtin(name, values, line)
        if name in (
            "map_keys",
            "suffix_keys",
            "strip_key_prefix",
            "unflatten_dict",
            "value_counts",
            "median_values",
            "product_values",
            "top_entries",
            "bottom_entries",
            "has_path",
            "set_path",
            "remove_path",
            "dict_diff",
        ):
            return self._dict_expansion4_builtin(name, values, line)
        if name in (
            "reverse_dict",
            "take_entries",
            "drop_entries",
            "filter_key_prefix",
            "filter_key_suffix",
            "strip_key_suffix",
            "keys_by_value",
            "add_dicts",
            "subtract_dicts",
            "normalize_values",
            "range_values",
            "variance_values",
            "stddev_values",
        ):
            return self._dict_expansion5_builtin(name, values, line)
        if name in (
            "take_last_entries",
            "drop_last_entries",
            "first_entry",
            "last_entry",
            "entry_at",
            "filter_key_contains",
            "dict_from_keys",
            "multiply_dicts",
            "clamp_values",
            "round_values",
            "cumulative_values",
            "rank_values",
            "distinct_values",
        ):
            return self._dict_expansion6_builtin(name, values, line)
        if name in (
            "keys_with_type",
            "entry_with_value",
            "last_entry_with_value",
            "count_entries_with_value",
            "has_duplicate_values",
            "swap_keys",
            "move_key",
            "rotate_entries",
            "sort_dict_by_key_length",
            "divide_dicts",
            "filter_value_range",
            "geometric_mean_values",
            "harmonic_mean_values",
        ):
            return self._dict_expansion7_builtin(name, values, line)
        if name in (
            "keys_starting_with",
            "keys_ending_with",
            "keys_containing",
            "rename_key",
            "put_if_absent",
            "replace_dict_value",
            "drop_type",
            "sort_dict_by_value_length",
            "key_length_counts",
            "longest_key",
            "shortest_key",
            "sum_squares_values",
            "root_mean_square_values",
        ):
            return self._dict_expansion8_builtin(name, values, line)
        if name in (
            "slice_entries",
            "split_entries",
            "chunk_entries",
            "keys_above_value",
            "keys_below_value",
            "remove_empty_values",
            "fill_missing_keys",
            "group_keys_by_type",
            "increment_values",
            "value_length_counts",
            "total_value_length",
            "longest_value_key",
            "shortest_value_key",
        ):
            return self._dict_expansion9_builtin(name, values, line)
        if name in (
            "keys_at_least_value",
            "keys_at_most_value",
            "center_entries",
            "every_nth_entry",
            "reverse_range_entries",
            "wrap_values",
            "negate_values",
            "absolute_values",
            "reciprocal_values",
            "count_positive_values",
            "count_negative_values",
            "count_zero_values",
            "average_value_length",
        ):
            return self._dict_expansion10_builtin(name, values, line)
        if name in (
            "first_half_entries",
            "second_half_entries",
            "even_index_entries",
            "odd_index_entries",
            "remove_min_entry",
            "remove_max_entry",
            "sort_range_entries",
            "rotate_range_entries",
            "keys_between_values",
            "count_values_between",
            "square_values",
            "sqrt_values",
            "sign_values",
        ):
            return self._dict_expansion11_builtin(name, values, line)
        target = self._require_list(values[0], line, name)
        if name in ("first", "last"):
            if not target:
                raise AslRuntimeError(
                    f"line {line}: 空のリストの{name}は"
                    "取り出せません"
                )
            return target[0] if name == "first" else target[-1]
        if name in ("take", "drop"):
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の個数は "
                    "0 以上で書いてください"
                )
            # 🧺 要素数より多く指定したら、ある分だけを返す
            # （take は全部、drop は空のリスト）。
            if name == "take":
                return list(target[:count])
            return list(target[count:])
        if name == "flatten":
            # 🧺 1 段だけ平らにする。要素がリストでなければ
            # 形の違いとして知らせる（黙ってそのまま残さない）。
            flattened: list[object] = []
            for index, item in enumerate(target, start=1):
                if not isinstance(item, list):
                    raise AslRuntimeError(
                        f"line {line}: flatten の {index} 番目は"
                        "リストで書いてください"
                    )
                flattened.extend(item)
            return flattened
        if name == "chunk":
            size = self._require_integer(
                values[1], line, name, "大きさ"
            )
            if size < 1:
                raise AslRuntimeError(
                    f"line {line}: chunk の大きさは "
                    "1 以上で書いてください"
                )
            return [
                list(target[start : start + size])
                for start in range(0, len(target), size)
            ]
        if name == "zip_lists":
            other = self._require_list(values[1], line, name)
            if len(target) != len(other):
                raise AslRuntimeError(
                    f"line {line}: zip_lists の 2 つのリストは"
                    "同じ長さで書いてください"
                    f"（{len(target)} 個と {len(other)} 個です）"
                )
            return [
                [left, right]
                for left, right in zip(target, other, strict=True)
            ]
        if name == "rotate":
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if not target:
                return []
            # 🧺 正の数は末尾の要素を先頭へ回す右回転、負の数は
            # その逆。要素数以上の回転は一周分を読み飛ばす。
            shift = count % len(target)
            if shift == 0:
                return list(target)
            return list(target[-shift:]) + list(target[:-shift])
        if name in ("insert_at", "remove_at", "replace_at"):
            position = self._list_position(
                values[1],
                len(target),
                line,
                name,
                allow_end=name == "insert_at",
            )
            result = list(target)
            if name == "insert_at":
                # 🧺 位置は 0 始まりで、要素数と同じ位置なら
                # 末尾へ足す（push と同じ結果になる）。
                result.insert(position, values[2])
            elif name == "remove_at":
                del result[position]
            else:
                result[position] = values[2]
            return result
        if name == "swap_at":
            first = self._list_position(
                values[1], len(target), line, name
            )
            second = self._list_position(
                values[2], len(target), line, name
            )
            result = list(target)
            result[first], result[second] = (
                result[second],
                result[first],
            )
            return result
        if name in (
            "remove_value",
            "replace_value",
            "count_value",
            "last_index_of",
        ):
            # 🧺 値の比べ方は == と同じ（入れ子は中身で比べ、
            # 1 と 1.0 は同じ、1 と true は別）。
            positions = [
                position
                for position, item in enumerate(target)
                if self._equal(item, values[1], set())
            ]
            if name == "count_value":
                return len(positions)
            if name == "last_index_of":
                # 🧺 最後に見つかった位置（0 始まり）。無ければ
                # index_of と同じく -1 を返す。
                return positions[-1] if positions else -1
            if not positions:
                raise AslRuntimeError(
                    f"line {line}: {name} の値は"
                    "リストにありません"
                )
            result = list(target)
            if name == "remove_value":
                # 🧺 最初に見つかった 1 個だけを取り除く。
                del result[positions[0]]
            else:
                # 🧺 見つかった全部を新しい値へ置き換える。
                for position in positions:
                    result[position] = values[2]
            return result
        if name == "slice_list":
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(
                values[2], line, name, "終了位置"
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: slice_list の開始位置は "
                    "0 以上で書いてください"
                )
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: slice_list の開始位置は"
                    "終了位置以下で書いてください"
                )
            if end > len(target):
                raise AslRuntimeError(
                    f"line {line}: slice_list の終了位置 {end} は"
                    f"範囲外です（要素は {len(target)} 個です）"
                )
            # 🧺 終了位置の要素は含めない（文字列の slice と
            # 同じ流儀）。take / drop と違い、範囲外は知らせる。
            return list(target[start:end])
        # 🧺 pluck は辞書のリストから、同じキーの値を順に集める。
        key = self._require_key(values[1], line, name)
        plucked: list[object] = []
        for item in target:
            if not isinstance(item, dict):
                raise AslRuntimeError(
                    f"line {line}: pluck できるのは"
                    "辞書だけのリストです"
                )
            if key not in item:
                raise AslRuntimeError(
                    f"line {line}: キー '{key}' は辞書にありません"
                )
            plucked.append(item[key])
        return plucked

    # 📌 リストの拡充 3（Phase 47）
    def _list_expansion3_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧺 変換・分割・結合まわり。どれも元のリストは変えず、
        # 新しいリストを返す。中身の値は添字で取り出すのと
        # 同じく参照で受け渡す。形の違う入力は黙って飛ばさず、
        # 何番目か分かる行番号付き日本語エラーにする。
        if name == "concat_lists":
            result: list[object] = []
            for index, value in enumerate(values, start=1):
                if not isinstance(value, list):
                    raise AslRuntimeError(
                        f"line {line}: concat_lists の {index} 番目は"
                        "リストで書いてください"
                    )
                result.extend(value)
                if len(result) > _LIST_RESULT_LIMIT:
                    raise AslRuntimeError(
                        f"line {line}: concat_lists の結果は "
                        f"{_LIST_RESULT_LIMIT} 個までです"
                    )
            return result
        target = self._require_list(values[0], line, name)
        if name == "map_list":
            return self._map_list_builtin(target, values[1], line)
        if name == "filter_list_type":
            type_name = values[1]
            if type_name not in (
                "数値",
                "文字列",
                "真偽値",
                "リスト",
                "辞書",
            ):
                raise AslRuntimeError(
                    f"line {line}: filter_list_type の型は \"数値\" / "
                    "\"文字列\" / \"真偽値\" / \"リスト\" / \"辞書\" の"
                    "どれかで書いてください"
                )
            return [
                item
                for item in target
                if self._type_builtin("type_of", item) == type_name
            ]
        if name == "partition_value":
            # 🧺 値の比べ方は == と同じ。合うものと合わないものを
            # それぞれ元の順のまま、2 つのリストで返す。
            matched: list[object] = []
            rest: list[object] = []
            for item in target:
                if self._equal(item, values[1], set()):
                    matched.append(item)
                else:
                    rest.append(item)
            return [matched, rest]
        if name == "split_at":
            position = self._require_integer(
                values[1], line, name, "位置"
            )
            if position < 0 or position > len(target):
                raise AslRuntimeError(
                    f"line {line}: split_at の位置 {position} は"
                    f"範囲外です（要素は {len(target)} 個です）"
                )
            # 🧺 位置の要素は後ろ側に入る。0 なら前が空、
            # 要素数と同じなら後ろが空になる。
            return [list(target[:position]), list(target[position:])]
        if name == "windows":
            size = self._require_integer(
                values[1], line, name, "大きさ"
            )
            if size < 1:
                raise AslRuntimeError(
                    f"line {line}: windows の大きさは "
                    "1 以上で書いてください"
                )
            # 🧺 1 つずつずらした窓。大きさが要素数より多ければ
            # 窓は作れないので空のリストになる。
            return [
                list(target[start : start + size])
                for start in range(len(target) - size + 1)
            ]
        if name == "interleave":
            other = self._require_list(values[1], line, name)
            result = []
            for index in range(max(len(target), len(other))):
                if index < len(target):
                    result.append(target[index])
                if index < len(other):
                    result.append(other[index])
            return result
        if name == "transpose":
            rows: list[list] = []
            width = None
            for index, item in enumerate(target, start=1):
                if not isinstance(item, list):
                    raise AslRuntimeError(
                        f"line {line}: transpose の {index} 番目は"
                        "リストで書いてください"
                    )
                if width is None:
                    width = len(item)
                elif len(item) != width:
                    raise AslRuntimeError(
                        f"line {line}: transpose の行の長さは"
                        f"そろえて書いてください（1 番目は {width} 個、"
                        f"{index} 番目は {len(item)} 個です）"
                    )
                rows.append(item)
            if not rows or width == 0:
                return []
            return [
                [row[column] for row in rows]
                for column in range(width)
            ]
        if name == "unzip_lists":
            # 🧺 zip_lists の逆向き。要素は 2 個のリストで、
            # 1 つ目同士・2 つ目同士をそれぞれ集める。
            lefts: list[object] = []
            rights: list[object] = []
            for index, item in enumerate(target, start=1):
                if not isinstance(item, list) or len(item) != 2:
                    raise AslRuntimeError(
                        f"line {line}: unzip_lists の {index} 番目は"
                        "2 個のリストで書いてください"
                    )
                lefts.append(item[0])
                rights.append(item[1])
            return [lefts, rights]
        if name == "enumerate_list":
            # 🧺 entries と同じく、組は辞書で表す。番号は
            # 添字と同じ 0 始まり。
            return [
                {"index": index, "value": item}
                for index, item in enumerate(target)
            ]
        # 🧺 ここから先は累積和と隣との差。要素は数値だけ
        # （真偽値は除く）で、有限でない数値は受け付けない。
        for item in target:
            if not _is_number(item):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "数値だけのリストです"
                )
            if isinstance(item, float) and not math.isfinite(item):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "有限の数値だけのリストです"
                )
        try:
            if name == "cumulative_sum":
                totals: list[int | float] = []
                running: int | float = 0
                for item in target:
                    running = running + item
                    if isinstance(running, float) and not math.isfinite(
                        running
                    ):
                        raise AslRuntimeError(
                            f"line {line}: 計算結果が大きすぎます"
                        )
                    totals.append(running)
                return totals
            differences = [
                target[index + 1] - target[index]
                for index in range(len(target) - 1)
            ]
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None
        for difference in differences:
            if isinstance(difference, float) and not math.isfinite(
                difference
            ):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
        return differences

    def _map_list_builtin(
        self, target: list, operation: object, line: int
    ) -> list[object]:
        # 🧺 変換は map_values と同じく名前で指定する。text /
        # number は同名の組み込みと同じ変換、upper / lower /
        # trim は文字列だけ、abs / negate は数値だけが対象。
        # 変換できない要素は、何番目か分かる形で知らせる。
        if operation not in (
            "text",
            "number",
            "upper",
            "lower",
            "trim",
            "abs",
            "negate",
        ):
            raise AslRuntimeError(
                f"line {line}: map_list の変換は \"text\" / "
                "\"number\" / \"upper\" / \"lower\" / \"trim\" / "
                "\"abs\" / \"negate\" のどれかで書いてください"
            )
        result: list[object] = []
        for index, item in enumerate(target, start=1):
            if operation == "text":
                result.append(self._display(item))
            elif operation == "number":
                try:
                    result.append(self._to_number(item, line))
                except AslRuntimeError:
                    raise AslRuntimeError(
                        f"line {line}: map_list の {index} 番目を"
                        "数値に変換できません"
                    ) from None
            elif operation in ("upper", "lower", "trim"):
                if not isinstance(item, str):
                    raise AslRuntimeError(
                        f"line {line}: map_list の {index} 番目は"
                        "文字列で書いてください"
                    )
                if operation == "upper":
                    result.append(item.upper())
                elif operation == "lower":
                    result.append(item.lower())
                else:
                    result.append(item.strip())
            else:
                if not _is_number(item):
                    raise AslRuntimeError(
                        f"line {line}: map_list の {index} 番目は"
                        "数値で書いてください"
                    )
                result.append(abs(item) if operation == "abs" else -item)
        return result

    # 📌 リストの拡充 4（Phase 58）
    def _list_expansion4_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧺 変換・分割・検索まわり。元のリストは変えず、新しい
        # リストや値を返す。値の比べ方は == と同じ（入れ子は
        # 中身で比べ、1 と 1.0 は同じ、1 と true は別）。
        target = self._require_list(values[0], line, name)
        if name == "dedupe_adjacent":
            # 🧺 隣り合って同じ値が続く分だけを 1 個に圧縮する。
            # 離れた場所の同じ値は残る（unique との違い）。
            result: list[object] = []
            for item in target:
                if not result or not self._equal(
                    result[-1], item, set()
                ):
                    result.append(item)
            return result
        if name == "runs_of":
            # 🧺 同じ値の連続を [値, 個数] の組のリストにする。
            runs: list[object] = []
            for item in target:
                if runs and self._equal(runs[-1][0], item, set()):
                    runs[-1][1] += 1
                else:
                    runs.append([item, 1])
            return runs
        if name == "split_by_value":
            # 🧺 区切りの値の場所で分け、区切り自体は除く。
            # 先頭・末尾・連続した区切りの前後には空のリストが
            # 残る（文字列の分割と同じ流儀）。空のリストは
            # 空のリスト 1 個のリストになる。
            groups: list[object] = [[]]
            for item in target:
                if self._equal(item, values[1], set()):
                    groups.append([])
                else:
                    groups[-1].append(item)
            return groups
        if name == "indices_of":
            # 🧺 値が現れる位置（0 始まり）をすべて返す。
            # 無ければ空のリスト（index_of の -1 とは違う）。
            return [
                position
                for position, item in enumerate(target)
                if self._equal(item, values[1], set())
            ]
        if name in ("starts_with_list", "ends_with_list"):
            other = self._require_list(values[1], line, name)
            if len(other) > len(target):
                return False
            # 🧺 空のリストは先頭・末尾のどちらにも一致する。
            part = (
                target[: len(other)]
                if name == "starts_with_list"
                else target[len(target) - len(other) :]
            )
            return all(
                self._equal(left, right, set())
                for left, right in zip(part, other, strict=True)
            )
        if name in ("common_prefix", "common_suffix"):
            # 🧺 リストのリストに共通する先頭・末尾の部分を
            # 返す。要素は最初のリストのものをそのまま返す。
            # 空のリストを渡したら空のリスト。
            lists: list[list[object]] = []
            for index, item in enumerate(target, start=1):
                if not isinstance(item, list):
                    raise AslRuntimeError(
                        f"line {line}: {name} の {index} 番目は"
                        "リストで書いてください"
                    )
                lists.append(item)
            if not lists:
                return []
            shortest = min(len(item) for item in lists)
            count = 0
            while count < shortest:
                if name == "common_prefix":
                    heads = [item[count] for item in lists]
                else:
                    heads = [item[-1 - count] for item in lists]
                if not all(
                    self._equal(heads[0], head, set())
                    for head in heads[1:]
                ):
                    break
                count += 1
            if name == "common_prefix":
                return list(lists[0][:count])
            if count == 0:
                return []
            return list(lists[0][len(lists[0]) - count :])
        if name in ("move_to_front", "move_to_back"):
            position = self._list_position(
                values[1], len(target), line, name
            )
            result = list(target)
            item = result.pop(position)
            if name == "move_to_front":
                result.insert(0, item)
            else:
                result.append(item)
            return result
        if name == "pair_up":
            # 🧺 先頭から 2 個ずつの組に分ける。奇数個なら
            # 最後の組は 1 個だけになる（黙って捨てない）。
            return [
                list(target[start : start + 2])
                for start in range(0, len(target), 2)
            ]
        # 🧺 ここから先は並びの確認と、並んだリストへの挿入。
        # 対象は数値だけか文字列だけのリストで、sort と同じ
        # 流儀。向きは省略・"asc" で小さい順、"desc" で
        # 大きい順。同じ値が並んでいても並んでいるとみなす。
        if name == "is_sorted_list":
            direction = values[1] if len(values) == 2 else "asc"
            if direction not in ("asc", "desc"):
                raise AslRuntimeError(
                    f'line {line}: {name} の向きは "asc" か '
                    '"desc" で書いてください'
                )
            self._require_orderable(target, line, name)
            pairs = zip(target, target[1:], strict=False)
            if direction == "asc":
                return all(left <= right for left, right in pairs)
            return all(left >= right for left, right in pairs)
        # 🧺 insert_sorted は小さい順に並んだリストへ、並びを
        # 保つ位置へ値を入れる。同じ値がある場合はその後ろへ
        # 入る。並んでいないリストは、黙って変な位置へ入れず
        # 知らせる。
        value = values[1]
        if not (_is_number(value) or isinstance(value, str)):
            raise AslRuntimeError(
                f"line {line}: insert_sorted の値は数値か"
                "文字列で書いてください"
            )
        self._require_orderable([*target, value], line, name)
        if any(
            left > right
            for left, right in zip(target, target[1:], strict=False)
        ):
            raise AslRuntimeError(
                f"line {line}: insert_sorted できるのは"
                "小さい順に並んだリストだけです"
            )
        result = list(target)
        position = 0
        while position < len(result) and result[position] <= value:
            position += 1
        result.insert(position, value)
        return result

    # 📌 リストの拡充 5（Phase 69）
    def _list_expansion5_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧺 変換・抽出・集計まわり。元のリストは変えず、
        # 新しいリストや値を返す。値の比べ方は == と同じ
        # （入れ子は中身で比べ、1 と 1.0 は同じ、1 と true は別）。
        target = self._require_list(values[0], line, name)
        if name in ("take_while_value", "drop_while_value"):
            # 🧺 先頭から同じ値が続く分だけを取り出す／落とす。
            # 途中で別の値になったら、後ろに同じ値があっても
            # そこで止まる。
            count = 0
            while count < len(target) and self._equal(
                target[count], values[1], set()
            ):
                count += 1
            if name == "take_while_value":
                return list(target[:count])
            return list(target[count:])
        if name == "every_nth":
            interval = self._require_integer(
                values[1], line, name, "間隔"
            )
            if interval < 1:
                raise AslRuntimeError(
                    f"line {line}: every_nth の間隔は "
                    "1 以上で書いてください"
                )
            start = (
                self._require_integer(
                    values[2], line, name, "開始位置"
                )
                if len(values) == 3
                else 0
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: every_nth の開始位置は "
                    "0 以上で書いてください"
                )
            # 🧺 開始位置が要素数以上なら、取り出すものが無いので
            # 空のリスト（範囲外として知らせない）。
            return list(target[start::interval])
        if name in ("pad_start_list", "pad_end_list"):
            length = self._require_integer(
                values[1], line, name, "長さ"
            )
            if length < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の長さは "
                    "0 以上で書いてください"
                )
            if length > _LIST_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_LIST_RESULT_LIMIT} 個までです"
                )
            # 🧺 すでに指定の長さ以上なら、そのままの写しを返す
            # （切り詰めない）。埋める値は参照で受け渡す。
            if len(target) >= length:
                return list(target)
            padding = [values[2]] * (length - len(target))
            if name == "pad_start_list":
                return padding + list(target)
            return list(target) + padding
        if name == "remove_range":
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(
                values[2], line, name, "終了位置"
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: remove_range の開始位置は "
                    "0 以上で書いてください"
                )
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: remove_range の開始位置は"
                    "終了位置以下で書いてください"
                )
            if end > len(target):
                raise AslRuntimeError(
                    f"line {line}: remove_range の終了位置 {end} は"
                    f"範囲外です（要素は {len(target)} 個です）"
                )
            # 🧺 終了位置の要素は残る（slice_list と同じ流儀）。
            return list(target[:start]) + list(target[end:])
        if name == "insert_list_at":
            position = self._list_position(
                values[1], len(target), line, name, allow_end=True
            )
            other = self._require_list(values[2], line, name)
            if len(target) + len(other) > _LIST_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: insert_list_at の結果は "
                    f"{_LIST_RESULT_LIMIT} 個までです"
                )
            return (
                list(target[:position])
                + list(other)
                + list(target[position:])
            )
        if name in ("arg_min", "arg_max"):
            if not target:
                raise AslRuntimeError(
                    f"line {line}: 空のリストの{name}は"
                    "求められません"
                )
            self._require_orderable(target, line, name)
            # 🧺 同じ値が複数あるときは、最初の位置を返す。
            best = 0
            for position in range(1, len(target)):
                if name == "arg_min":
                    better = target[position] < target[best]
                else:
                    better = target[position] > target[best]
                if better:
                    best = position
            return best
        if name == "longest_run":
            if not target:
                raise AslRuntimeError(
                    f"line {line}: 空のリストのlongest_runは"
                    "求められません"
                )
            # 🧺 同じ長さの連続が複数あるときは、最初のものを
            # [値, 個数] で返す（runs_of と同じ形）。
            best_value = target[0]
            best_count = 1
            current_value = target[0]
            current_count = 1
            for position in range(1, len(target)):
                if self._equal(
                    target[position], target[position - 1], set()
                ):
                    current_count += 1
                else:
                    current_value = target[position]
                    current_count = 1
                if current_count > best_count:
                    best_value = current_value
                    best_count = current_count
            return [best_value, best_count]
        if name == "all_equal":
            # 🧺 空のリストと要素 1 個のリストは、比べる相手が
            # 無いので全部同じとみなす。
            return all(
                self._equal(target[0], item, set())
                for item in target[1:]
            )
        if name == "prefixes":
            # 🧺 空のリストから全体まで、先頭からの部分リストを
            # 短い順に返す。要素の合計が上限を超える形は、
            # 作り始める前に知らせる。
            total = len(target) * (len(target) + 1) // 2
            if total > _LIST_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: prefixes の結果は "
                    f"{_LIST_RESULT_LIMIT} 個までです"
                )
            return [
                list(target[:count])
                for count in range(len(target) + 1)
            ]
        # 🧺 flatten_deep は入れ子のリストを深さに関係なく
        # 平らにする。辞書は要素としてそのまま残す。自分自身を
        # 含むリストは終わらなくなるので知らせる（同じ部分
        # リストを離れた場所で使い回す形は受け付ける）。
        flattened: list[object] = []

        def visit(items: list[object], path: set[int]) -> None:
            if id(items) in path:
                raise AslRuntimeError(
                    f"line {line}: flatten_deep できるのは"
                    "自分自身を含まないリストだけです"
                )
            path.add(id(items))
            try:
                for item in items:
                    if isinstance(item, list):
                        visit(item, path)
                    else:
                        flattened.append(item)
                        if len(flattened) > _LIST_RESULT_LIMIT:
                            raise AslRuntimeError(
                                f"line {line}: flatten_deep の結果は "
                                f"{_LIST_RESULT_LIMIT} 個までです"
                            )
            finally:
                path.discard(id(items))

        visit(target, set())
        return flattened

    # 📌 リストの拡充 6（Phase 80）
    def _list_expansion6_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧺 変換・抽出・集計まわり。元のリストは変えず、
        # 新しいリストや値を返す。値の比べ方は == と同じ
        # （入れ子は中身で比べ、1 と 1.0 は同じ、1 と true は別）。
        target = self._require_list(values[0], line, name)
        if name == "suffixes":
            # 🧺 全体から空のリストまで、末尾からの部分リストを
            # 長い順に返す（prefixes の末尾版）。要素の合計が
            # 上限を超える形は、作り始める前に知らせる。
            total = len(target) * (len(target) + 1) // 2
            if total > _LIST_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: suffixes の結果は "
                    f"{_LIST_RESULT_LIMIT} 個までです"
                )
            return [
                list(target[start:])
                for start in range(len(target) + 1)
            ]
        if name in ("take_last", "drop_last"):
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の個数は "
                    "0 以上で書いてください"
                )
            # 🧺 要素数より多く指定したら、ある分だけを返す
            # （take_last は全部、drop_last は空のリスト。
            # take / drop と同じ流儀）。
            if name == "take_last":
                return list(target[max(0, len(target) - count) :])
            return list(target[: max(0, len(target) - count)])
        if name in ("take_until_value", "drop_until_value"):
            # 🧺 最初にその値が現れる場所で分ける。手前は値自体を
            # 含めず、その場所からは値自体を含める。値が無ければ
            # 手前は全部、その場所からは空のリストになる。
            position = len(target)
            for index, item in enumerate(target):
                if self._equal(item, values[1], set()):
                    position = index
                    break
            if name == "take_until_value":
                return list(target[:position])
            return list(target[position:])
        if name == "repeat_list":
            count = self._require_integer(
                values[1], line, name, "回数"
            )
            if count < 0:
                raise AslRuntimeError(
                    f"line {line}: repeat_list の回数は "
                    "0 以上で書いてください"
                )
            if len(target) * count > _LIST_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: repeat_list の結果は "
                    f"{_LIST_RESULT_LIMIT} 個までです"
                )
            # 🧺 リスト全体を繰り返す。中身の要素は添字で
            # 取り出すのと同じく参照で受け渡す。
            return list(target) * count
        if name == "replace_range":
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(
                values[2], line, name, "終了位置"
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: replace_range の開始位置は "
                    "0 以上で書いてください"
                )
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: replace_range の開始位置は"
                    "終了位置以下で書いてください"
                )
            if end > len(target):
                raise AslRuntimeError(
                    f"line {line}: replace_range の終了位置 {end} は"
                    f"範囲外です（要素は {len(target)} 個です）"
                )
            other = self._require_list(values[3], line, name)
            result_length = len(target) - (end - start) + len(other)
            if result_length > _LIST_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: replace_range の結果は "
                    f"{_LIST_RESULT_LIMIT} 個までです"
                )
            # 🧺 終了位置の要素は残る（remove_range と同じ流儀）。
            # 開始と終了が同じなら、その場所への挿入になる。
            return (
                list(target[:start])
                + list(other)
                + list(target[end:])
            )
        if name in (
            "count_distinct",
            "mode_value",
            "least_common_value",
        ):
            # 🧺 種類ごとに、最初に現れた値と個数を現れた順に
            # 数える。入れ子のリスト・辞書も中身で比べるので、
            # キーにできない値でも数えられる。
            kinds: list[list[object]] = []
            for item in target:
                for kind in kinds:
                    if self._equal(kind[0], item, set()):
                        kind[1] = int(kind[1]) + 1
                        break
                else:
                    kinds.append([item, 1])
            if name == "count_distinct":
                return len(kinds)
            if not kinds:
                raise AslRuntimeError(
                    f"line {line}: 空のリストの{name}は"
                    "求められません"
                )
            # 🧺 同点のときは、先に現れた値を返す（数値専用の
            # mode が一番小さい値を返すのとは違う）。
            best = kinds[0]
            for kind in kinds[1:]:
                if name == "mode_value":
                    better = int(kind[1]) > int(best[1])
                else:
                    better = int(kind[1]) < int(best[1])
                if better:
                    best = kind
            return best[0]
        if name == "value_ratio":
            if not target:
                raise AslRuntimeError(
                    f"line {line}: 空のリストのvalue_ratioは"
                    "求められません"
                )
            # 🧺 その値が全体に占める割合（0 から 1）。
            # 無ければ 0.0 になる。
            matched = sum(
                1
                for item in target
                if self._equal(item, values[1], set())
            )
            return matched / len(target)
        if name == "is_palindrome_list":
            # 🧺 前から読んでも後ろから読んでも同じ並びか。
            # 空のリストと要素 1 個は回文とみなす。
            return all(
                self._equal(
                    target[index],
                    target[len(target) - 1 - index],
                    set(),
                )
                for index in range(len(target) // 2)
            )
        # 🧺 contains_sublist は、相手の並びが連続した部分として
        # 現れるか。空のリストはどこにでも現れるとみなし、
        # 相手の方が長ければ現れない。
        other = self._require_list(values[1], line, name)
        if len(other) > len(target):
            return False
        return any(
            all(
                self._equal(
                    target[start + offset], other[offset], set()
                )
                for offset in range(len(other))
            )
            for start in range(len(target) - len(other) + 1)
        )

    # 📌 リストの拡充 7（Phase 91）
    def _list_expansion7_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧺 検索・変換・集計まわり。元のリストは変えず、
        # 新しいリストや値を返す。値の比べ方は == と同じ
        # （入れ子は中身で比べ、1 と 1.0 は同じ、1 と true は別）。
        target = self._require_list(values[0], line, name)
        if name in (
            "index_of_sublist",
            "last_index_of_sublist",
            "count_sublist",
            "replace_sublist",
            "remove_sublist",
        ):
            other = self._require_list(values[1], line, name)

            def matches_at(start: int) -> bool:
                return all(
                    self._equal(
                        target[start + offset], other[offset], set()
                    )
                    for offset in range(len(other))
                )

            if name in (
                "index_of_sublist",
                "last_index_of_sublist",
                "count_sublist",
            ):
                # 🧺 空の並びは、要素と要素の間も含めてどこにでも
                # 現れるとみなす（contains_sublist と同じ流儀）。
                # 最初は 0、最後は要素数、件数は要素数 + 1 になる。
                # 重なって現れる場所もそれぞれ数える。
                if len(other) > len(target):
                    return 0 if name == "count_sublist" else -1
                positions = [
                    start
                    for start in range(len(target) - len(other) + 1)
                    if matches_at(start)
                ]
                if name == "count_sublist":
                    return len(positions)
                if not positions:
                    return -1
                if name == "index_of_sublist":
                    return positions[0]
                return positions[-1]
            # 🧺 置換と取り除きは左から順に、重ならない場所だけを
            # 対象にする。空の並びは、どこを置き換えるのかが
            # 定まらないので知らせる。
            if not other:
                raise AslRuntimeError(
                    f"line {line}: {name} の探す並びは"
                    "空にできません"
                )
            if name == "replace_sublist":
                replacement = self._require_list(
                    values[2], line, name
                )
            else:
                replacement = []
            result: list[object] = []
            position = 0
            while position < len(target):
                if position + len(other) <= len(target) and (
                    matches_at(position)
                ):
                    result.extend(replacement)
                    position += len(other)
                else:
                    result.append(target[position])
                    position += 1
                if len(result) > _LIST_RESULT_LIMIT:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果は "
                        f"{_LIST_RESULT_LIMIT} 個までです"
                    )
            return result
        if name in (
            "duplicate_values",
            "singleton_values",
            "values_with_count",
            "has_duplicates",
            "all_distinct",
        ):
            # 🧺 種類ごとに、最初に現れた値と個数を現れた順に
            # 数える（count_distinct と同じ流儀）。入れ子の
            # リスト・辞書も中身で比べる。
            kinds: list[list[object]] = []
            for item in target:
                for kind in kinds:
                    if self._equal(kind[0], item, set()):
                        kind[1] = int(kind[1]) + 1
                        break
                else:
                    kinds.append([item, 1])
            if name == "has_duplicates":
                return any(int(kind[1]) > 1 for kind in kinds)
            if name == "all_distinct":
                # 🧺 空のリストは、重なる相手が無いので全部別と
                # みなす。
                return all(int(kind[1]) == 1 for kind in kinds)
            if name == "duplicate_values":
                return [
                    kind[0] for kind in kinds if int(kind[1]) > 1
                ]
            if name == "singleton_values":
                return [
                    kind[0] for kind in kinds if int(kind[1]) == 1
                ]
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 1:
                raise AslRuntimeError(
                    f"line {line}: values_with_count の個数は "
                    "1 以上で書いてください"
                )
            return [
                kind[0] for kind in kinds if int(kind[1]) == count
            ]
        if name == "adjacent_pairs":
            # 🧺 隣り合う要素の組を順に返す。要素が 2 個未満なら
            # 空のリストになる。
            return [
                [target[index], target[index + 1]]
                for index in range(len(target) - 1)
            ]
        if name == "expand_runs":
            # 🧺 runs_of の逆向きで、[値, 個数] の組をその個数だけ
            # 並べ直す。個数 0 の組は何も並べない。要素の合計が
            # 上限を超える形は、作り始める前に知らせる。
            pairs: list[tuple[object, int]] = []
            total = 0
            for item in target:
                if not isinstance(item, list) or len(item) != 2:
                    raise AslRuntimeError(
                        f"line {line}: expand_runs の要素は "
                        "[値, 個数] の組で書いてください"
                    )
                count = self._require_integer(
                    item[1], line, name, "個数"
                )
                if count < 0:
                    raise AslRuntimeError(
                        f"line {line}: expand_runs の個数は "
                        "0 以上で書いてください"
                    )
                pairs.append((item[0], count))
                total += count
                if total > _LIST_RESULT_LIMIT:
                    raise AslRuntimeError(
                        f"line {line}: expand_runs の結果は "
                        f"{_LIST_RESULT_LIMIT} 個までです"
                    )
            return [
                value for value, count in pairs for _ in range(count)
            ]
        # 🧺 nth_from_end の位置は 0 始まりで、0 が末尾の要素。
        position = self._require_integer(
            values[1], line, name, "位置"
        )
        if position < 0:
            raise AslRuntimeError(
                f"line {line}: nth_from_end の位置は "
                "0 以上で書いてください"
            )
        if position >= len(target):
            raise AslRuntimeError(
                f"line {line}: nth_from_end の位置 {position} は"
                f"範囲外です（要素は {len(target)} 個です）"
            )
        return target[len(target) - 1 - position]

    def _list_expansion8_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧺 検索・変換・集計まわり。元のリストは変えず、
        # 新しいリストや値を返す。値の比べ方は == と同じ
        # （入れ子は中身で比べ、1 と 1.0 は同じ、1 と true は別）。
        target = self._require_list(values[0], line, name)
        if name in (
            "remove_last_value",
            "replace_first_value",
            "replace_last_value",
        ):
            # 🧺 remove_value は最初の 1 個、replace_value は
            # 全部が対象なので、こちらは最後の 1 個と
            # 最初・最後の 1 個だけを対象にする。値が無ければ
            # remove_value / replace_value と同じく知らせる。
            positions = [
                position
                for position, item in enumerate(target)
                if self._equal(item, values[1], set())
            ]
            if not positions:
                raise AslRuntimeError(
                    f"line {line}: {name} の値は"
                    "リストにありません"
                )
            result = list(target)
            if name == "remove_last_value":
                del result[positions[-1]]
            elif name == "replace_first_value":
                result[positions[0]] = values[2]
            else:
                result[positions[-1]] = values[2]
            return result
        if name in ("trim_start_value", "trim_end_value"):
            # 🧺 先頭・末尾に続く同じ値だけを取り除く。途中の
            # 同じ値は残り、値が無ければ写しをそのまま返す。
            start = 0
            end = len(target)
            if name == "trim_start_value":
                while start < end and self._equal(
                    target[start], values[1], set()
                ):
                    start += 1
            else:
                while end > start and self._equal(
                    target[end - 1], values[1], set()
                ):
                    end -= 1
            return list(target[start:end])
        if name in (
            "group_consecutive",
            "run_lengths",
            "run_values",
        ):
            # 🧺 隣り合う同じ値を 1 つの連続としてまとめる
            # （runs_of と同じ分け方）。空のリストは空の
            # リストになる。
            groups: list[list[object]] = []
            for item in target:
                if groups and self._equal(
                    groups[-1][0], item, set()
                ):
                    groups[-1].append(item)
                else:
                    groups.append([item])
            if name == "group_consecutive":
                return groups
            if name == "run_lengths":
                return [len(group) for group in groups]
            return [group[0] for group in groups]
        if name == "split_into":
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 1 or count > 10000:
                raise AslRuntimeError(
                    f"line {line}: split_into の個数は "
                    "1 から 10000 までで書いてください"
                )
            # 🧺 順序を保ったまま、大きさの差が 1 以下になる
            # よう均等に分ける。余りは先頭のかたまりへ 1 個
            # ずつ配り、個数が要素数より多ければ空のかたまり
            # もできる。
            base, extra = divmod(len(target), count)
            result = []
            start = 0
            for index in range(count):
                size = base + (1 if index < extra else 0)
                result.append(list(target[start : start + size]))
                start += size
            return result
        if name == "windows_with_step":
            size = self._require_integer(
                values[1], line, name, "大きさ"
            )
            if size < 1:
                raise AslRuntimeError(
                    f"line {line}: windows_with_step の大きさは "
                    "1 以上で書いてください"
                )
            step = self._require_integer(
                values[2], line, name, "間隔"
            )
            if step < 1:
                raise AslRuntimeError(
                    f"line {line}: windows_with_step の間隔は "
                    "1 以上で書いてください"
                )
            # 🧺 windows と同じく、要素数が足りる窓だけを返す。
            # 間隔が大きさより広ければ、飛ばした要素はどの窓
            # にも入らない。
            return [
                list(target[start : start + size])
                for start in range(
                    0, len(target) - size + 1, step
                )
            ]
        # 🧺 共通する種類の数え上げと包含・共通なしの判定。
        # 重複は種類として 1 つに数え、空のリストは相手に
        # 何があっても包含され、共通なしになる。
        other = self._require_list(values[1], line, name)

        def kinds(items: list) -> list[object]:
            found: list[object] = []
            for item in items:
                if not any(
                    self._equal(kind, item, set())
                    for kind in found
                ):
                    found.append(item)
            return found

        target_kinds = kinds(target)
        other_kinds = kinds(other)
        common = [
            kind
            for kind in target_kinds
            if any(
                self._equal(kind, other_kind, set())
                for other_kind in other_kinds
            )
        ]
        if name == "count_common":
            return len(common)
        if name == "is_subset":
            return len(common) == len(target_kinds)
        return not common

    def _list_expansion9_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧺 抽出・変換・集計まわり。元のリストは変えず、
        # 新しいリストや値を返す。値の比べ方は == と同じ
        # （入れ子は中身で比べ、1 と 1.0 は同じ、1 と true は別）。
        target = self._require_list(values[0], line, name)
        if name in (
            "take_at_indices",
            "drop_at_indices",
            "replace_at_indices",
        ):
            # 🧺 位置は 0 始まりの整数の並び。抽出は書いた順の
            # まま重なった位置もその回数だけ取り出し、
            # 取り除きと置き換えは重なった位置を 1 回分として
            # 扱う。範囲外の位置は知らせる。
            raw_positions = self._require_list(
                values[1], line, name
            )
            positions = []
            for raw in raw_positions:
                position = self._require_integer(
                    raw, line, name, "位置"
                )
                if position < 0 or position >= len(target):
                    raise AslRuntimeError(
                        f"line {line}: {name} の位置 {position} は"
                        f"範囲外です（要素は {len(target)} 個です）"
                    )
                positions.append(position)
            if name == "take_at_indices":
                return [target[position] for position in positions]
            chosen = set(positions)
            if name == "drop_at_indices":
                return [
                    item
                    for position, item in enumerate(target)
                    if position not in chosen
                ]
            return [
                values[2] if position in chosen else item
                for position, item in enumerate(target)
            ]
        if name == "move_element":
            # 🧺 移動先は、移した後の位置（0 始まり）で書く。
            # 同じ位置への移動は写しをそのまま返す。
            source = self._list_position(
                values[1], len(target), line, name
            )
            destination = self._list_position(
                values[2], len(target), line, name
            )
            result = list(target)
            result.insert(destination, result.pop(source))
            return result
        if name in ("remove_values", "keep_values"):
            # 🧺 値の並びに含まれる要素を全部取り除くか、
            # 含まれる要素だけを残す。並びが空なら、
            # 取り除きは写し、残しは空のリストになる。
            wanted = self._require_list(values[1], line, name)
            return [
                item
                for item in target
                if any(
                    self._equal(item, value, set())
                    for value in wanted
                )
                == (name == "keep_values")
            ]
        if name in (
            "count_runs",
            "longest_run_length",
            "shortest_run_length",
        ):
            # 🧺 隣り合う同じ値を 1 つの連続として数える
            # （run_lengths と同じ分け方）。件数は空のリスト
            # でも 0 だが、長さは比べる連続が無いので
            # 空のリストでは知らせる。
            lengths: list[int] = []
            previous: object = None
            for item in target:
                if lengths and self._equal(previous, item, set()):
                    lengths[-1] += 1
                else:
                    lengths.append(1)
                previous = item
            if name == "count_runs":
                return len(lengths)
            if not lengths:
                raise AslRuntimeError(
                    f"line {line}: 空のリストの{name}は"
                    "求められません"
                )
            if name == "longest_run_length":
                return max(lengths)
            return min(lengths)
        if name in (
            "most_common_values",
            "least_common_values",
        ):
            # 🧺 種類ごとに現れた順に数え、最も多い・少ない
            # 個数の値を同点も含めて全部返す。空のリストは
            # 比べる値が無いので知らせる。
            if not target:
                raise AslRuntimeError(
                    f"line {line}: 空のリストの{name}は"
                    "求められません"
                )
            kinds: list[list[object]] = []
            for item in target:
                for kind in kinds:
                    if self._equal(kind[0], item, set()):
                        kind[1] = int(kind[1]) + 1
                        break
                else:
                    kinds.append([item, 1])
            counts = [int(kind[1]) for kind in kinds]
            wanted_count = (
                max(counts)
                if name == "most_common_values"
                else min(counts)
            )
            return [
                kind[0]
                for kind in kinds
                if int(kind[1]) == wanted_count
            ]
        if name == "zip_longest_lists":
            # 🧺 zip_lists と違い、長い方に合わせて組を作り、
            # 足りない側は埋める値にする。どちらも空なら
            # 空のリストになる。
            other = self._require_list(values[1], line, name)
            size = max(len(target), len(other))
            return [
                [
                    target[index]
                    if index < len(target)
                    else values[2],
                    other[index]
                    if index < len(other)
                    else values[2],
                ]
                for index in range(size)
            ]
        # 🧺 transpose_padded は、行の長さがそろっていなくても
        # 一番長い行に合わせて転置し、足りない場所は埋める
        # 値にする。行がリストでなければ知らせる。
        rows = [
            self._require_list(row, line, name) for row in target
        ]
        width = max((len(row) for row in rows), default=0)
        if len(rows) * width > _LIST_RESULT_LIMIT:
            raise AslRuntimeError(
                f"line {line}: transpose_padded の結果は "
                f"{_LIST_RESULT_LIMIT} 個までです"
            )
        return [
            [
                row[column] if column < len(row) else values[1]
                for row in rows
            ]
            for column in range(width)
        ]

    # 📌 リストの拡充 10（Phase 124）
    def _list_expansion10_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧺 抽出・変換・集計まわり。元のリストは変えず、
        # 新しいリストや値を返す。値の比べ方は == と同じ
        # （入れ子は中身で比べ、1 と 1.0 は同じ、1 と true は別）。
        target = self._require_list(values[0], line, name)
        if name == "swap_elements":
            # 🧺 位置は 0 始まり。同じ位置同士の入れ替えは
            # 写しをそのまま返す。
            first = self._list_position(
                values[1], len(target), line, name
            )
            second = self._list_position(
                values[2], len(target), line, name
            )
            result = list(target)
            result[first], result[second] = (
                result[second],
                result[first],
            )
            return result
        if name == "reverse_range":
            # 🧺 終了位置の要素は逆順に含めない
            # （remove_range と同じ流儀）。空の範囲は写し。
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(
                values[2], line, name, "終了位置"
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: reverse_range の開始位置は "
                    "0 以上で書いてください"
                )
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: reverse_range の開始位置は"
                    "終了位置以下で書いてください"
                )
            if end > len(target):
                raise AslRuntimeError(
                    f"line {line}: reverse_range の終了位置 {end} は"
                    f"範囲外です（要素は {len(target)} 個です）"
                )
            return (
                list(target[:start])
                + list(reversed(target[start:end]))
                + list(target[end:])
            )
        if name == "center_elements":
            # 🧺 奇数個なら真ん中の 1 個、偶数個なら真ん中の
            # 2 個をリストで返す。空のリストには中央が無い。
            if not target:
                raise AslRuntimeError(
                    f"line {line}: 空のリストのcenter_elementsは"
                    "求められません"
                )
            middle = len(target) // 2
            if len(target) % 2:
                return [target[middle]]
            return [target[middle - 1], target[middle]]
        if name in ("adjacent_sums", "adjacent_products"):
            # 🧺 隣り合う数値同士の和・積。要素が 1 個以下なら
            # 空のリスト。有限でない数値は受け付けない。
            for item in target:
                if not _is_number(item):
                    raise AslRuntimeError(
                        f"line {line}: {name} できるのは"
                        "数値だけのリストです"
                    )
                if isinstance(item, float) and not math.isfinite(item):
                    raise AslRuntimeError(
                        f"line {line}: {name} できるのは"
                        "有限の数値だけのリストです"
                    )
            result = []
            for left, right in zip(
                target, target[1:], strict=False
            ):
                try:
                    value = (
                        left + right
                        if name == "adjacent_sums"
                        else left * right
                    )
                except OverflowError:
                    raise AslRuntimeError(
                        f"line {line}: 計算結果が大きすぎます"
                    ) from None
                if isinstance(value, float) and not math.isfinite(
                    value
                ):
                    raise AslRuntimeError(
                        f"line {line}: 計算結果が大きすぎます"
                    )
                result.append(value)
            return result
        if name == "count_equal_pairs":
            # 🧺 隣り合う同じ値の組の数。型は問わない。
            return sum(
                1
                for left, right in zip(
                    target, target[1:], strict=False
                )
                if self._equal(left, right, set())
            )
        # 🧺 ここから先は順番を比べるもの。対象は数値だけか
        # 文字列だけのリストで、sort と同じ流儀。有限でない
        # 数値は順番を決められないため受け付けない。
        self._require_orderable(target, line, name)
        for item in target:
            if isinstance(item, float) and not math.isfinite(item):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "有限の数値だけか文字列だけのリストです"
                )
        if name == "count_inversions":
            # 🧺 前の要素が後の要素より大きい組の数。
            # 同じ値は数えない。
            return sum(
                1
                for index, left in enumerate(target)
                for right in target[index + 1 :]
                if left > right
            )
        if name in (
            "count_ascending_pairs",
            "count_descending_pairs",
        ):
            # 🧺 隣り合う組のうち、増えている・減っている
            # ものの数。同じ値はどちらにも数えない。
            if name == "count_ascending_pairs":
                return sum(
                    1
                    for left, right in zip(
                        target, target[1:], strict=False
                    )
                    if left < right
                )
            return sum(
                1
                for left, right in zip(
                    target, target[1:], strict=False
                )
                if left > right
            )
        # 🧺 単調な連続は、同じ値が続く分も含める
        # （減らない・増えない並び）。切り分けは向きが
        # 変わる場所で分け、境目の要素は新しい組の先頭になる。
        ascending = name in (
            "longest_ascending_run",
            "split_ascending_runs",
        )
        runs: list[list[object]] = []
        for item in target:
            if runs and (
                runs[-1][-1] <= item
                if ascending
                else runs[-1][-1] >= item
            ):
                runs[-1].append(item)
            else:
                runs.append([item])
        if name in (
            "split_ascending_runs",
            "split_descending_runs",
        ):
            return runs
        if not runs:
            return []
        # 🧺 最も長い連続。同点なら先に現れた方を返す。
        return list(max(runs, key=len))

    def _list_expansion11_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧺 抽出・変換・集計まわり。元のリストは変えず、
        # 新しいリストや値を返す。
        target = self._require_list(values[0], line, name)
        if name in ("first_half", "second_half"):
            # 🧺 奇数個では真ん中の要素を前半に入れる。
            # 空のリストはどちらも空のリスト。
            middle = (len(target) + 1) // 2
            if name == "first_half":
                return list(target[:middle])
            return list(target[middle:])
        if name in ("even_index_elements", "odd_index_elements"):
            # 🧺 位置は 0 始まり。偶数位置は先頭から、
            # 奇数位置は 2 番目から 1 つおきに取り出す。
            start = 0 if name == "even_index_elements" else 1
            return list(target[start::2])
        if name in ("adjacent_ratios", "count_sign_changes"):
            # 🧺 数値だけのリストが対象。有限でない数値は
            # 比も符号も決められないため受け付けない。
            for item in target:
                if not _is_number(item):
                    raise AslRuntimeError(
                        f"line {line}: {name} できるのは"
                        "数値だけのリストです"
                    )
                if isinstance(item, float) and not math.isfinite(item):
                    raise AslRuntimeError(
                        f"line {line}: {name} できるのは"
                        "有限の数値だけのリストです"
                    )
            if name == "count_sign_changes":
                # 🧺 0 は符号を持たないものとして読み飛ばし、
                # 正と負が入れ替わる回数を数える。
                signs = [
                    1 if item > 0 else -1
                    for item in target
                    if item != 0
                ]
                return sum(
                    1
                    for left, right in zip(
                        signs, signs[1:], strict=False
                    )
                    if left != right
                )
            # 🧺 隣り合う数値で、後の値を前の値で割った比。
            # 要素が 1 個以下なら空のリスト。
            result = []
            for left, right in zip(
                target, target[1:], strict=False
            ):
                if left == 0:
                    raise AslRuntimeError(
                        f"line {line}: adjacent_ratios では"
                        "0 では割れません"
                    )
                try:
                    value = right / left
                except OverflowError:
                    raise AslRuntimeError(
                        f"line {line}: 計算結果が大きすぎます"
                    ) from None
                if isinstance(value, float) and not math.isfinite(
                    value
                ):
                    raise AslRuntimeError(
                        f"line {line}: 計算結果が大きすぎます"
                    )
                result.append(value)
            return result
        if name in ("sort_range", "rotate_range"):
            # 🧺 終了位置の要素は範囲に含めない
            # （reverse_range と同じ流儀）。空の範囲は写し。
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(
                values[2], line, name, "終了位置"
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の開始位置は "
                    "0 以上で書いてください"
                )
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: {name} の開始位置は"
                    "終了位置以下で書いてください"
                )
            if end > len(target):
                raise AslRuntimeError(
                    f"line {line}: {name} の終了位置 {end} は"
                    f"範囲外です（要素は {len(target)} 個です）"
                )
            segment = list(target[start:end])
            if name == "sort_range":
                # 🧺 範囲の中だけを小さい順に並び替える。
                # 対象は数値だけか文字列だけの範囲。
                self._require_orderable(segment, line, name)
                for item in segment:
                    if isinstance(item, float) and not math.isfinite(
                        item
                    ):
                        raise AslRuntimeError(
                            f"line {line}: {name} できるのは"
                            "有限の数値だけか文字列だけの"
                            "リストです"
                        )
                segment.sort()
            else:
                # 🧺 正の数だけ左へ、負の数だけ右へ回す。
                # 範囲の長さで割った余りだけずらす。
                shift = self._require_integer(
                    values[3], line, name, "ずらす数"
                )
                if segment:
                    shift %= len(segment)
                    segment = segment[shift:] + segment[:shift]
            return list(target[:start]) + segment + list(target[end:])
        if name == "count_between":
            # 🧺 下限から上限まで（両端を含む）に入る要素の
            # 件数。下限と上限は要素と同じ種類で書く。
            low, high = values[1], values[2]
            self._require_orderable(target, line, name)
            numeric = not target or all(
                _is_number(item) for item in target
            )
            if numeric and target:
                bounds_ok = all(
                    _is_number(bound)
                    and not (
                        isinstance(bound, float)
                        and not math.isfinite(bound)
                    )
                    for bound in (low, high)
                )
            elif target:
                bounds_ok = all(
                    isinstance(bound, str) for bound in (low, high)
                )
            else:
                # 🧺 空のリストでは、数値同士か文字列同士の
                # どちらでも下限と上限を受け付ける。
                bounds_ok = all(
                    _is_number(bound)
                    and not (
                        isinstance(bound, float)
                        and not math.isfinite(bound)
                    )
                    for bound in (low, high)
                ) or all(
                    isinstance(bound, str) for bound in (low, high)
                )
            if not bounds_ok:
                raise AslRuntimeError(
                    f"line {line}: count_between の下限と上限は"
                    "要素と同じ種類で書いてください"
                )
            for item in target:
                if isinstance(item, float) and not math.isfinite(item):
                    raise AslRuntimeError(
                        f"line {line}: count_between できるのは"
                        "有限の数値だけか文字列だけのリストです"
                    )
            if low > high:
                raise AslRuntimeError(
                    f"line {line}: count_between の下限は"
                    "上限以下で書いてください"
                )
            return sum(1 for item in target if low <= item <= high)
        # 🧺 ここから先は順番を比べるもの。対象は数値だけか
        # 文字列だけのリストで、有限でない数値は受け付けない。
        self._require_orderable(target, line, name)
        for item in target:
            if isinstance(item, float) and not math.isfinite(item):
                raise AslRuntimeError(
                    f"line {line}: {name} できるのは"
                    "有限の数値だけか文字列だけのリストです"
                )
        if name in ("local_maxima", "local_minima"):
            # 🧺 両隣より厳密に大きい・小さい内側の要素だけ。
            # 端の要素と、同じ値が並ぶ場所は含めない。
            result = []
            for index in range(1, len(target) - 1):
                left, item, right = (
                    target[index - 1],
                    target[index],
                    target[index + 1],
                )
                if name == "local_maxima":
                    if left < item and right < item:
                        result.append(item)
                elif left > item and right > item:
                    result.append(item)
            return result
        # 🧺 最小・最大の要素を 1 個だけ取り除く。
        # 同じ値が複数ある場合は最初に現れたものを取る。
        if not target:
            raise AslRuntimeError(
                f"line {line}: 空のリストには {name} "
                "できる要素がありません"
            )
        if name == "remove_min_element":
            index = min(
                range(len(target)), key=lambda i: target[i]
            )
        else:
            index = max(
                range(len(target)), key=lambda i: target[i]
            )
        return list(target[:index]) + list(target[index + 1 :])

    @staticmethod
    def _require_orderable(
        items: list[object], line: int, name: str
    ) -> None:
        # 🧺 順番を決められるのは数値だけか文字列だけの並び
        # （sort と同じ）。真偽値や混ざった型は知らせる。
        if not (
            all(_is_number(item) for item in items)
            or all(isinstance(item, str) for item in items)
        ):
            raise AslRuntimeError(
                f"line {line}: {name} できるのは数値だけか"
                "文字列だけのリストです"
            )

    def _range_list_builtin(
        self, values: list[object], line: int
    ) -> list[int]:
        # 🧺 開始から終了まで、両端を含む整数のリストを作る。
        # 刻みを省略したら、開始と終了の向きに合わせて 1 ずつ
        # 進む。刻みが向きと合わない形は、空のリストを黙って
        # 返さず知らせる（書き間違いに気付けるようにするため）。
        start = self._require_integer(
            values[0], line, "range_list", "開始"
        )
        end = self._require_integer(
            values[1], line, "range_list", "終了"
        )
        if len(values) == 3:
            step = self._require_integer(
                values[2], line, "range_list", "刻み"
            )
        else:
            step = 1 if start <= end else -1
        if step == 0:
            raise AslRuntimeError(
                f"line {line}: range_list の刻みは "
                "0 以外で書いてください"
            )
        if (start < end and step < 0) or (start > end and step > 0):
            raise AslRuntimeError(
                f"line {line}: range_list の刻みの向きが"
                "開始と終了に合っていません"
            )
        count = (end - start) // step + 1
        if count > _LIST_RESULT_LIMIT:
            raise AslRuntimeError(
                f"line {line}: range_list の結果は "
                f"{_LIST_RESULT_LIMIT} 個までです"
            )
        return [start + step * index for index in range(count)]

    def _list_position(
        self,
        value: object,
        length: int,
        line: int,
        name: str,
        *,
        allow_end: bool = False,
    ) -> int:
        # 🧺 位置は添字と同じ 0 始まりの整数。insert_at だけは
        # 末尾へ足せるよう、要素数と同じ位置も受け付ける。
        position = self._require_integer(
            value, line, name, "位置"
        )
        limit = length if allow_end else length - 1
        if position < 0 or position > limit:
            if length == 0 and not allow_end:
                raise AslRuntimeError(
                    f"line {line}: 空のリストには {name} "
                    "できる位置がありません"
                )
            raise AslRuntimeError(
                f"line {line}: {name} の位置 {position} は"
                f"範囲外です（要素は {length} 個です）"
            )
        return position

    def _dict_expansion_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 結合は辞書同士の + と同じで、同じキーは右側の値に
        # なり、並びは左の順のまま新しいキーが後ろに付く。
        target = self._require_dict(values[0], line, name)
        if name == "merge_dicts":
            other = self._require_dict(values[1], line, name)
            return {**target, **other}
        if name == "get_or":
            key = self._require_key(values[1], line, name)
            return target[key] if key in target else values[2]
        if name == "entries":
            # 📖 tally / group_by と同じく、組は key / value の
            # 辞書で表す（入れた順のまま）。
            return [
                {"key": key, "value": value}
                for key, value in target.items()
            ]
        # 📖 pick は指定したキーだけを、指定した順に残す。
        # omit は指定したキーだけを取り除き、元の並びを保つ。
        # 重なった指定は 1 回分として扱う。無いキーは書き間違い
        # として知らせる（remove と同じ流儀）。
        wanted = self._require_key_list(values[1], line, name)
        for key in wanted:
            if key not in target:
                raise AslRuntimeError(
                    f"line {line}: キー '{key}' は辞書にありません"
                )
        if name == "pick":
            return {key: target[key] for key in wanted}
        omitted = set(wanted)
        return {
            key: value
            for key, value in target.items()
            if key not in omitted
        }

    def _from_entries_builtin(
        self, value: object, line: int
    ) -> dict[str, object]:
        # 📖 entries の逆向き。要素は key / value だけを持つ
        # 辞書で、キーは文字列。重なったキーは黙って上書きせず
        # 知らせる（entries から戻すときに組を失わないため）。
        entries = self._require_list(value, line, "from_entries")
        result: dict[str, object] = {}
        for index, entry in enumerate(entries, start=1):
            if not isinstance(entry, dict):
                raise AslRuntimeError(
                    f"line {line}: from_entries の {index} 番目は"
                    "辞書で書いてください"
                )
            if set(entry) != {"key", "value"}:
                raise AslRuntimeError(
                    f"line {line}: from_entries の {index} 番目は"
                    "key と value だけを持つ辞書で書いてください"
                )
            key = entry["key"]
            if not isinstance(key, str):
                raise AslRuntimeError(
                    f"line {line}: from_entries の {index} 番目の"
                    "key は文字列で書いてください"
                )
            if key in result:
                raise AslRuntimeError(
                    f"line {line}: from_entries のキー '{key}' が"
                    "重なっています"
                )
            result[key] = entry["value"]
        return result

    @staticmethod
    def _require_key_list(
        value: object, line: int, name: str
    ) -> list[str]:
        # 📖 pick / omit のキーの指定は文字列のリストで書く。
        # 重なった指定は最初の 1 回だけを残す。
        if not isinstance(value, list):
            raise AslRuntimeError(
                f"line {line}: {name} のキーは"
                "文字列のリストで書いてください"
            )
        keys: list[str] = []
        for index, key in enumerate(value, start=1):
            if not isinstance(key, str):
                raise AslRuntimeError(
                    f"line {line}: {name} のキーの {index} 番目は"
                    "文字列で書いてください"
                )
            if key not in keys:
                keys.append(key)
        return keys

    def _dict_expansion2_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の拡充 2（Phase 37）。どれも元の辞書は変えず、
        # 新しい辞書・リストや値を返す。中身の値は添字で取り
        # 出すのと同じく参照で受け渡す。形の違う入力は黙って
        # 飛ばさず、行番号付き日本語エラーにする。
        if name == "zip_dict":
            return self._zip_dict_builtin(values, line)
        target = self._require_dict(values[0], line, name)
        if name == "map_values":
            return self._map_values_builtin(target, values[1], line)
        if name == "filter_type":
            return self._filter_type_builtin(target, values[1], line)
        if name in ("keep_value", "drop_value", "has_value",
                    "keys_with_value"):
            # 📖 値の比べ方は == と同じ（入れ子は中身で比べ、
            # 1 と 1.0 は同じ、1 と true は別）。
            matched = [
                key
                for key, value in target.items()
                if self._equal(value, values[1], set())
            ]
            if name == "has_value":
                return bool(matched)
            if name == "keys_with_value":
                return matched
            if name == "keep_value":
                return {key: target[key] for key in matched}
            matched_set = set(matched)
            return {
                key: value
                for key, value in target.items()
                if key not in matched_set
            }
        if name == "invert_dict":
            inverted: dict[str, object] = {}
            for key, value in target.items():
                if not isinstance(value, str):
                    raise AslRuntimeError(
                        f"line {line}: invert_dict のキー '{key}' の"
                        "値は文字列で書いてください"
                    )
                if value in inverted:
                    raise AslRuntimeError(
                        f"line {line}: invert_dict の値 '{value}' が"
                        "重なっています"
                    )
                inverted[value] = key
            return inverted
        if name == "rename_keys":
            return self._rename_keys_builtin(target, values[1], line)
        if name == "fill_defaults":
            defaults = self._require_dict(values[1], line, name)
            # 📖 既にあるキーはそのまま、無いキーだけを既定値で
            # 埋める。並びは元の順のまま、埋めたキーは既定値の
            # 辞書の順で後ろに付く。
            result = dict(target)
            for key, value in defaults.items():
                if key not in result:
                    result[key] = value
            return result
        if name in ("get_path", "get_path_or"):
            return self._get_path_builtin(name, target, values, line)
        # 📖 sort_dict_by_key / sort_dict_by_value。向きは
        # sort と同じく省略・"asc" が小さい順、"desc" が
        # 大きい順。同じ値の並びは元の順のまま。
        descending = self._sort_descending(values, line, name)
        if name == "sort_dict_by_key":
            ordered = sorted(
                target.items(),
                key=lambda item: item[0],
                reverse=descending,
            )
            return dict(ordered)
        kinds = {
            "数値" if _is_number(value) else "文字列"
            for value in target.values()
            if _is_number(value) or isinstance(value, str)
        }
        if target and (
            len(kinds) != 1
            or any(
                not (_is_number(value) or isinstance(value, str))
                for value in target.values()
            )
        ):
            raise AslRuntimeError(
                f"line {line}: sort_dict_by_value できるのは"
                "値が数値だけ・文字列だけの辞書です"
            )
        if kinds == {"数値"} and any(
            not math.isfinite(value)
            for value in target.values()
            if _is_number(value)
        ):
            raise AslRuntimeError(
                f"line {line}: sort_dict_by_value の値は"
                "有限の数値で書いてください"
            )
        ordered = sorted(
            target.items(),
            key=lambda item: item[1],
            reverse=descending,
        )
        return dict(ordered)

    @staticmethod
    def _sort_descending(
        values: list[object], line: int, name: str
    ) -> bool:
        # 📖 向きの指定は sort と同じ綴りだけを受け付ける。
        if len(values) == 1:
            return False
        direction = values[1]
        if direction == "asc":
            return False
        if direction == "desc":
            return True
        raise AslRuntimeError(
            f"line {line}: {name} の向きは \"asc\" か \"desc\" で"
            "書いてください"
        )

    def _map_values_builtin(
        self, target: dict, operation: object, line: int
    ) -> dict[str, object]:
        # 📖 値の変換は名前で指定する（レシピは値として渡せ
        # ないため）。text / number は同名の組み込みと同じ変換、
        # upper / lower / trim は文字列だけが対象。変換できない
        # 値は、どのキーか分かる形で知らせる。
        if operation not in ("text", "number", "upper", "lower",
                             "trim"):
            raise AslRuntimeError(
                f"line {line}: map_values の変換は \"text\" / "
                "\"number\" / \"upper\" / \"lower\" / \"trim\" の"
                "どれかで書いてください"
            )
        result: dict[str, object] = {}
        for key, value in target.items():
            if operation == "text":
                result[key] = self._display(value)
            elif operation == "number":
                try:
                    result[key] = self._to_number(value, line)
                except AslRuntimeError:
                    raise AslRuntimeError(
                        f"line {line}: map_values のキー '{key}' の"
                        "値を数値に変換できません"
                    ) from None
            else:
                if not isinstance(value, str):
                    raise AslRuntimeError(
                        f"line {line}: map_values のキー '{key}' の"
                        "値は文字列で書いてください"
                    )
                if operation == "upper":
                    result[key] = value.upper()
                elif operation == "lower":
                    result[key] = value.lower()
                else:
                    result[key] = value.strip()
        return result

    def _filter_type_builtin(
        self, target: dict, type_name: object, line: int
    ) -> dict[str, object]:
        # 📖 型の名前は type_of が返す日本語の名前で指定する。
        if type_name not in ("数値", "文字列", "真偽値", "リスト",
                             "辞書"):
            raise AslRuntimeError(
                f"line {line}: filter_type の型は \"数値\" / "
                "\"文字列\" / \"真偽値\" / \"リスト\" / \"辞書\" の"
                "どれかで書いてください"
            )
        return {
            key: value
            for key, value in target.items()
            if self._type_builtin("type_of", value) == type_name
        }

    def _rename_keys_builtin(
        self, target: dict, mapping_value: object, line: int
    ) -> dict[str, object]:
        # 📖 改名の指定は「元のキー: 新しいキー」の辞書で書く。
        # 無いキー、文字列でない新しいキー、改名先の重なりは
        # 黙って上書きせず知らせる。並びは元の位置のまま。
        mapping = self._require_dict(mapping_value, line, "rename_keys")
        for old_key, new_key in mapping.items():
            if old_key not in target:
                raise AslRuntimeError(
                    f"line {line}: キー '{old_key}' は辞書にありません"
                )
            if not isinstance(new_key, str):
                raise AslRuntimeError(
                    f"line {line}: rename_keys のキー '{old_key}' の"
                    "新しい名前は文字列で書いてください"
                )
        result: dict[str, object] = {}
        for key, value in target.items():
            new_key = mapping.get(key, key)
            if new_key in result:
                raise AslRuntimeError(
                    f"line {line}: rename_keys の新しいキー "
                    f"'{new_key}' が重なっています"
                )
            result[new_key] = value
        return result

    def _get_path_builtin(
        self,
        name: str,
        target: dict,
        values: list[object],
        line: int,
    ) -> object:
        # 📖 入れ子の辞書を、キーのリストの順にたどる。
        # get_path は無いキー・辞書でない途中の値で知らせ、
        # get_path_or はその場合に既定値を返す。パスの形の
        # 誤り（空・文字列でない要素）はどちらも知らせる。
        path = values[1]
        if not isinstance(path, list) or not path:
            raise AslRuntimeError(
                f"line {line}: {name} のパスは空でない文字列の"
                "リストで書いてください"
            )
        for index, key in enumerate(path, start=1):
            if not isinstance(key, str):
                raise AslRuntimeError(
                    f"line {line}: {name} のパスの {index} 番目は"
                    "文字列で書いてください"
                )
        current: object = target
        for key in path:
            if not isinstance(current, dict) or key not in current:
                if name == "get_path_or":
                    return values[2]
                if not isinstance(current, dict):
                    raise AslRuntimeError(
                        f"line {line}: {name} のキー '{key}' の"
                        "手前は辞書ではありません"
                    )
                raise AslRuntimeError(
                    f"line {line}: キー '{key}' は辞書にありません"
                )
            current = current[key]
        return current

    def _zip_dict_builtin(
        self, values: list[object], line: int
    ) -> dict[str, object]:
        # 📖 キーのリストと値のリストを対応付けて辞書を作る。
        # 長さの違いとキーの重なりは、黙って切り捨て・上書き
        # せず知らせる（zip_lists / from_entries と同じ流儀）。
        keys = values[0]
        items = self._require_list(values[1], line, "zip_dict")
        if not isinstance(keys, list):
            raise AslRuntimeError(
                f"line {line}: zip_dict のキーは"
                "文字列のリストで書いてください"
            )
        for index, key in enumerate(keys, start=1):
            if not isinstance(key, str):
                raise AslRuntimeError(
                    f"line {line}: zip_dict のキーの {index} 番目は"
                    "文字列で書いてください"
                )
        if len(keys) != len(items):
            raise AslRuntimeError(
                f"line {line}: zip_dict のキーと値は同じ長さで"
                f"書いてください（{len(keys)} 個と "
                f"{len(items)} 個です）"
            )
        result: dict[str, object] = {}
        for key, value in zip(keys, items, strict=True):
            if key in result:
                raise AslRuntimeError(
                    f"line {line}: zip_dict のキー '{key}' が"
                    "重なっています"
                )
            result[key] = value
        return result

    def _dict_expansion3_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の拡充 3（Phase 48）。集計・比較・変換のどれも
        # 元の辞書は変えず、新しい辞書・リストや値を返す。
        # 中身の値は参照で受け渡し、形の違う入力は行番号付き
        # 日本語エラーにする。
        target = self._require_dict(values[0], line, name)
        if name in ("sum_values", "average_values", "scale_values"):
            numbers = self._numeric_dict_values(target, line, name)
            if name == "sum_values":
                return sum(numbers.values())
            if name == "average_values":
                if not numbers:
                    raise AslRuntimeError(
                        f"line {line}: 空の辞書の平均は"
                        "求められません"
                    )
                return sum(numbers.values()) / len(numbers)
            factor = values[1]
            if not _is_number(factor) or not math.isfinite(factor):
                raise AslRuntimeError(
                    f"line {line}: scale_values の倍率は"
                    "有限の数値で書いてください"
                )
            return {
                key: value * factor
                for key, value in numbers.items()
            }
        if name in ("min_entry", "max_entry"):
            return self._extreme_entry_builtin(name, target, line)
        if name == "type_counts":
            counts: dict[str, int] = {}
            for value in target.values():
                type_name = self._type_builtin("type_of", value)
                counts[type_name] = counts.get(type_name, 0) + 1
            return counts
        if name in ("common_keys", "diff_keys", "changed_keys",
                    "deep_merge"):
            other = self._require_dict(values[1], line, name)
            if name == "common_keys":
                return [key for key in target if key in other]
            if name == "diff_keys":
                return [key for key in target if key not in other]
            if name == "changed_keys":
                return [
                    key
                    for key, value in target.items()
                    if key in other
                    and not self._equal(value, other[key], set())
                ]
            return self._deep_merge_dicts(target, other)
        if name == "flatten_dict":
            separator = values[1] if len(values) == 2 else "."
            if not isinstance(separator, str) or not separator:
                raise AslRuntimeError(
                    f"line {line}: flatten_dict の区切りは"
                    "空でない文字列で書いてください"
                )
            result: dict[str, object] = {}
            self._flatten_dict_into(
                target, "", separator, result, line
            )
            return result
        prefix = values[1]
        if not isinstance(prefix, str):
            raise AslRuntimeError(
                f"line {line}: prefix_keys の接頭辞は"
                "文字列で書いてください"
            )
        return {
            prefix + key: value for key, value in target.items()
        }

    def _dict_expansion4_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の拡充 4（Phase 59）。変換・集計・検索のどれも
        # 元の辞書は変えず、新しい辞書・リストや値を返す。
        # 中身の値は参照で受け渡し、形の違う入力は行番号付き
        # 日本語エラーにする。
        target = self._require_dict(values[0], line, name)
        if name == "map_keys":
            return self._map_keys_builtin(target, values[1], line)
        if name in ("suffix_keys", "strip_key_prefix"):
            affix = values[1]
            label = "接尾辞" if name == "suffix_keys" else "接頭辞"
            if not isinstance(affix, str):
                raise AslRuntimeError(
                    f"line {line}: {name} の{label}は"
                    "文字列で書いてください"
                )
            result: dict[str, object] = {}
            for key, value in target.items():
                if name == "suffix_keys":
                    new_key = key + affix
                elif affix and key.startswith(affix):
                    new_key = key[len(affix):]
                    if not new_key:
                        raise AslRuntimeError(
                            f"line {line}: strip_key_prefix のキー "
                            f"'{key}' は接頭辞だけのキーです"
                        )
                else:
                    new_key = key
                if new_key in result:
                    raise AslRuntimeError(
                        f"line {line}: {name} の新しいキー "
                        f"'{new_key}' が重なっています"
                    )
                result[new_key] = value
            return result
        if name == "unflatten_dict":
            separator = values[1] if len(values) == 2 else "."
            if not isinstance(separator, str) or not separator:
                raise AslRuntimeError(
                    f"line {line}: unflatten_dict の区切りは"
                    "空でない文字列で書いてください"
                )
            return self._unflatten_dict(target, separator, line)
        if name == "value_counts":
            counts: dict[str, int] = {}
            for key, value in target.items():
                if not isinstance(value, str):
                    raise AslRuntimeError(
                        f"line {line}: value_counts のキー "
                        f"'{key}' の値は文字列で書いてください"
                    )
                counts[value] = counts.get(value, 0) + 1
            return counts
        if name in ("median_values", "product_values"):
            numbers = self._numeric_dict_values(target, line, name)
            if name == "product_values":
                product: int | float = 1
                for value in numbers.values():
                    product *= value
                if isinstance(product, float) and not math.isfinite(
                    product
                ):
                    raise AslRuntimeError(
                        f"line {line}: product_values の結果が"
                        "大きすぎます"
                    )
                return product
            if not numbers:
                raise AslRuntimeError(
                    f"line {line}: 空の辞書の中央値は"
                    "求められません"
                )
            ordered = sorted(numbers.values())
            middle = len(ordered) // 2
            if len(ordered) % 2:
                return ordered[middle]
            return (ordered[middle - 1] + ordered[middle]) / 2
        if name in ("top_entries", "bottom_entries"):
            return self._ranked_entries_builtin(
                name, target, values[1], line
            )
        if name in ("has_path", "set_path", "remove_path"):
            path = self._require_path_keys(name, values[1], line)
            if name == "has_path":
                current: object = target
                for key in path:
                    if not isinstance(current, dict) or (
                        key not in current
                    ):
                        return False
                    current = current[key]
                return True
            if name == "set_path":
                return self._set_path_dict(
                    target, path, values[2], line
                )
            return self._remove_path_dict(target, path, line)
        other = self._require_dict(values[1], line, name)
        return {
            "added": [key for key in other if key not in target],
            "removed": [key for key in target if key not in other],
            "changed": [
                key
                for key, value in target.items()
                if key in other
                and not self._equal(value, other[key], set())
            ],
        }

    def _dict_expansion5_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の拡充 5（Phase 70）。変換・抽出・集計のどれも
        # 元の辞書は変えず、新しい辞書・リストや値を返す。
        # 中身の値は参照で受け渡し、形の違う入力は行番号付き
        # 日本語エラーにする。
        target = self._require_dict(values[0], line, name)
        if name == "reverse_dict":
            return dict(reversed(list(target.items())))
        if name in ("take_entries", "drop_entries"):
            # 📖 個数は take / drop / top_entries と同じく、
            # 要素数より多く指定したらある分だけを返す。
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の個数は "
                    "0 以上で書いてください"
                )
            items = list(target.items())
            if name == "take_entries":
                return dict(items[:count])
            return dict(items[count:])
        if name in (
            "filter_key_prefix",
            "filter_key_suffix",
            "strip_key_suffix",
        ):
            affix = values[1]
            label = (
                "接頭辞" if name == "filter_key_prefix" else "接尾辞"
            )
            if not isinstance(affix, str):
                raise AslRuntimeError(
                    f"line {line}: {name} の{label}は"
                    "文字列で書いてください"
                )
            result: dict[str, object] = {}
            for key, value in target.items():
                if name == "filter_key_prefix":
                    if key.startswith(affix):
                        result[key] = value
                elif name == "filter_key_suffix":
                    if key.endswith(affix):
                        result[key] = value
                else:
                    # 📖 strip_key_prefix の対。接尾辞で終わる
                    # キーだけを短くし、空になるキーと重なりは
                    # 黙って上書きせず知らせる。
                    if affix and key.endswith(affix):
                        new_key = key[: -len(affix)]
                        if not new_key:
                            raise AslRuntimeError(
                                f"line {line}: strip_key_suffix "
                                f"のキー '{key}' は接尾辞だけの"
                                "キーです"
                            )
                    else:
                        new_key = key
                    if new_key in result:
                        raise AslRuntimeError(
                            f"line {line}: strip_key_suffix の"
                            f"新しいキー '{new_key}' が"
                            "重なっています"
                        )
                    result[new_key] = value
            return result
        if name == "keys_by_value":
            # 📖 value_counts のキー版。値は文字列だけが対象で、
            # 値の並びは最初に現れた順、キーの並びは元の順。
            grouped: dict[str, list[str]] = {}
            for key, value in target.items():
                if not isinstance(value, str):
                    raise AslRuntimeError(
                        f"line {line}: keys_by_value のキー "
                        f"'{key}' の値は文字列で書いてください"
                    )
                grouped.setdefault(value, []).append(key)
            return grouped
        if name in ("add_dicts", "subtract_dicts"):
            # 📖 両方とも有限の数値だけの辞書が対象。片方に
            # しかないキーは、もう片方を 0 として計算する。
            # 並びは左の順のまま、右だけのキーが後ろに付く。
            left = self._numeric_dict_values(target, line, name)
            other = self._require_dict(values[1], line, name)
            right = self._numeric_dict_values(other, line, name)
            result = {}
            for key in [*left, *(k for k in right if k not in left)]:
                if name == "add_dicts":
                    total = left.get(key, 0) + right.get(key, 0)
                else:
                    total = left.get(key, 0) - right.get(key, 0)
                if isinstance(total, float) and not math.isfinite(
                    total
                ):
                    raise AslRuntimeError(
                        f"line {line}: {name} のキー '{key}' の"
                        "結果が大きすぎます"
                    )
                result[key] = total
            return result
        numbers = self._numeric_dict_values(target, line, name)
        if name == "normalize_values":
            # 📖 合計が 1 になる割合に直す。負の値と合計 0 は
            # 割合として読めないため知らせる。
            if not numbers:
                raise AslRuntimeError(
                    f"line {line}: 空の辞書は割合に直せません"
                )
            for key, value in numbers.items():
                if value < 0:
                    raise AslRuntimeError(
                        f"line {line}: normalize_values のキー "
                        f"'{key}' の値は 0 以上で書いてください"
                    )
            total = sum(numbers.values())
            if not math.isfinite(total):
                raise AslRuntimeError(
                    f"line {line}: normalize_values の合計が"
                    "大きすぎます"
                )
            if total == 0:
                raise AslRuntimeError(
                    f"line {line}: 合計が 0 の辞書は"
                    "割合に直せません"
                )
            return {
                key: value / total
                for key, value in numbers.items()
            }
        if not numbers:
            labels = {
                "range_values": "値の幅",
                "variance_values": "分散",
                "stddev_values": "標準偏差",
            }
            raise AslRuntimeError(
                f"line {line}: 空の辞書の{labels[name]}は"
                "求められません"
            )
        if name == "range_values":
            width = max(numbers.values()) - min(numbers.values())
            if isinstance(width, float) and not math.isfinite(width):
                raise AslRuntimeError(
                    f"line {line}: range_values の結果が"
                    "大きすぎます"
                )
            return width
        # 📖 分散は母分散（平均との差の二乗の平均）で、
        # 標準偏差はその平方根。要素が 1 個ならどちらも 0。
        mean = sum(numbers.values()) / len(numbers)
        variance = sum(
            (value - mean) ** 2 for value in numbers.values()
        ) / len(numbers)
        if not math.isfinite(variance):
            raise AslRuntimeError(
                f"line {line}: {name} の結果が大きすぎます"
            )
        if name == "variance_values":
            return variance
        return math.sqrt(variance)

    def _dict_expansion6_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の拡充 6（Phase 81）。変換・抽出・集計のどれも
        # 元の辞書は変えず、新しい辞書・リストや値を返す。
        # 中身の値は参照で受け渡し、形の違う入力は行番号付き
        # 日本語エラーにする。
        if name == "dict_from_keys":
            # 📖 キーは文字列のリストで、重なりは黙って上書き
            # せず知らせる。既定値は中身も含めて参照で受け渡す。
            keys = values[0]
            if not isinstance(keys, list):
                raise AslRuntimeError(
                    f"line {line}: dict_from_keys のキーは"
                    "文字列のリストで書いてください"
                )
            result: dict[str, object] = {}
            for index, key in enumerate(keys, start=1):
                if not isinstance(key, str):
                    raise AslRuntimeError(
                        f"line {line}: dict_from_keys のキーの "
                        f"{index} 番目は文字列で書いてください"
                    )
                if key in result:
                    raise AslRuntimeError(
                        f"line {line}: dict_from_keys のキー "
                        f"'{key}' が重なっています"
                    )
                result[key] = values[1]
            return result
        target = self._require_dict(values[0], line, name)
        if name in ("take_last_entries", "drop_last_entries"):
            # 📖 個数は take_entries / drop_entries と同じく、
            # 要素数より多く指定したらある分だけを返す。
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の個数は "
                    "0 以上で書いてください"
                )
            items = list(target.items())
            if name == "take_last_entries":
                return dict(items[-count:] if count else [])
            return dict(items[:-count] if count else items)
        if name in ("first_entry", "last_entry", "entry_at"):
            # 📖 組は entries / min_entry と同じく key / value の
            # 辞書で返す。位置は添字と同じ 0 始まり。
            if not target:
                raise AslRuntimeError(
                    f"line {line}: 空の辞書の{name}は"
                    "取り出せません"
                )
            items = list(target.items())
            if name == "entry_at":
                index = self._require_integer(
                    values[1], line, name, "位置"
                )
                if not 0 <= index < len(items):
                    raise AslRuntimeError(
                        f"line {line}: entry_at の位置は "
                        f"0 から {len(items) - 1} までで"
                        "書いてください"
                    )
                key, value = items[index]
            elif name == "first_entry":
                key, value = items[0]
            else:
                key, value = items[-1]
            return {"key": key, "value": value}
        if name == "filter_key_contains":
            part = values[1]
            if not isinstance(part, str):
                raise AslRuntimeError(
                    f"line {line}: filter_key_contains の"
                    "部分は文字列で書いてください"
                )
            return {
                key: value
                for key, value in target.items()
                if part in key
            }
        if name == "distinct_values":
            # 📖 値の比べ方は == と同じ（1 と 1.0 は同じ、
            # 1 と true は別）。入れ子も中身で比べ、最初に
            # 現れた値を現れた順に残す。
            result_values: list[object] = []
            for value in target.values():
                if not any(
                    self._equal(value, kept, set())
                    for kept in result_values
                ):
                    result_values.append(value)
            return result_values
        if name == "multiply_dicts":
            # 📖 両方とも有限の数値だけの辞書が対象。両方に
            # あるキーだけを掛け、並びは左の順のままにする。
            left = self._numeric_dict_values(target, line, name)
            other = self._require_dict(values[1], line, name)
            right = self._numeric_dict_values(other, line, name)
            result = {}
            for key, value in left.items():
                if key not in right:
                    continue
                total = value * right[key]
                if isinstance(total, float) and not math.isfinite(
                    total
                ):
                    raise AslRuntimeError(
                        f"line {line}: multiply_dicts のキー "
                        f"'{key}' の結果が大きすぎます"
                    )
                result[key] = total
            return result
        numbers = self._numeric_dict_values(target, line, name)
        if name == "clamp_values":
            lower = values[1]
            upper = values[2]
            for label, bound in (("下限", lower), ("上限", upper)):
                if not _is_number(bound) or not math.isfinite(bound):
                    raise AslRuntimeError(
                        f"line {line}: clamp_values の{label}は"
                        "有限の数値で書いてください"
                    )
            if lower > upper:
                raise AslRuntimeError(
                    f"line {line}: clamp_values の下限は上限"
                    "以下で書いてください"
                )
            return {
                key: min(max(value, lower), upper)
                for key, value in numbers.items()
            }
        if name == "round_values":
            # 📖 round_to と同じく十進の形から四捨五入する。
            # 桁数の省略時は 0 で、負の桁数は十の位などへの
            # 丸めになる。
            digits = (
                self._require_integer(values[1], line, name, "桁数")
                if len(values) == 2
                else 0
            )
            if not -100 <= digits <= 100:
                raise AslRuntimeError(
                    f"line {line}: round_values の桁数は "
                    "-100 から 100 までで書いてください"
                )
            return {
                key: self._round_dict_value(value, digits, line)
                for key, value in numbers.items()
            }
        if name == "cumulative_values":
            # 📖 先頭からそのキーまでの合計。並びは元のまま。
            result = {}
            total: int | float = 0
            for key, value in numbers.items():
                total += value
                if isinstance(total, float) and not math.isfinite(
                    total
                ):
                    raise AslRuntimeError(
                        f"line {line}: cumulative_values のキー "
                        f"'{key}' の結果が大きすぎます"
                    )
                result[key] = total
            return result
        # 📖 rank_values は大きい値から 1 位とし、同点は同じ
        # 順位にする。次の順位は同点の個数分だけ飛ばす。
        return {
            key: 1
            + sum(
                1
                for other in numbers.values()
                if other > value
            )
            for key, value in numbers.items()
        }

    def _dict_expansion7_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の拡充 7（Phase 92）。検索・変換・集計のどれも
        # 元の辞書は変えず、新しい辞書・リストや値を返す。
        # 中身の値は参照で受け渡し、形の違う入力は行番号付き
        # 日本語エラーにする。
        target = self._require_dict(values[0], line, name)
        if name == "keys_with_type":
            # 📖 型の名前は filter_type と同じく type_of が返す
            # 日本語の名前で指定する。
            type_name = values[1]
            if type_name not in ("数値", "文字列", "真偽値",
                                 "リスト", "辞書"):
                raise AslRuntimeError(
                    f"line {line}: keys_with_type の型は \"数値\" / "
                    "\"文字列\" / \"真偽値\" / \"リスト\" / \"辞書\" の"
                    "どれかで書いてください"
                )
            return [
                key
                for key, value in target.items()
                if self._type_builtin("type_of", value) == type_name
            ]
        if name in ("entry_with_value", "last_entry_with_value",
                    "count_entries_with_value"):
            # 📖 値の比べ方は == と同じ（入れ子は中身で比べ、
            # 1 と 1.0 は同じ、1 と true は別）。見つからない
            # 組は空の辞書で返す。
            matched = [
                (key, value)
                for key, value in target.items()
                if self._equal(value, values[1], set())
            ]
            if name == "count_entries_with_value":
                return len(matched)
            if not matched:
                return {}
            key, value = (
                matched[0]
                if name == "entry_with_value"
                else matched[-1]
            )
            return {"key": key, "value": value}
        if name == "has_duplicate_values":
            # 📖 distinct_values と同じ比べ方で、値の種類が
            # 要素数より少なければ重複がある。空の辞書は
            # 重複なし。
            seen: list[object] = []
            for value in target.values():
                if any(
                    self._equal(value, kept, set()) for kept in seen
                ):
                    return True
                seen.append(value)
            return False
        if name == "swap_keys":
            # 📖 2 つのキーの値を入れ替える。並びは元のまま、
            # 同じキーを 2 回指定したら写しをそのまま返す。
            keys: list[str] = []
            for key in values[1:]:
                if not isinstance(key, str):
                    raise AslRuntimeError(
                        f"line {line}: swap_keys のキーは"
                        "文字列で書いてください"
                    )
                if key not in target:
                    raise AslRuntimeError(
                        f"line {line}: キー '{key}' は"
                        "辞書にありません"
                    )
                keys.append(key)
            result = dict(target)
            result[keys[0]], result[keys[1]] = (
                target[keys[1]],
                target[keys[0]],
            )
            return result
        if name == "move_key":
            # 📖 指定のキーの組を指定の位置（0 始まり）へ移し、
            # 残りの並びはそのまま保つ。
            key = values[1]
            if not isinstance(key, str):
                raise AslRuntimeError(
                    f"line {line}: move_key のキーは"
                    "文字列で書いてください"
                )
            if key not in target:
                raise AslRuntimeError(
                    f"line {line}: キー '{key}' は辞書にありません"
                )
            position = self._require_integer(
                values[2], line, name, "位置"
            )
            if not 0 <= position < len(target):
                raise AslRuntimeError(
                    f"line {line}: move_key の位置は "
                    f"0 から {len(target) - 1} までで"
                    "書いてください"
                )
            items = [
                item for item in target.items() if item[0] != key
            ]
            items.insert(position, (key, target[key]))
            return dict(items)
        if name == "rotate_entries":
            # 📖 rotate と同じく、正の数は末尾の組を先頭へ回す
            # 右回転、負の数はその逆。要素数以上の回転は
            # 一周分を読み飛ばす。
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            items = list(target.items())
            if not items:
                return {}
            shift = count % len(items)
            if shift == 0:
                return dict(items)
            return dict(items[-shift:] + items[:-shift])
        if name == "sort_dict_by_key_length":
            # 📖 向きは sort_dict_by_key と同じく省略・"asc" が
            # 短い順、"desc" が長い順。同じ長さの並びは
            # 元の順のまま。
            descending = self._sort_descending(values, line, name)
            ordered = sorted(
                target.items(),
                key=lambda item: len(item[0]),
                reverse=descending,
            )
            return dict(ordered)
        if name == "divide_dicts":
            # 📖 multiply_dicts と同じく、両方とも有限の数値
            # だけの辞書が対象で、両方にあるキーだけを割る。
            # 並びは左の順のまま、0 では割れない。
            left = self._numeric_dict_values(target, line, name)
            other = self._require_dict(values[1], line, name)
            right = self._numeric_dict_values(other, line, name)
            result: dict[str, object] = {}
            for key, value in left.items():
                if key not in right:
                    continue
                if right[key] == 0:
                    raise AslRuntimeError(
                        f"line {line}: divide_dicts のキー "
                        f"'{key}' は 0 で割れません"
                    )
                total = value / right[key]
                if not math.isfinite(total):
                    raise AslRuntimeError(
                        f"line {line}: divide_dicts のキー "
                        f"'{key}' の結果が大きすぎます"
                    )
                result[key] = total
            return result
        if name == "filter_value_range":
            # 📖 下限と上限は両方とも有限の数値か、両方とも
            # 文字列で書く。対象は sort_dict_by_value と同じく
            # 数値だけ・文字列だけの辞書で、範囲の両端を含む。
            lower, upper = values[1], values[2]
            numeric_bounds = (
                _is_number(lower)
                and math.isfinite(lower)
                and _is_number(upper)
                and math.isfinite(upper)
            )
            text_bounds = isinstance(lower, str) and isinstance(
                upper, str
            )
            if not (numeric_bounds or text_bounds):
                raise AslRuntimeError(
                    f"line {line}: filter_value_range の下限と"
                    "上限は両方とも有限の数値か、両方とも"
                    "文字列で書いてください"
                )
            if lower > upper:
                raise AslRuntimeError(
                    f"line {line}: filter_value_range の下限は"
                    "上限以下で書いてください"
                )
            for key, value in target.items():
                if numeric_bounds:
                    if not _is_number(value) or not math.isfinite(
                        value
                    ):
                        raise AslRuntimeError(
                            f"line {line}: filter_value_range の"
                            f"キー '{key}' の値は有限の数値で"
                            "書いてください"
                        )
                elif not isinstance(value, str):
                    raise AslRuntimeError(
                        f"line {line}: filter_value_range の"
                        f"キー '{key}' の値は文字列で"
                        "書いてください"
                    )
            return {
                key: value
                for key, value in target.items()
                if lower <= value <= upper
            }
        # 📖 geometric_mean_values / harmonic_mean_values。
        # 対象は正の有限の数値だけの空でない辞書。幾何平均は
        # 対数の平均から、調和平均は最小値で割ってから求め、
        # 大きすぎる・小さすぎる値でも溢れないようにする。
        numbers = self._numeric_dict_values(target, line, name)
        if not numbers:
            raise AslRuntimeError(
                f"line {line}: 空の辞書の{name}は"
                "求められません"
            )
        for key, value in numbers.items():
            if value <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} のキー '{key}' の値は"
                    "正の数値で書いてください"
                )
        ordered_values = list(numbers.values())
        if all(
            value == ordered_values[0] for value in ordered_values
        ):
            # 📖 すべて同じ値なら平均もその値。対数を経由する
            # 丸め誤差を避ける（geometric_mean と同じ）。
            return float(ordered_values[0])
        if name == "geometric_mean_values":
            return math.exp(
                math.fsum(math.log(value) for value in numbers.values())
                / len(numbers)
            )
        smallest = min(numbers.values())
        return (
            len(numbers)
            * smallest
            / math.fsum(
                smallest / value for value in numbers.values()
            )
        )

    def _dict_expansion8_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の拡充 8（Phase 103）。検索・変換・集計のどれも
        # 元の辞書は変えず、新しい辞書・リストや値を返す。
        # 中身の値は参照で受け渡し、形の違う入力は行番号付き
        # 日本語エラーにする。
        target = self._require_dict(values[0], line, name)
        if name in (
            "keys_starting_with",
            "keys_ending_with",
            "keys_containing",
        ):
            # 📖 filter_key_prefix などと同じく、空の文字列を
            # 指定したら全てのキーが合う。並びは元の順のまま。
            pattern = values[1]
            labels = {
                "keys_starting_with": "接頭辞",
                "keys_ending_with": "接尾辞",
                "keys_containing": "部分",
            }
            if not isinstance(pattern, str):
                raise AslRuntimeError(
                    f"line {line}: {name} の{labels[name]}は"
                    "文字列で書いてください"
                )
            if name == "keys_starting_with":
                return [
                    key
                    for key in target
                    if key.startswith(pattern)
                ]
            if name == "keys_ending_with":
                return [
                    key for key in target if key.endswith(pattern)
                ]
            return [key for key in target if pattern in key]
        if name == "rename_key":
            # 📖 rename_keys の 1 キー版。並びは元の位置のまま、
            # 同じ名前への改名は写しをそのまま返す。改名先が
            # 別のキーと重なったら知らせる。
            old_key = self._require_key(values[1], line, name)
            new_key = values[2]
            if not isinstance(new_key, str):
                raise AslRuntimeError(
                    f"line {line}: rename_key の新しい名前は"
                    "文字列で書いてください"
                )
            if old_key not in target:
                raise AslRuntimeError(
                    f"line {line}: キー '{old_key}' は"
                    "辞書にありません"
                )
            if new_key != old_key and new_key in target:
                raise AslRuntimeError(
                    f"line {line}: rename_key の新しいキー "
                    f"'{new_key}' が重なっています"
                )
            return {
                new_key if key == old_key else key: value
                for key, value in target.items()
            }
        if name == "put_if_absent":
            # 📖 既にあるキーはそのまま、無いキーだけを末尾に
            # 足す（fill_defaults の 1 キー版）。
            key = self._require_key(values[1], line, name)
            result = dict(target)
            if key not in result:
                result[key] = values[2]
            return result
        if name == "replace_dict_value":
            # 📖 値の比べ方は == と同じ（入れ子は中身で比べ、
            # 1 と 1.0 は同じ、1 と true は別）。合う値が
            # 無ければ写しをそのまま返す。
            return {
                key: (
                    values[2]
                    if self._equal(value, values[1], set())
                    else value
                )
                for key, value in target.items()
            }
        if name == "drop_type":
            # 📖 filter_type の逆向き。型の名前は type_of が
            # 返す日本語の名前で指定する。
            type_name = values[1]
            if type_name not in ("数値", "文字列", "真偽値",
                                 "リスト", "辞書"):
                raise AslRuntimeError(
                    f"line {line}: drop_type の型は \"数値\" / "
                    "\"文字列\" / \"真偽値\" / \"リスト\" / \"辞書\" の"
                    "どれかで書いてください"
                )
            return {
                key: value
                for key, value in target.items()
                if self._type_builtin("type_of", value) != type_name
            }
        if name == "sort_dict_by_value_length":
            # 📖 向きは sort_dict_by_key_length と同じく省略・
            # "asc" が短い順、"desc" が長い順。対象は長さの
            # ある値（文字列・リスト・辞書）だけで、種類が
            # 混ざっていても長さで比べる。同じ長さの並びは
            # 元の順のまま。
            descending = self._sort_descending(values, line, name)
            for key, value in target.items():
                if not isinstance(value, (str, list, dict)):
                    raise AslRuntimeError(
                        f"line {line}: sort_dict_by_value_length "
                        f"のキー '{key}' の値は文字列・リスト・"
                        "辞書で書いてください"
                    )
            ordered = sorted(
                target.items(),
                key=lambda item: len(item[1]),
                reverse=descending,
            )
            return dict(ordered)
        if name == "key_length_counts":
            # 📖 キーの長さごとの件数を、長さの文字列表現を
            # キーにして短い順に返す。空の辞書は空の辞書。
            counts: dict[int, int] = {}
            for key in target:
                counts[len(key)] = counts.get(len(key), 0) + 1
            return {
                str(length): counts[length]
                for length in sorted(counts)
            }
        if name in ("longest_key", "shortest_key"):
            # 📖 同じ長さのキーが複数あれば、先に現れたものを
            # 返す。空の辞書は知らせる。
            if not target:
                raise AslRuntimeError(
                    f"line {line}: 空の辞書の{name}は"
                    "取り出せません"
                )
            if name == "longest_key":
                return max(target, key=len)
            return min(target, key=len)
        # 📖 sum_squares_values / root_mean_square_values。
        # 対象は有限の数値だけの辞書。二乗和は空の辞書で 0、
        # 二乗平均平方根は空の辞書では求められない。
        numbers = self._numeric_dict_values(target, line, name)
        if name == "sum_squares_values":
            if all(isinstance(value, int) for value in numbers.values()):
                return sum(
                    value * value for value in numbers.values()
                )
            try:
                total = math.fsum(
                    value * value for value in numbers.values()
                )
            except OverflowError:
                total = math.inf
            if not math.isfinite(total):
                raise AslRuntimeError(
                    f"line {line}: sum_squares_values の結果が"
                    "大きすぎます"
                )
            return total
        if not numbers:
            raise AslRuntimeError(
                f"line {line}: 空の辞書の{name}は求められません"
            )
        # 📖 一番大きい絶対値で割ってから二乗し、大きな値でも
        # 途中であふれないようにする。全部 0 なら 0。
        largest = max(abs(value) for value in numbers.values())
        if largest == 0:
            return 0.0
        try:
            result = largest * math.sqrt(
                math.fsum(
                    (value / largest) ** 2
                    for value in numbers.values()
                )
                / len(numbers)
            )
        except OverflowError:
            result = math.inf
        if not math.isfinite(result):
            raise AslRuntimeError(
                f"line {line}: {name} の結果が大きすぎます"
            )
        return result

    def _dict_expansion9_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の拡充 9（Phase 114）。抽出・変換・集計の
        # どれも元の辞書は変えず、新しい辞書・リストや値を
        # 返す。中身の値は参照で受け渡し、範囲外の指定や形の
        # 違う入力は行番号付き日本語エラーにする。
        target = self._require_dict(values[0], line, name)
        items = list(target.items())
        if name == "slice_entries":
            # 📖 slice_list と同じ流儀で、開始位置から終了位置
            # の手前までを取り出す。範囲外は知らせる。
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(
                values[2], line, name, "終了位置"
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: slice_entries の開始位置は "
                    "0 以上で書いてください"
                )
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: slice_entries の開始位置は"
                    "終了位置以下で書いてください"
                )
            if end > len(items):
                raise AslRuntimeError(
                    f"line {line}: slice_entries の終了位置 "
                    f"{end} は範囲外です"
                    f"（組は {len(items)} 個です）"
                )
            return dict(items[start:end])
        if name == "split_entries":
            # 📖 split_at と同じ流儀で、位置の組は後ろ側に
            # 入る。0 なら前が空、組の数と同じなら後ろが空。
            position = self._require_integer(
                values[1], line, name, "位置"
            )
            if position < 0 or position > len(items):
                raise AslRuntimeError(
                    f"line {line}: split_entries の位置 "
                    f"{position} は範囲外です"
                    f"（組は {len(items)} 個です）"
                )
            return [
                dict(items[:position]),
                dict(items[position:]),
            ]
        if name == "chunk_entries":
            # 📖 chunk と同じ流儀で、指定した大きさずつに
            # 分ける。空の辞書は空のリストになる。
            size = self._require_integer(
                values[1], line, name, "大きさ"
            )
            if size < 1:
                raise AslRuntimeError(
                    f"line {line}: chunk_entries の大きさは "
                    "1 以上で書いてください"
                )
            return [
                dict(items[start : start + size])
                for start in range(0, len(items), size)
            ]
        if name in ("keys_above_value", "keys_below_value"):
            # 📖 対象は有限の数値だけの辞書。しきい値と
            # 同じ値のキーはどちらにも含めない。並びは
            # 元の順のまま。
            threshold = values[1]
            if not _is_number(threshold) or not math.isfinite(
                threshold
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} のしきい値は"
                    "有限の数値で書いてください"
                )
            numbers = self._numeric_dict_values(target, line, name)
            if name == "keys_above_value":
                return [
                    key
                    for key, value in numbers.items()
                    if value > threshold
                ]
            return [
                key
                for key, value in numbers.items()
                if value < threshold
            ]
        if name == "remove_empty_values":
            # 📖 空の文字列・リスト・辞書の組だけを取り除く。
            # 0 と false は空ではないので残す。
            return {
                key: value
                for key, value in items
                if not (
                    isinstance(value, (str, list, dict))
                    and len(value) == 0
                )
            }
        if name == "fill_missing_keys":
            # 📖 キーの並びにあって辞書に無いキーだけを、
            # 書いた順に末尾へ足す。重なった指定は 1 回分。
            wanted = self._require_key_list(values[1], line, name)
            result = dict(target)
            for key in wanted:
                if key not in result:
                    result[key] = values[2]
            return result
        if name == "group_keys_by_type":
            # 📖 型の名前は type_of と同じ日本語の名前で、
            # 型は最初に現れた順、キーは元の順のまま。
            # 空の辞書は空の辞書になる。
            grouped: dict[str, list[str]] = {}
            for key, value in items:
                type_name = self._type_builtin("type_of", value)
                assert isinstance(type_name, str)
                grouped.setdefault(type_name, []).append(key)
            return grouped
        if name == "increment_values":
            # 📖 scale_values の加算版。対象は有限の数値だけ
            # の辞書で、足す数も有限の数値。結果があふれたら
            # 知らせる。
            amount = values[1]
            if not _is_number(amount) or not math.isfinite(amount):
                raise AslRuntimeError(
                    f"line {line}: increment_values の足す数は"
                    "有限の数値で書いてください"
                )
            numbers = self._numeric_dict_values(target, line, name)
            result: dict[str, object] = {}
            for key, value in numbers.items():
                total = value + amount
                if isinstance(total, float) and not math.isfinite(
                    total
                ):
                    raise AslRuntimeError(
                        f"line {line}: increment_values の"
                        f"キー '{key}' の結果が大きすぎます"
                    )
                result[key] = total
            return result
        # 📖 value_length_counts / total_value_length /
        # longest_value_key / shortest_value_key。対象は
        # 長さのある値（文字列・リスト・辞書）だけ。
        lengths: dict[str, int] = {}
        for key, value in items:
            if not isinstance(value, (str, list, dict)):
                raise AslRuntimeError(
                    f"line {line}: {name} のキー '{key}' の値は"
                    "文字列・リスト・辞書で書いてください"
                )
            lengths[key] = len(value)
        if name == "value_length_counts":
            # 📖 key_length_counts と同じく、長さの文字列表現
            # をキーにして短い順に返す。空の辞書は空の辞書。
            counts: dict[int, int] = {}
            for length in lengths.values():
                counts[length] = counts.get(length, 0) + 1
            return {
                str(length): counts[length]
                for length in sorted(counts)
            }
        if name == "total_value_length":
            return sum(lengths.values())
        # 📖 同じ長さのキーが複数あれば、先に現れたものを
        # 返す。空の辞書は知らせる。
        if not lengths:
            raise AslRuntimeError(
                f"line {line}: 空の辞書の{name}は"
                "取り出せません"
            )
        if name == "longest_value_key":
            return max(lengths, key=lambda key: lengths[key])
        return min(lengths, key=lambda key: lengths[key])

    def _dict_expansion10_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の拡充 10（Phase 125）。抽出・変換・集計の
        # どれも元の辞書は変えず、新しい辞書・リストや値を
        # 返す。中身の値は参照で受け渡し、範囲外の指定や形の
        # 違う入力は行番号付き日本語エラーにする。
        target = self._require_dict(values[0], line, name)
        items = list(target.items())
        if name in ("keys_at_least_value", "keys_at_most_value"):
            # 📖 keys_above_value / keys_below_value の対で、
            # しきい値と同じ値のキーも含める。対象は有限の
            # 数値だけの辞書で、並びは元の順のまま。
            threshold = values[1]
            if not _is_number(threshold) or not math.isfinite(
                threshold
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} のしきい値は"
                    "有限の数値で書いてください"
                )
            numbers = self._numeric_dict_values(target, line, name)
            if name == "keys_at_least_value":
                return [
                    key
                    for key, value in numbers.items()
                    if value >= threshold
                ]
            return [
                key
                for key, value in numbers.items()
                if value <= threshold
            ]
        if name == "center_entries":
            # 📖 center_elements と同じ流儀で、奇数個なら
            # 真ん中の 1 組、偶数個なら真ん中の 2 組を返す。
            if not items:
                raise AslRuntimeError(
                    f"line {line}: 空の辞書のcenter_entriesは"
                    "取り出せません"
                )
            middle = len(items) // 2
            if len(items) % 2:
                return dict(items[middle : middle + 1])
            return dict(items[middle - 1 : middle + 1])
        if name == "every_nth_entry":
            # 📖 every_nth と同じ流儀で、先頭の組から間隔
            # ごとに取り出す。間隔は 1 以上。
            step = self._require_integer(
                values[1], line, name, "間隔"
            )
            if step < 1:
                raise AslRuntimeError(
                    f"line {line}: every_nth_entry の間隔は "
                    "1 以上で書いてください"
                )
            return dict(items[::step])
        if name == "reverse_range_entries":
            # 📖 reverse_range と同じ流儀で、開始位置から
            # 終了位置の手前までの組だけを逆順にする。
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(
                values[2], line, name, "終了位置"
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: reverse_range_entries の"
                    "開始位置は 0 以上で書いてください"
                )
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: reverse_range_entries の"
                    "開始位置は終了位置以下で書いてください"
                )
            if end > len(items):
                raise AslRuntimeError(
                    f"line {line}: reverse_range_entries の"
                    f"終了位置 {end} は範囲外です"
                    f"（組は {len(items)} 個です）"
                )
            return dict(
                items[:start]
                + list(reversed(items[start:end]))
                + items[end:]
            )
        if name == "wrap_values":
            # 📖 文字列の値だけが対象で、前後に付けた新しい
            # 文字列にする。付ける文字列は空でもよい。
            prefix, suffix = values[1], values[2]
            if not isinstance(prefix, str):
                raise AslRuntimeError(
                    f"line {line}: wrap_values の前に付ける"
                    "文字列は文字列で書いてください"
                )
            if not isinstance(suffix, str):
                raise AslRuntimeError(
                    f"line {line}: wrap_values の後ろに付ける"
                    "文字列は文字列で書いてください"
                )
            result: dict[str, object] = {}
            for key, value in items:
                if not isinstance(value, str):
                    raise AslRuntimeError(
                        f"line {line}: wrap_values のキー "
                        f"'{key}' の値は文字列で書いてください"
                    )
                result[key] = prefix + value + suffix
            return result
        if name == "average_value_length":
            # 📖 total_value_length と同じく、長さのある値
            # （文字列・リスト・辞書）だけが対象。空の辞書は
            # 平均を求められないので知らせる。
            if not items:
                raise AslRuntimeError(
                    f"line {line}: 空の辞書の平均は"
                    "求められません"
                )
            total = 0
            for key, value in items:
                if not isinstance(value, (str, list, dict)):
                    raise AslRuntimeError(
                        f"line {line}: average_value_length の"
                        f"キー '{key}' の値は文字列・リスト・"
                        "辞書で書いてください"
                    )
                total += len(value)
            return total / len(items)
        # 📖 negate_values / absolute_values /
        # reciprocal_values / count_positive_values /
        # count_negative_values / count_zero_values。
        # 対象は有限の数値だけの辞書。
        numbers = self._numeric_dict_values(target, line, name)
        if name == "count_positive_values":
            return sum(1 for value in numbers.values() if value > 0)
        if name == "count_negative_values":
            return sum(1 for value in numbers.values() if value < 0)
        if name == "count_zero_values":
            return sum(1 for value in numbers.values() if value == 0)
        converted: dict[str, object] = {}
        for key, value in numbers.items():
            if name == "negate_values":
                converted[key] = -value
            elif name == "absolute_values":
                converted[key] = abs(value)
            else:
                # 📖 0 の逆数は求められない。結果があふれたら
                # 知らせる（increment_values と同じ流儀）。
                if value == 0:
                    raise AslRuntimeError(
                        f"line {line}: reciprocal_values のキー "
                        f"'{key}' の値は 0 ではない数値で"
                        "書いてください"
                    )
                reciprocal = 1 / value
                if not math.isfinite(reciprocal):
                    raise AslRuntimeError(
                        f"line {line}: reciprocal_values の"
                        f"キー '{key}' の結果が大きすぎます"
                    )
                converted[key] = reciprocal
        return converted

    def _dict_expansion11_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📖 辞書の拡充 11（Phase 136）。抽出・変換・集計の
        # どれも元の辞書は変えず、新しい辞書・リストや値を
        # 返す。中身の値は参照で受け渡し、範囲外の指定や形の
        # 違う入力は行番号付き日本語エラーにする。
        target = self._require_dict(values[0], line, name)
        items = list(target.items())
        if name in ("first_half_entries", "second_half_entries"):
            # 📖 first_half / second_half と同じ流儀で、
            # 奇数個では真ん中の組を前半に入れる。
            # 空の辞書はどちらも空の辞書。
            middle = (len(items) + 1) // 2
            if name == "first_half_entries":
                return dict(items[:middle])
            return dict(items[middle:])
        if name in ("even_index_entries", "odd_index_entries"):
            # 📖 位置は 0 始まり。偶数位置は先頭の組から、
            # 奇数位置は 2 番目の組から 1 つおきに取り出す。
            start = 0 if name == "even_index_entries" else 1
            return dict(items[start::2])
        if name in ("sort_range_entries", "rotate_range_entries"):
            # 📖 終了位置の組は範囲に含めない
            # （reverse_range_entries と同じ流儀）。
            # 空の範囲は写し。
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(
                values[2], line, name, "終了位置"
            )
            if start < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の開始位置は "
                    "0 以上で書いてください"
                )
            if start > end:
                raise AslRuntimeError(
                    f"line {line}: {name} の開始位置は"
                    "終了位置以下で書いてください"
                )
            if end > len(items):
                raise AslRuntimeError(
                    f"line {line}: {name} の終了位置 {end} は"
                    f"範囲外です（組は {len(items)} 個です）"
                )
            segment = list(items[start:end])
            if name == "sort_range_entries":
                # 📖 範囲の中だけを値の小さい順に並び替える。
                # 同じ値では元の順のまま。対象は値が有限の
                # 数値だけか文字列だけの範囲。
                self._require_orderable_dict_values(
                    segment, line, name
                )
                segment.sort(key=lambda item: item[1])
            else:
                # 📖 正の数だけ左へ、負の数だけ右へ回す。
                # 範囲の長さで割った余りだけずらす。
                shift = self._require_integer(
                    values[3], line, name, "ずらす数"
                )
                if segment:
                    shift %= len(segment)
                    segment = segment[shift:] + segment[:shift]
            return dict(items[:start] + segment + items[end:])
        if name in ("keys_between_values", "count_values_between"):
            # 📖 下限から上限まで（両端を含む）に値が入る
            # キーとその件数。対象は有限の数値だけの辞書で、
            # 並びは元の順のまま。
            low, high = values[1], values[2]
            for bound in (low, high):
                if not _is_number(bound) or not math.isfinite(
                    bound
                ):
                    raise AslRuntimeError(
                        f"line {line}: {name} の下限と上限は"
                        "有限の数値で書いてください"
                    )
            if low > high:
                raise AslRuntimeError(
                    f"line {line}: {name} の下限は"
                    "上限以下で書いてください"
                )
            numbers = self._numeric_dict_values(target, line, name)
            keys = [
                key
                for key, value in numbers.items()
                if low <= value <= high
            ]
            if name == "keys_between_values":
                return keys
            return len(keys)
        if name in ("square_values", "sqrt_values", "sign_values"):
            # 📖 対象は有限の数値だけの辞書。2 乗は整数なら
            # 整数のまま、平方根は 0 以上の値だけ、符号は
            # 正なら 1、負なら -1、0 なら 0。
            numbers = self._numeric_dict_values(target, line, name)
            converted: dict[str, object] = {}
            for key, value in numbers.items():
                if name == "sign_values":
                    converted[key] = (
                        1 if value > 0 else -1 if value < 0 else 0
                    )
                elif name == "sqrt_values":
                    if value < 0:
                        raise AslRuntimeError(
                            f"line {line}: sqrt_values のキー "
                            f"'{key}' の値は 0 以上の数値で"
                            "書いてください"
                        )
                    converted[key] = math.sqrt(value)
                else:
                    try:
                        squared = value * value
                    except OverflowError:
                        raise AslRuntimeError(
                            f"line {line}: square_values のキー "
                            f"'{key}' の結果が大きすぎます"
                        ) from None
                    if isinstance(squared, float) and not (
                        math.isfinite(squared)
                    ):
                        raise AslRuntimeError(
                            f"line {line}: square_values のキー "
                            f"'{key}' の結果が大きすぎます"
                        )
                    converted[key] = squared
            return converted
        # 📖 remove_min_entry / remove_max_entry。値が最小・
        # 最大の組を 1 組だけ取り除く。同じ値が複数ある
        # 場合は最初に現れたものを取る。対象は値が有限の
        # 数値だけか文字列だけの辞書。
        if not items:
            raise AslRuntimeError(
                f"line {line}: 空の辞書には {name} "
                "できる組がありません"
            )
        self._require_orderable_dict_values(items, line, name)
        if name == "remove_min_entry":
            index = min(
                range(len(items)), key=lambda i: items[i][1]
            )
        else:
            index = max(
                range(len(items)), key=lambda i: items[i][1]
            )
        return dict(items[:index] + items[index + 1 :])

    @staticmethod
    def _require_orderable_dict_values(
        items: list[tuple[str, object]], line: int, name: str
    ) -> None:
        # 📖 値の順番を決められるのは、値が有限の数値だけか
        # 文字列だけの組（sort_dict_by_value と同じ）。
        # 真偽値や混ざった型は知らせる。
        values = [value for _, value in items]
        if not (
            all(
                _is_number(value) and math.isfinite(value)
                for value in values
            )
            or all(isinstance(value, str) for value in values)
        ):
            raise AslRuntimeError(
                f"line {line}: {name} できるのは"
                "値が有限の数値だけか文字列だけの辞書です"
            )

    @staticmethod
    def _round_dict_value(
        value: int | float, digits: int, line: int
    ) -> int | float:
        # 📖 round_to と同じ決まりで 1 つの値を丸める。
        if isinstance(value, int) and digits >= 0:
            return value
        decimal_value = (
            Decimal(value)
            if isinstance(value, int)
            else Decimal(str(value))
        )
        precision = max(
            50,
            len(decimal_value.as_tuple().digits) + abs(digits) + 10,
            decimal_value.adjusted() + abs(digits) + 10
            if decimal_value
            else 50,
        )
        with localcontext() as context:
            context.prec = precision
            rounded = decimal_value.quantize(
                Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP
            )
        if digits < 0:
            return int(rounded)
        result = float(rounded)
        if not math.isfinite(result):
            raise AslRuntimeError(
                f"line {line}: round_values の結果が"
                "大きすぎます"
            )
        return result

    def _map_keys_builtin(
        self, target: dict, operation: object, line: int
    ) -> dict[str, object]:
        # 📖 キーの変換は map_values と同じく名前で指定する。
        # 変換後のキーが空になったり重なったりしたら、黙って
        # 上書きせず知らせる。並びは元の位置のまま。
        if operation not in ("upper", "lower", "trim"):
            raise AslRuntimeError(
                f"line {line}: map_keys の変換は \"upper\" / "
                "\"lower\" / \"trim\" のどれかで書いてください"
            )
        result: dict[str, object] = {}
        for key, value in target.items():
            if operation == "upper":
                new_key = key.upper()
            elif operation == "lower":
                new_key = key.lower()
            else:
                new_key = key.strip()
            if not new_key:
                raise AslRuntimeError(
                    f"line {line}: map_keys のキー '{key}' は"
                    "変換すると空になります"
                )
            if new_key in result:
                raise AslRuntimeError(
                    f"line {line}: map_keys の新しいキー "
                    f"'{new_key}' が重なっています"
                )
            result[new_key] = value
        return result

    @staticmethod
    def _unflatten_dict(
        target: dict, separator: str, line: int
    ) -> dict[str, object]:
        # 📖 flatten_dict の逆向き。区切りでキーを分けて入れ子
        # に戻す。空の部分、値と入れ子の衝突、重なりは知らせる。
        result: dict[str, object] = {}
        created: set[int] = set()
        for key, value in target.items():
            parts = key.split(separator)
            if any(not part for part in parts):
                raise AslRuntimeError(
                    f"line {line}: unflatten_dict のキー "
                    f"'{key}' に空の部分があります"
                )
            current = result
            for part in parts[:-1]:
                existing = current.get(part)
                if part not in current:
                    nested: dict[str, object] = {}
                    current[part] = nested
                    created.add(id(nested))
                    current = nested
                elif isinstance(existing, dict) and (
                    id(existing) in created
                ):
                    current = existing
                else:
                    raise AslRuntimeError(
                        f"line {line}: unflatten_dict のキー "
                        f"'{key}' が他のキーと衝突しています"
                    )
            last = parts[-1]
            if last in current:
                raise AslRuntimeError(
                    f"line {line}: unflatten_dict のキー "
                    f"'{key}' が他のキーと衝突しています"
                )
            current[last] = value
        return result

    def _ranked_entries_builtin(
        self, name: str, target: dict, count_value: object, line: int
    ) -> list[dict[str, object]]:
        # 📖 上位・下位の組は min_entry / max_entry と同じく、
        # 数値だけ・文字列だけの辞書が対象。同点は元の順の
        # まま、個数が要素数より多ければある分だけ返す。
        count = self._require_integer(count_value, line, name, "個数")
        if count < 0:
            raise AslRuntimeError(
                f"line {line}: {name} の個数は "
                "0 以上で書いてください"
            )
        if count == 0 or not target:
            return []
        kinds = {
            "数値" if _is_number(value) else "文字列"
            for value in target.values()
            if _is_number(value) or isinstance(value, str)
        }
        if len(kinds) != 1 or any(
            not (_is_number(value) or isinstance(value, str))
            for value in target.values()
        ):
            raise AslRuntimeError(
                f"line {line}: {name} できるのは"
                "値が数値だけ・文字列だけの辞書です"
            )
        if kinds == {"数値"} and any(
            not math.isfinite(value)
            for value in target.values()
            if _is_number(value)
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の値は"
                "有限の数値で書いてください"
            )
        ordered = sorted(
            target.items(),
            key=lambda item: item[1],
            reverse=name == "top_entries",
        )
        return [
            {"key": key, "value": value}
            for key, value in ordered[:count]
        ]

    @staticmethod
    def _require_path_keys(
        name: str, path: object, line: int
    ) -> list[str]:
        # 📖 パスの形は get_path と同じ決まりで確かめる。
        if not isinstance(path, list) or not path:
            raise AslRuntimeError(
                f"line {line}: {name} のパスは空でない文字列の"
                "リストで書いてください"
            )
        for index, key in enumerate(path, start=1):
            if not isinstance(key, str):
                raise AslRuntimeError(
                    f"line {line}: {name} のパスの {index} 番目は"
                    "文字列で書いてください"
                )
        return list(path)

    def _set_path_dict(
        self,
        target: dict,
        path: list[str],
        value: object,
        line: int,
    ) -> dict[str, object]:
        # 📖 パスの途中が無ければ辞書を作りながら進む。途中が
        # 辞書でない値なら黙って上書きせず知らせる。元の辞書は
        # 変えず、たどった場所だけを写し替える。
        result = dict(target)
        key = path[0]
        if len(path) == 1:
            result[key] = value
            return result
        existing = target.get(key)
        if key not in target:
            existing = {}
        elif not isinstance(existing, dict):
            raise AslRuntimeError(
                f"line {line}: set_path のキー '{key}' の"
                "手前は辞書ではありません"
            )
        result[key] = self._set_path_dict(
            existing, path[1:], value, line
        )
        return result

    def _remove_path_dict(
        self, target: dict, path: list[str], line: int
    ) -> dict[str, object]:
        # 📖 パスの先のキーを取り除いた新しい辞書を返す。無い
        # キー・辞書でない途中は知らせ、空になった親は残す。
        key = path[0]
        if key not in target:
            raise AslRuntimeError(
                f"line {line}: キー '{key}' は辞書にありません"
            )
        result = dict(target)
        if len(path) == 1:
            del result[key]
            return result
        existing = target[key]
        if not isinstance(existing, dict):
            raise AslRuntimeError(
                f"line {line}: remove_path のキー '{path[1]}' の"
                "手前は辞書ではありません"
            )
        result[key] = self._remove_path_dict(
            existing, path[1:], line
        )
        return result

    @staticmethod
    def _numeric_dict_values(
        target: dict, line: int, name: str
    ) -> dict[str, int | float]:
        # 📖 集計と倍率変換は有限の数値だけが対象。真偽値は
        # 数値として扱わず、どのキーか分かる形で知らせる。
        numbers: dict[str, int | float] = {}
        for key, value in target.items():
            if not _is_number(value) or not math.isfinite(value):
                raise AslRuntimeError(
                    f"line {line}: {name} のキー '{key}' の値は"
                    "有限の数値で書いてください"
                )
            numbers[key] = value
        return numbers

    def _extreme_entry_builtin(
        self, name: str, target: dict, line: int
    ) -> dict[str, object]:
        # 📖 最小・最大の組は sort_dict_by_value と同じく、
        # 数値だけ・文字列だけの辞書が対象。同点は先に
        # 現れたキーを返し、空の辞書は知らせる。
        if not target:
            raise AslRuntimeError(
                f"line {line}: 空の辞書の{name}は"
                "取り出せません"
            )
        kinds = {
            "数値" if _is_number(value) else "文字列"
            for value in target.values()
            if _is_number(value) or isinstance(value, str)
        }
        if len(kinds) != 1 or any(
            not (_is_number(value) or isinstance(value, str))
            for value in target.values()
        ):
            raise AslRuntimeError(
                f"line {line}: {name} できるのは"
                "値が数値だけ・文字列だけの辞書です"
            )
        if kinds == {"数値"} and any(
            not math.isfinite(value)
            for value in target.values()
            if _is_number(value)
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の値は"
                "有限の数値で書いてください"
            )
        pick = min if name == "min_entry" else max
        key, value = pick(
            target.items(), key=lambda item: item[1]
        )
        return {"key": key, "value": value}

    def _deep_merge_dicts(
        self, target: dict, other: dict
    ) -> dict[str, object]:
        # 📖 両方とも辞書のキーは中まで結合し、それ以外は
        # 右側の値にする。並びは merge_dicts と同じく左の
        # 順のまま、新しいキーが後ろに付く。
        result: dict[str, object] = {}
        for key, value in target.items():
            if key not in other:
                result[key] = value
            elif isinstance(value, dict) and isinstance(
                other[key], dict
            ):
                result[key] = self._deep_merge_dicts(
                    value, other[key]
                )
            else:
                result[key] = other[key]
        for key, value in other.items():
            if key not in target:
                result[key] = value
        return result

    def _flatten_dict_into(
        self,
        target: dict,
        prefix: str,
        separator: str,
        result: dict[str, object],
        line: int,
    ) -> None:
        # 📖 入れ子の辞書を区切りでつないだキーに平ら化する。
        # 空の辞書とリストは値のまま残し、平ら化したキーが
        # 重なったら黙って上書きせず知らせる。
        for key, value in target.items():
            flat_key = prefix + key if not prefix else (
                prefix + separator + key
            )
            if isinstance(value, dict) and value:
                self._flatten_dict_into(
                    value, flat_key, separator, result, line
                )
            elif flat_key in result:
                raise AslRuntimeError(
                    f"line {line}: flatten_dict のキー "
                    f"'{flat_key}' が重なっています"
                )
            else:
                result[flat_key] = value

    # 📌 JSON の読み書き（Phase 13）とデータ形式の拡充（Phase 41 / 52）
    def _json_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧾 parse_json は JSON 文字列を値にし、to_json は値を
        # JSON 文字列にする。辞書・リスト・文字列・数値・真偽値は
        # そのまま行き来できる。言語に無い null（入れ子の中も）は
        # 黙って別の値にせず日本語エラーにする。NaN / Infinity の
        # ような JSON の形でない定数や、大きすぎる数値も同じ。
        # Phase 41 では検証（is_valid_json）・整形（format_json /
        # to_json_pretty）・圧縮（minify_json）と、1 行に 1 つの
        # JSON を並べる JSON Lines の読み書きを足した。整形・圧縮
        # も parse_json と同じ決まりで読み、null などは知らせる。
        # Phase 52 では JSON Lines の検証、キーを文字コード順に
        # 並び替えた整形、辞書の JSON のキー一覧を足した。
        if name in ("is_valid_json", "is_valid_json_lines"):
            text = self._require_string(values[0], line, name)
            try:
                if name == "is_valid_json":
                    self._parse_json_text(text, line)
                else:
                    self._parse_json_lines_text(text, line)
            except AslRuntimeError:
                return False
            return True
        if name in (
            "parse_json",
            "format_json",
            "minify_json",
            "sort_json",
            "json_keys",
        ):
            text = self._require_string(values[0], line, name)
            value = self._parse_json_text(text, line)
            if name == "parse_json":
                return value
            if name == "json_keys":
                if not isinstance(value, dict):
                    raise AslRuntimeError(
                        f"line {line}: json_keys に渡せるのは"
                        "辞書の JSON だけです"
                    )
                return list(value.keys())
            if name == "minify_json":
                return self._dump_json(value, line, compact=True)
            indent = self._json_indent(name, values, line)
            return self._dump_json(
                value,
                line,
                indent=indent,
                sort_keys=name == "sort_json",
            )
        if name == "parse_json_lines":
            text = self._require_string(values[0], line, name)
            return self._parse_json_lines_text(text, line)
        if name == "to_json_lines":
            items = self._require_list(values[0], line, name)
            lines = []
            for index, item in enumerate(items, start=1):
                try:
                    lines.append(self._dump_json(item, line))
                except AslRuntimeError as error:
                    raise AslRuntimeError(
                        f"{error}（{index} 番目の要素）"
                    ) from None
            return "".join(f"{text}\n" for text in lines)
        # 🧾 to_json は表示形式に近い形（キーは入れた順、日本語は
        # そのまま）で書く。文字列の中の引用符・改行などは JSON の
        # 決まりで逃がすので、parse_json でそのまま読み戻せる。
        # to_json_pretty は字下げして読みやすく書く（最後に改行は
        # 付けない）。to_json_sorted は入れ子の辞書も含め、キーを
        # 文字コード順に並び替えて字下げする。
        if name in ("to_json_pretty", "to_json_sorted"):
            indent = self._json_indent(name, values, line)
            return self._dump_json(
                values[0],
                line,
                indent=indent,
                sort_keys=name == "to_json_sorted",
            )
        return self._dump_json(values[0], line)

    def _parse_json_lines_text(
        self, text: str, line: int
    ) -> list[object]:
        # 🧾 1 行に 1 件の JSON を読み、空行は読み飛ばす。読めない
        # 行は JSON Lines の中の行番号を付けて知らせる。
        result: list[object] = []
        for number, row in enumerate(text.splitlines(), start=1):
            if not row.strip():
                continue
            try:
                result.append(self._parse_json_text(row, line))
            except AslRuntimeError as error:
                raise AslRuntimeError(
                    f"{error}（JSON Lines の {number} 行目）"
                ) from None
        return result

    def _parse_json_text(self, text: str, line: int) -> object:
        # 🧾 JSON 文字列を値にする。読めない形・大きすぎる数値・
        # 深すぎる入れ子・null は、行番号付きの日本語エラー。
        try:
            value = json.loads(text)
        except json.JSONDecodeError as error:
            raise AslRuntimeError(
                f"line {line}: JSON として読めません"
                f"（JSON の {error.lineno} 行目 "
                f"{error.colno} 列目付近）"
            ) from None
        except ValueError:
            # 🧾 桁数の上限を超える整数など。
            raise AslRuntimeError(
                f"line {line}: JSON の数値が大きすぎます"
            ) from None
        except RecursionError:
            raise AslRuntimeError(
                f"line {line}: JSON の入れ子が深すぎます"
            ) from None
        self._check_json_value(value, line)
        return value

    def _dump_json(
        self,
        value: object,
        line: int,
        *,
        indent: int | None = None,
        compact: bool = False,
        sort_keys: bool = False,
    ) -> str:
        # 🧾 値を JSON 文字列にする。キーは入れた順、日本語は
        # そのまま。compact は空白を除いた形、indent は字下げの
        # 幅（半角空白の数）。sort_keys のときだけ、入れ子の辞書も
        # 含めてキーを文字コード順に並び替える。
        self._check_json_value(value, line, for_write=True)
        try:
            if compact:
                return json.dumps(
                    value,
                    ensure_ascii=False,
                    separators=(",", ":"),
                    sort_keys=sort_keys,
                )
            return json.dumps(
                value,
                ensure_ascii=False,
                indent=indent,
                sort_keys=sort_keys,
            )
        except ValueError:
            # 🧾 桁数の上限を超える整数など。
            raise AslRuntimeError(
                f"line {line}: 数値が大きすぎて JSON にできません"
            ) from None
        except RecursionError:
            raise AslRuntimeError(
                f"line {line}: 入れ子が深すぎて JSON にできません"
            ) from None

    @staticmethod
    def _json_indent(
        name: str, values: list[object], line: int
    ) -> int:
        # 🧾 整形の字下げ幅は省略時 2 で、0 から 8 までの整数
        # （整数値の小数もよい。真偽値は数として扱わない）。
        if len(values) < 2:
            return 2
        width = values[1]
        if not _is_number(width) or (
            isinstance(width, float) and not width.is_integer()
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の字下げの幅は"
                "整数で書いてください"
            )
        if not 0 <= int(width) <= 8:
            raise AslRuntimeError(
                f"line {line}: {name} の字下げの幅は"
                "0 から 8 までです"
            )
        return int(width)

    @classmethod
    def _check_json_value(
        cls, value: object, line: int, *, for_write: bool = False
    ) -> None:
        # 🧾 JSON と行き来できる値か確かめる。読む側では null と
        # 有限でない数値を弾き、書く側では自分自身を含む
        # リスト・辞書と有限でない数値を弾く（表示の [...] の
        # ような省略は、読み戻せなくなるのでしない）。
        cls._check_json_inner(value, line, for_write, set())

    @classmethod
    def _check_json_inner(
        cls,
        value: object,
        line: int,
        for_write: bool,
        seen: set[int],
    ) -> None:
        if value is None:
            raise AslRuntimeError(
                f"line {line}: JSON の null はこの言語の値に"
                "できません"
            )
        if isinstance(value, float) and not math.isfinite(value):
            if for_write:
                raise AslRuntimeError(
                    f"line {line}: 大きすぎる数値は JSON に"
                    "できません"
                )
            raise AslRuntimeError(
                f"line {line}: JSON として読めません"
                "（数値が大きすぎます）"
            )
        if isinstance(value, (list, dict)):
            if id(value) in seen:
                raise AslRuntimeError(
                    f"line {line}: 自分自身を含む値は JSON に"
                    "できません"
                )
            seen.add(id(value))
            try:
                items = (
                    value.values() if isinstance(value, dict) else value
                )
                for item in items:
                    cls._check_json_inner(item, line, for_write, seen)
            except RecursionError:
                raise AslRuntimeError(
                    f"line {line}: 入れ子が深すぎます"
                ) from None
            finally:
                seen.discard(id(value))

    # 📌 CSV の読み書き（Phase 26）とデータ形式の拡充（Phase 41 / 52）
    def _csv_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📊 parse_csv / to_csv は行（文字列などのリスト）の
        # リストと CSV 文字列を行き来し、parse_csv_records /
        # to_csv_records は 1 行目を見出しとして辞書のリストと
        # 行き来する。区切りは省略時カンマで、2 番目の引数で
        # 1 文字だけ指定できる（タブは書きにくいため "tab" と
        # 書く）。読んだ値は
        # 変換せずすべて文字列にする（数として使うときは number
        # で変換）。Phase 41 では検証（is_valid_csv）と見出しの
        # 取り出し（csv_header）も足した。Phase 52 では行数と
        # 列数を辞書で返す csv_shape も足した（見出し行も行数に
        # 数え、空の CSV はどちらも 0）。
        delimiter = self._csv_delimiter(name, values, line)
        if name in (
            "parse_csv",
            "parse_csv_records",
            "is_valid_csv",
            "csv_header",
            "csv_shape",
        ):
            text = values[0]
            if not isinstance(text, str):
                raise AslRuntimeError(
                    f"line {line}: {name} に渡せるのは文字列だけです"
                )
            if name == "is_valid_csv":
                try:
                    self._parse_csv_rows(text, line, delimiter)
                except AslRuntimeError:
                    return False
                return True
            rows = self._parse_csv_rows(text, line, delimiter)
            if name == "parse_csv":
                return [row for row, _ in rows]
            if name == "csv_header":
                return list(rows[0][0]) if rows else []
            if name == "csv_shape":
                return {
                    "rows": len(rows),
                    "columns": len(rows[0][0]) if rows else 0,
                }
            return self._csv_records(rows, line)
        if name == "to_csv":
            rows = self._require_list(values[0], line, name)
            return self._to_csv_text(rows, line, name, delimiter)
        records = self._require_list(values[0], line, name)
        return self._to_csv_records_text(
            records, line, name, delimiter
        )

    @staticmethod
    def _csv_delimiter(
        name: str, values: list[object], line: int
    ) -> str:
        # 📊 区切り文字は省略時カンマ。指定する場合は 1 文字で、
        # 引用符・改行・BOM・書けない文字は区切りにできない
        # （読み書きの決まりとぶつかるため）。
        if len(values) < 2:
            return ","
        delimiter = values[1]
        if delimiter == "tab":
            return "\t"
        if not isinstance(delimiter, str) or len(delimiter) != 1:
            raise AslRuntimeError(
                f"line {line}: {name} の区切り文字は"
                '1 文字の文字列か "tab" で書いてください'
            )
        if delimiter in '"\r\n\ufeff\x00':
            raise AslRuntimeError(
                f"line {line}: {name} の区切り文字に"
                "その文字は使えません"
            )
        return delimiter

    @staticmethod
    def _parse_csv_rows(
        text: str, line: int, delimiter: str = ","
    ) -> list[tuple[list[str], int]]:
        # 📊 先頭の BOM（表計算ソフトが付ける目印）は読み飛ばす。
        # 改行は LF / CRLF / CR のどれでも行の区切りにし、引用符で
        # 囲んだ中のカンマ・引用符（2 つ重ね）・改行は値の一部と
        # して読む。空行は読み飛ばし（空の値 1 つだけの行は
        # "" と書く）、列数が最初の行と違う行は書き間違いとして
        # CSV の中の行番号付きで知らせる。
        if text.startswith("\ufeff"):
            text = text[1:]
        reader = csv.reader(
            io.StringIO(text, newline=""),
            delimiter=delimiter,
            strict=True,
        )
        rows: list[tuple[list[str], int]] = []
        try:
            for row in reader:
                if not row:
                    continue
                if rows and len(row) != len(rows[0][0]):
                    raise AslRuntimeError(
                        f"line {line}: CSV として読めません"
                        f"（CSV の {reader.line_num} 行目は "
                        f"{len(row)} 列ですが、最初の行は "
                        f"{len(rows[0][0])} 列です）"
                    )
                rows.append((row, reader.line_num))
        except csv.Error:
            raise AslRuntimeError(
                f"line {line}: CSV として読めません"
                f"（CSV の {max(reader.line_num, 1)} 行目付近）"
            ) from None
        return rows

    @staticmethod
    def _csv_records(
        rows: list[tuple[list[str], int]],
        line: int,
        label: str = "CSV",
    ) -> list[dict[str, str]]:
        # 📊 1 行目を見出しとして、残りの行を辞書にする。見出しが
        # 空・重なっていると辞書で表せないため日本語エラーにする。
        # 見出しだけ・空の CSV は空のリストを返す。Markdown 表の
        # 変換でも同じ決まりを使い、呼び名だけを変える。
        if not rows:
            return []
        header, header_line = rows[0]
        seen: set[str] = set()
        for key in header:
            if not key:
                raise AslRuntimeError(
                    f"line {line}: {label} の見出しは空にできません"
                    f"（{label} の {header_line} 行目）"
                )
            if key in seen:
                raise AslRuntimeError(
                    f"line {line}: {label} の見出し '{key}' が"
                    f"重なっています（{label} の {header_line} 行目）"
                )
            seen.add(key)
        return [
            dict(zip(header, row, strict=True)) for row, _ in rows[1:]
        ]

    def _to_csv_text(
        self,
        rows: list[object],
        line: int,
        name: str,
        delimiter: str = ",",
    ) -> str:
        # 📊 行のリストを CSV 文字列にする。各行はリストで、列数は
        # 最初の行にそろえる。空のリストは空の文字列を返す。
        fields: list[list[str]] = []
        for index, row in enumerate(rows, start=1):
            if not isinstance(row, list):
                raise AslRuntimeError(
                    f"line {line}: {name} の {index} 行目は"
                    "リストで書いてください"
                )
            if not row:
                raise AslRuntimeError(
                    f"line {line}: {name} の {index} 行目は"
                    "空のリストにできません"
                )
            if fields and len(row) != len(fields[0]):
                raise AslRuntimeError(
                    f"line {line}: {name} の {index} 行目は "
                    f"{len(row)} 列ですが、最初の行は "
                    f"{len(fields[0])} 列です"
                )
            fields.append(
                [
                    self._csv_field(value, line, name, index, column)
                    for column, value in enumerate(row, start=1)
                ]
            )
        return self._csv_text(fields, delimiter)

    def _to_csv_records_text(
        self,
        records: list[object],
        line: int,
        name: str,
        delimiter: str = ",",
    ) -> str:
        # 📊 辞書のリストを、見出し行付きの CSV 文字列にする。
        # 見出しはキーが最初に現れた順に集め、無いキーの場所は
        # 空の値にする。空のリストは空の文字列を返す。
        if not records:
            return ""
        header: list[str] = []
        for index, record in enumerate(records, start=1):
            if not isinstance(record, dict):
                raise AslRuntimeError(
                    f"line {line}: {name} の {index} 件目は"
                    "辞書で書いてください"
                )
            for key in record:
                if not key:
                    raise AslRuntimeError(
                        f"line {line}: {name} の見出しになるキーは"
                        "空にできません"
                    )
                if key not in header:
                    header.append(key)
        if not header:
            raise AslRuntimeError(
                f"line {line}: {name} には見出しになるキーが"
                "ありません"
            )
        fields = [header]
        for index, record in enumerate(records, start=1):
            assert isinstance(record, dict)
            fields.append(
                [
                    self._csv_field(
                        record.get(key, ""), line, name, index, column
                    )
                    for column, key in enumerate(header, start=1)
                ]
            )
        return self._csv_text(fields, delimiter)

    @staticmethod
    def _csv_field(
        value: object, line: int, name: str, row: int, column: int
    ) -> str:
        # 📊 CSV の値にできるのは文字列・数値・真偽値だけ。真偽値は
        # true / false、数値は表示形式で書く。リスト・辞書や
        # 有限でない数値は、読み戻せなくなるため日本語エラー。
        if isinstance(value, str):
            text = value
        elif isinstance(value, bool):
            text = "true" if value else "false"
        elif _is_number(value):
            if isinstance(value, float) and not math.isfinite(value):
                raise AslRuntimeError(
                    f"line {line}: {name} の {row} 行目 {column} 列目の"
                    "数値が大きすぎて CSV にできません"
                )
            try:
                text = str(value)
            except ValueError:
                # 📊 桁数の上限を超える整数など。
                raise AslRuntimeError(
                    f"line {line}: {name} の {row} 行目 {column} 列目の"
                    "数値が大きすぎて CSV にできません"
                ) from None
        else:
            raise AslRuntimeError(
                f"line {line}: {name} の {row} 行目 {column} 列目に"
                "書けるのは文字列か数値か真偽値だけです"
            )
        if "\x00" in text:
            raise AslRuntimeError(
                f"line {line}: {name} の {row} 行目 {column} 列目に"
                "書けない文字が含まれています"
            )
        return text

    @staticmethod
    def _csv_text(
        fields: list[list[str]], delimiter: str = ","
    ) -> str:
        # 📊 区切り文字・引用符・改行を含む値と、前後に空白の
        # ある値は引用符で囲み、中の引用符は 2 つ重ねる。行の
        # 区切りは LF で、最後の行にも付ける（空のリストは空の
        # 文字列）。
        lines = []
        for row in fields:
            cells = []
            for field in row:
                if (
                    field != field.strip()
                    or any(
                        char in field
                        for char in delimiter + '"\r\n'
                    )
                    or field.startswith("\ufeff")
                    or (len(row) == 1 and not field)
                ):
                    cells.append('"' + field.replace('"', '""') + '"')
                else:
                    cells.append(field)
            lines.append(delimiter.join(cells))
        return "".join(f"{text}\n" for text in lines)

    # 📌 データ形式の拡充（Phase 52 / 63 / 74 / 85）
    def _data_format_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🧾 JSON と CSV の相互変換、クエリ文字列、キーと値の行、
        # Markdown 表を扱う。どれも新しい値の型は作らず、文字列・
        # 辞書・リストで行き来する。重なったキーや列数の違いなど、
        # 黙って捨てると情報が失われる形は日本語エラーにする。
        # Phase 63 では既存形式の検証、INI の読み書き、形式同士の
        # 変換、CSV の整形と並び替え、JSON の深さを足した。
        # 🧾 Phase 74 では TOML の読み書きと検証、INI・キーと値の
        # 行と JSON の変換、整形と並び替え、CSV の列の取り出し、
        # Markdown 表の形を足した。
        # 🧾 Phase 85 では TOML・クエリ文字列・Markdown 表と JSON
        # の変換、TOML と Markdown 表の整形と並び替え、Markdown
        # 表の列の取り出し、CSV の転置と行の逆順を足した。
        # 🧾 Phase 96 では形式同士の変換、キーと値の行と
        # JSON Lines の整形、表の転置と逆順、行数と
        # セクション名の集計を足した。
        # 🧾 Phase 107 では表と JSON Lines、INI と CSV の
        # 変換、順序の逆転、件数の集計を足した。
        # 🧾 Phase 118 ではキーと値・クエリ文字列・INI と
        # CSV / JSON Lines の変換、見出し・キー・セクションの
        # 抽出と集計を足した。
        # 🧾 Phase 129 ではキーと値・クエリ文字列と
        # JSON Lines、TOML と CSV の変換、キー・値の抽出と
        # 件数の集計を足した。
        if name in (
            "key_values_to_json_lines",
            "query_string_to_json_lines",
            "query_string_keys",
            "key_values_keys",
            "count_query_string_pairs",
            "count_key_values",
        ):
            text = self._require_string(values[0], line, name)
            parsed_pairs = (
                self._parse_key_values(text, line)
                if name
                in (
                    "key_values_to_json_lines",
                    "key_values_keys",
                    "count_key_values",
                )
                else self._parse_query_string(text, line)
            )
            if name in ("query_string_keys", "key_values_keys"):
                return list(parsed_pairs.keys())
            if name in (
                "count_query_string_pairs",
                "count_key_values",
            ):
                return len(parsed_pairs)
            return self._check_data_text_result(
                "".join(
                    f"{self._dump_json(record, line)}\n"
                    for record in (
                        {"key": key, "value": value}
                        for key, value in parsed_pairs.items()
                    )
                ),
                line,
                name,
            )
        if name in (
            "json_lines_to_key_values",
            "json_lines_to_query_string",
        ):
            text = self._require_string(values[0], line, name)
            converted_pairs: dict[str, str] = {}
            for index, item in enumerate(
                self._parse_json_lines_text(text, line), start=1
            ):
                if not isinstance(item, dict) or set(item) != {
                    "key",
                    "value",
                }:
                    raise AslRuntimeError(
                        f"line {line}: {name} の {index} 件目は"
                        "key・value の辞書で書いてください"
                    )
                key = item["key"]
                value = item["value"]
                if not isinstance(key, str) or not isinstance(
                    value, str
                ):
                    raise AslRuntimeError(
                        f"line {line}: {name} の {index} 件目の"
                        "key・value は文字列で書いてください"
                    )
                if name == "json_lines_to_key_values":
                    if not self._is_data_key(key):
                        raise AslRuntimeError(
                            f"line {line}: {name} のキー "
                            f"'{key}' は使えません"
                        )
                    if value != value.strip():
                        raise AslRuntimeError(
                            f"line {line}: {name} のキー "
                            f"'{key}' の値の前後に空白は"
                            "入れられません"
                        )
                elif not key or any(
                    ord(char) < 32 or ord(char) == 127
                    for char in key
                ):
                    raise AslRuntimeError(
                        f"line {line}: {name} のキーは"
                        "空や書けない文字にできません"
                    )
                if key in converted_pairs:
                    raise AslRuntimeError(
                        f"line {line}: {name} のキー '{key}' が"
                        "重なっています"
                    )
                converted_pairs[key] = value
            if name == "json_lines_to_key_values":
                return self._to_key_values(converted_pairs, line)
            return self._to_query_string(converted_pairs, line)
        if name in ("toml_to_csv", "csv_to_toml"):
            delimiter = self._csv_delimiter(name, values, line)
            text = self._require_string(values[0], line, name)
            if name == "toml_to_csv":
                parsed_toml = self._parse_toml(text, line)
                fields = [["section", "key", "value"]]
                for section, entries in parsed_toml.items():
                    if not isinstance(entries, dict):
                        raise AslRuntimeError(
                            f"line {line}: toml_to_csv の "
                            f"'{section}' は表（辞書）で"
                            "書いてください"
                        )
                    if not entries:
                        fields.append([section, "", ""])
                    for key, value in entries.items():
                        if isinstance(value, (list, dict)):
                            raise AslRuntimeError(
                                f"line {line}: toml_to_csv の"
                                f"セクション '{section}' のキー "
                                f"'{key}' の値は文字列か数値か"
                                "真偽値だけです"
                            )
                        fields.append(
                            [
                                section,
                                key,
                                self._csv_field(
                                    value,
                                    line,
                                    name,
                                    len(fields) + 1,
                                    3,
                                ),
                            ]
                        )
                return self._check_data_text_result(
                    self._csv_text(fields, delimiter), line, name
                )
            rows = [
                row
                for row, _ in self._parse_csv_rows(
                    text, line, delimiter
                )
            ]
            if not rows or rows[0] != ["section", "key", "value"]:
                raise AslRuntimeError(
                    f"line {line}: csv_to_toml の見出しは"
                    "section,key,value で書いてください"
                )
            converted_toml: dict[str, dict[str, str]] = {}
            for section, key, value in rows[1:]:
                if not self._is_ini_section(section):
                    raise AslRuntimeError(
                        f"line {line}: csv_to_toml の"
                        f"セクション名 '{section}' は使えません"
                    )
                entries = converted_toml.setdefault(section, {})
                if not key:
                    if value:
                        raise AslRuntimeError(
                            f"line {line}: csv_to_toml のキーが"
                            "空の行は値も空にしてください"
                        )
                    continue
                if not self._is_data_key(key):
                    raise AslRuntimeError(
                        f"line {line}: csv_to_toml のキー "
                        f"'{key}' は使えません"
                    )
                if key in entries:
                    raise AslRuntimeError(
                        f"line {line}: csv_to_toml のセクション "
                        f"'{section}' のキー '{key}' が"
                        "重なっています"
                    )
                entries[key] = value
            return self._to_toml(converted_toml, line)
        if name == "toml_section_keys":
            text = self._require_string(values[0], line, name)
            section = self._require_string(values[1], line, name)
            parsed_toml = self._parse_toml(text, line)
            entries = parsed_toml.get(section)
            if not isinstance(entries, dict):
                raise AslRuntimeError(
                    f"line {line}: toml_section_keys の表 "
                    f"'{section}' はありません"
                )
            return list(entries.keys())
        if name == "json_lines_values":
            text = self._require_string(values[0], line, name)
            key = self._require_string(values[1], line, name)
            if not key:
                raise AslRuntimeError(
                    f"line {line}: json_lines_values のキーは"
                    "空にできません"
                )
            extracted: list[object] = []
            for index, item in enumerate(
                self._parse_json_lines_text(text, line), start=1
            ):
                if not isinstance(item, dict):
                    raise AslRuntimeError(
                        f"line {line}: json_lines_values の "
                        f"{index} 件目は辞書で書いてください"
                    )
                if key not in item:
                    raise AslRuntimeError(
                        f"line {line}: json_lines_values の "
                        f"{index} 件目にキー '{key}' はありません"
                    )
                extracted.append(item[key])
            return extracted
        if name == "count_toml_sections":
            text = self._require_string(values[0], line, name)
            return sum(
                1
                for value in self._parse_toml(text, line).values()
                if isinstance(value, dict)
            )
        if name in (
            "key_values_to_csv",
            "csv_to_key_values",
            "query_string_to_csv",
            "csv_to_query_string",
            "count_csv_columns",
        ):
            delimiter = self._csv_delimiter(name, values, line)
            text = self._require_string(values[0], line, name)
            if name == "count_csv_columns":
                rows = self._parse_csv_rows(text, line, delimiter)
                return len(rows[0][0]) if rows else 0
            if name in ("key_values_to_csv", "query_string_to_csv"):
                parsed = (
                    self._parse_key_values(text, line)
                    if name == "key_values_to_csv"
                    else self._parse_query_string(text, line)
                )
                fields = [["key", "value"]]
                fields.extend(
                    [key, value] for key, value in parsed.items()
                )
                return self._check_data_text_result(
                    self._csv_text(fields, delimiter), line, name
                )
            rows = [
                row
                for row, _ in self._parse_csv_rows(
                    text, line, delimiter
                )
            ]
            if not rows or rows[0] != ["key", "value"]:
                raise AslRuntimeError(
                    f"line {line}: {name} の見出しは"
                    "key,value で書いてください"
                )
            converted_kv: dict[str, str] = {}
            for key, value in rows[1:]:
                if name == "csv_to_key_values":
                    if not self._is_data_key(key):
                        raise AslRuntimeError(
                            f"line {line}: csv_to_key_values の"
                            f"キー '{key}' は使えません"
                        )
                    if value != value.strip():
                        raise AslRuntimeError(
                            f"line {line}: csv_to_key_values の"
                            f"キー '{key}' の値の前後に空白は"
                            "入れられません"
                        )
                elif not key or any(
                    ord(char) < 32 or ord(char) == 127
                    for char in key
                ):
                    raise AslRuntimeError(
                        f"line {line}: csv_to_query_string の"
                        "キーは空や書けない文字にできません"
                    )
                if key in converted_kv:
                    raise AslRuntimeError(
                        f"line {line}: {name} のキー '{key}' が"
                        "重なっています"
                    )
                converted_kv[key] = value
            if name == "csv_to_key_values":
                return self._to_key_values(converted_kv, line)
            return self._to_query_string(converted_kv, line)
        if name == "ini_to_json_lines":
            text = self._require_string(values[0], line, name)
            records = []
            for section, entries in self._parse_ini(
                text, line
            ).items():
                if not entries:
                    records.append(
                        {"section": section, "key": "", "value": ""}
                    )
                for key, value in entries.items():
                    records.append(
                        {
                            "section": section,
                            "key": key,
                            "value": value,
                        }
                    )
            return self._check_data_text_result(
                "".join(
                    f"{self._dump_json(record, line)}\n"
                    for record in records
                ),
                line,
                name,
            )
        if name == "json_lines_to_ini":
            text = self._require_string(values[0], line, name)
            items = self._parse_json_lines_text(text, line)
            converted_ini: dict[str, dict[str, str]] = {}
            for index, item in enumerate(items, start=1):
                if not isinstance(item, dict) or set(item) != {
                    "section",
                    "key",
                    "value",
                }:
                    raise AslRuntimeError(
                        f"line {line}: json_lines_to_ini の "
                        f"{index} 件目は section・key・value の"
                        "辞書で書いてください"
                    )
                section = item["section"]
                key = item["key"]
                value = item["value"]
                if not all(
                    isinstance(part, str)
                    for part in (section, key, value)
                ):
                    raise AslRuntimeError(
                        f"line {line}: json_lines_to_ini の "
                        f"{index} 件目の section・key・value は"
                        "文字列で書いてください"
                    )
                assert isinstance(section, str)
                assert isinstance(key, str)
                assert isinstance(value, str)
                if not self._is_ini_section(section):
                    raise AslRuntimeError(
                        f"line {line}: json_lines_to_ini の"
                        f"セクション名 '{section}' は使えません"
                    )
                entries = converted_ini.setdefault(section, {})
                if not key:
                    if value:
                        raise AslRuntimeError(
                            f"line {line}: json_lines_to_ini の"
                            "キーが空の件は値も空にしてください"
                        )
                    continue
                if not self._is_data_key(key):
                    raise AslRuntimeError(
                        f"line {line}: json_lines_to_ini の"
                        f"キー '{key}' は使えません"
                    )
                if key in entries:
                    raise AslRuntimeError(
                        f"line {line}: json_lines_to_ini の"
                        f"セクション '{section}' のキー "
                        f"'{key}' が重なっています"
                    )
                if value != value.strip():
                    raise AslRuntimeError(
                        f"line {line}: json_lines_to_ini の"
                        f"セクション '{section}' のキー "
                        f"'{key}' の値の前後に空白は"
                        "入れられません"
                    )
                entries[key] = value
            return self._to_ini(converted_ini, line)
        if name == "json_lines_keys":
            text = self._require_string(values[0], line, name)
            keys: list[str] = []
            for index, item in enumerate(
                self._parse_json_lines_text(text, line), start=1
            ):
                if not isinstance(item, dict):
                    raise AslRuntimeError(
                        f"line {line}: json_lines_keys の "
                        f"{index} 件目は辞書で書いてください"
                    )
                for key in item:
                    if key not in keys:
                        keys.append(key)
            return keys
        if name in (
            "markdown_table_header",
            "count_markdown_table_columns",
        ):
            text = self._require_string(values[0], line, name)
            header = self._parse_markdown_table(text, line)[0]
            if name == "markdown_table_header":
                return header
            return len(header)
        if name == "count_ini_sections":
            text = self._require_string(values[0], line, name)
            return len(self._parse_ini(text, line))
        if name in ("count_toml_keys", "toml_sections"):
            text = self._require_string(values[0], line, name)
            parsed_toml = self._parse_toml(text, line)
            if name == "count_toml_keys":
                return len(parsed_toml)
            return [
                key
                for key, value in parsed_toml.items()
                if isinstance(value, dict)
            ]
        if name in (
            "csv_to_json_lines",
            "json_lines_to_csv",
            "ini_to_csv",
            "csv_to_ini",
        ):
            delimiter = self._csv_delimiter(name, values, line)
            text = self._require_string(values[0], line, name)
            if name == "csv_to_json_lines":
                rows = self._parse_csv_rows(text, line, delimiter)
                records = self._csv_records(rows, line)
                return self._check_data_text_result(
                    "".join(
                        f"{self._dump_json(record, line)}\n"
                        for record in records
                    ),
                    line,
                    name,
                )
            if name == "json_lines_to_csv":
                items = self._parse_json_lines_text(text, line)
                if not items:
                    return ""
                if all(isinstance(item, dict) for item in items):
                    return self._to_csv_records_text(
                        items, line, name, delimiter
                    )
                if all(isinstance(item, list) for item in items):
                    return self._to_csv_text(
                        items, line, name, delimiter
                    )
                raise AslRuntimeError(
                    f"line {line}: json_lines_to_csv の要素は"
                    "辞書だけかリストだけにそろえてください"
                )
            if name == "ini_to_csv":
                parsed_ini = self._parse_ini(text, line)
                fields = [["section", "key", "value"]]
                for section, entries in parsed_ini.items():
                    if not entries:
                        fields.append([section, "", ""])
                    for key, value in entries.items():
                        fields.append([section, key, value])
                return self._csv_text(fields, delimiter)
            rows = [
                row
                for row, _ in self._parse_csv_rows(
                    text, line, delimiter
                )
            ]
            if not rows or rows[0] != ["section", "key", "value"]:
                raise AslRuntimeError(
                    f"line {line}: csv_to_ini の見出しは"
                    "section,key,value で書いてください"
                )
            converted: dict[str, dict[str, str]] = {}
            for section, key, value in rows[1:]:
                if not self._is_ini_section(section):
                    raise AslRuntimeError(
                        f"line {line}: csv_to_ini のセクション名 "
                        f"'{section}' は使えません"
                    )
                entries = converted.setdefault(section, {})
                if not key:
                    if value:
                        raise AslRuntimeError(
                            f"line {line}: csv_to_ini のキーが"
                            "空の行は値も空にしてください"
                        )
                    continue
                if not self._is_data_key(key):
                    raise AslRuntimeError(
                        f"line {line}: csv_to_ini のキー "
                        f"'{key}' は使えません"
                    )
                if key in entries:
                    raise AslRuntimeError(
                        f"line {line}: csv_to_ini のセクション "
                        f"'{section}' のキー '{key}' が"
                        "重なっています"
                    )
                if value != value.strip():
                    raise AslRuntimeError(
                        f"line {line}: csv_to_ini のセクション "
                        f"'{section}' のキー '{key}' の値の"
                        "前後に空白は入れられません"
                    )
                entries[key] = value
            return self._to_ini(converted, line)
        if name == "markdown_table_to_json_lines":
            text = self._require_string(values[0], line, name)
            table_rows = self._parse_markdown_table(text, line)
            records = self._csv_records(
                [
                    (row, number)
                    for number, row in enumerate(table_rows, start=1)
                ],
                line,
                label="Markdown 表",
            )
            return self._check_data_text_result(
                "".join(
                    f"{self._dump_json(record, line)}\n"
                    for record in records
                ),
                line,
                name,
            )
        if name == "json_lines_to_markdown_table":
            text = self._require_string(values[0], line, name)
            items = self._parse_json_lines_text(text, line)
            if not items:
                return ""
            if all(isinstance(item, dict) for item in items):
                return self._records_to_markdown_table(
                    items, line, name=name
                )
            if all(isinstance(item, list) for item in items):
                return self._to_markdown_table(
                    items, line, name=name
                )
            raise AslRuntimeError(
                f"line {line}: json_lines_to_markdown_table の"
                "要素は辞書だけかリストだけにそろえてください"
            )
        if name in ("reverse_json_lines", "count_json_lines"):
            text = self._require_string(values[0], line, name)
            items = self._parse_json_lines_text(text, line)
            if name == "count_json_lines":
                return len(items)
            return self._check_data_text_result(
                "".join(
                    f"{self._dump_json(item, line)}\n"
                    for item in reversed(items)
                ),
                line,
                name,
            )
        if name == "reverse_key_values":
            text = self._require_string(values[0], line, name)
            parsed_kv = self._parse_key_values(text, line)
            return self._to_key_values(
                dict(reversed(parsed_kv.items())), line
            )
        if name == "reverse_query_string":
            text = self._require_string(values[0], line, name)
            parsed_qs = self._parse_query_string(text, line)
            return self._to_query_string(
                dict(reversed(parsed_qs.items())), line
            )
        if name in ("count_ini_keys", "ini_key_counts"):
            text = self._require_string(values[0], line, name)
            parsed_ini = self._parse_ini(text, line)
            if name == "count_ini_keys":
                return sum(
                    len(entries) for entries in parsed_ini.values()
                )
            return {
                section: len(entries)
                for section, entries in parsed_ini.items()
            }
        if name == "toml_keys":
            text = self._require_string(values[0], line, name)
            return list(self._parse_toml(text, line).keys())
        if name == "ini_to_toml":
            text = self._require_string(values[0], line, name)
            return self._to_toml(self._parse_ini(text, line), line)
        if name == "toml_to_ini":
            text = self._require_string(values[0], line, name)
            parsed_toml = self._parse_toml(text, line)
            for section, entries in parsed_toml.items():
                if not isinstance(entries, dict):
                    raise AslRuntimeError(
                        f"line {line}: toml_to_ini の '{section}' は"
                        "表（辞書）で書いてください"
                    )
                for key, value in entries.items():
                    if isinstance(value, (list, dict)):
                        raise AslRuntimeError(
                            f"line {line}: toml_to_ini の"
                            f"セクション '{section}' のキー '{key}' の"
                            "値は文字列か数値か真偽値だけです"
                        )
            return self._to_ini(parsed_toml, line)
        if name == "query_string_to_key_values":
            text = self._require_string(values[0], line, name)
            parsed_qs = self._parse_query_string(text, line)
            for key, value in parsed_qs.items():
                if value != value.strip():
                    raise AslRuntimeError(
                        f"line {line}: query_string_to_key_values の"
                        f"キー '{key}' の値の前後に空白は"
                        "入れられません"
                    )
            return self._to_key_values(parsed_qs, line)
        if name == "key_values_to_query_string":
            text = self._require_string(values[0], line, name)
            return self._to_query_string(
                self._parse_key_values(text, line), line
            )
        if name == "format_key_values":
            text = self._require_string(values[0], line, name)
            return self._to_key_values(
                self._parse_key_values(text, line), line
            )
        if name in ("format_json_lines", "sort_json_lines"):
            text = self._require_string(values[0], line, name)
            items = self._parse_json_lines_text(text, line)
            lines = [self._dump_json(item, line) for item in items]
            if name == "sort_json_lines":
                lines.sort()
            return self._check_data_text_result(
                "".join(f"{item}\n" for item in lines), line, name
            )
        if name in (
            "transpose_markdown_table",
            "reverse_markdown_table_rows",
            "count_markdown_table_rows",
        ):
            text = self._require_string(values[0], line, name)
            table_rows = self._parse_markdown_table(text, line)
            if name == "count_markdown_table_rows":
                return len(table_rows) - 1
            if name == "transpose_markdown_table":
                table_rows = [
                    list(column) for column in zip(*table_rows)
                ]
            else:
                table_rows = [
                    table_rows[0],
                    *reversed(table_rows[1:]),
                ]
            return self._to_markdown_table(table_rows, line, name=name)
        if name in ("reverse_csv_columns", "count_csv_rows"):
            delimiter = self._csv_delimiter(name, values, line)
            text = self._require_string(values[0], line, name)
            parsed_rows = [
                row
                for row, _ in self._parse_csv_rows(
                    text, line, delimiter
                )
            ]
            if name == "count_csv_rows":
                return max(len(parsed_rows) - 1, 0)
            if not parsed_rows:
                return ""
            return self._csv_text(
                [list(reversed(row)) for row in parsed_rows],
                delimiter,
            )
        if name == "ini_sections":
            text = self._require_string(values[0], line, name)
            return list(self._parse_ini(text, line).keys())
        if name in ("toml_to_json", "query_string_to_json"):
            text = self._require_string(values[0], line, name)
            indent = self._json_indent(name, values, line)
            parsed_value = (
                self._parse_toml(text, line)
                if name == "toml_to_json"
                else self._parse_query_string(text, line)
            )
            return self._dump_json(parsed_value, line, indent=indent)
        if name in ("json_to_toml", "json_to_query_string"):
            text = self._require_string(values[0], line, name)
            value = self._parse_json_text(text, line)
            if not isinstance(value, dict):
                raise AslRuntimeError(
                    f"line {line}: {name} に渡せるのは"
                    "辞書の JSON だけです"
                )
            if name == "json_to_toml":
                return self._to_toml(value, line)
            return self._to_query_string(value, line)
        if name in ("format_toml", "sort_toml"):
            text = self._require_string(values[0], line, name)
            parsed_toml = self._parse_toml(text, line)
            if name == "sort_toml":
                sorted_toml = self._sorted_data_value(parsed_toml)
                assert isinstance(sorted_toml, dict)
                parsed_toml = sorted_toml
            return self._to_toml(parsed_toml, line)
        if name == "markdown_table_to_json":
            text = self._require_string(values[0], line, name)
            indent = self._json_indent(name, values, line)
            table_rows = self._parse_markdown_table(text, line)
            records = self._csv_records(
                [
                    (row, number)
                    for number, row in enumerate(table_rows, start=1)
                ],
                line,
                label="Markdown 表",
            )
            return self._dump_json(records, line, indent=indent)
        if name == "json_to_markdown_table":
            text = self._require_string(values[0], line, name)
            value = self._parse_json_text(text, line)
            if not isinstance(value, list):
                raise AslRuntimeError(
                    f"line {line}: json_to_markdown_table に渡せるのは"
                    "リストの JSON だけです"
                )
            if not value:
                return ""
            if all(isinstance(item, dict) for item in value):
                return self._records_to_markdown_table(value, line)
            if all(isinstance(item, list) for item in value):
                return self._to_markdown_table(
                    value, line, name="json_to_markdown_table"
                )
            raise AslRuntimeError(
                f"line {line}: json_to_markdown_table の要素は辞書だけか"
                "リストだけにそろえてください"
            )
        if name == "format_markdown_table":
            text = self._require_string(values[0], line, name)
            return self._to_markdown_table(
                self._parse_markdown_table(text, line), line
            )
        if name in ("sort_markdown_table", "markdown_table_column"):
            text = self._require_string(values[0], line, name)
            table_rows = self._parse_markdown_table(text, line)
            index = self._table_column_index(
                table_rows[0], values[1], line, name
            )
            if name == "markdown_table_column":
                return [row[index] for row in table_rows[1:]]
            body = sorted(
                table_rows[1:], key=lambda row: row[index]
            )
            return self._to_markdown_table(
                [table_rows[0], *body], line
            )
        if name in ("transpose_csv", "reverse_csv_rows"):
            delimiter = self._csv_delimiter(name, values, line)
            text = self._require_string(values[0], line, name)
            parsed_rows = [
                row for row, _ in self._parse_csv_rows(
                    text, line, delimiter
                )
            ]
            if not parsed_rows:
                return ""
            if name == "transpose_csv":
                parsed_rows = [
                    list(column) for column in zip(*parsed_rows)
                ]
            else:
                parsed_rows = [
                    parsed_rows[0],
                    *reversed(parsed_rows[1:]),
                ]
            return self._csv_text(parsed_rows, delimiter)
        if name == "is_valid_toml":
            text = self._require_string(values[0], line, name)
            try:
                self._parse_toml(text, line)
            except AslRuntimeError:
                return False
            return True
        if name == "parse_toml":
            text = self._require_string(values[0], line, name)
            return self._parse_toml(text, line)
        if name == "to_toml":
            target = self._require_dict(values[0], line, name)
            return self._to_toml(target, line)
        if name in ("ini_to_json", "key_values_to_json"):
            text = self._require_string(values[0], line, name)
            indent = self._json_indent(name, values, line)
            parsed = (
                self._parse_ini(text, line)
                if name == "ini_to_json"
                else self._parse_key_values(text, line)
            )
            return self._dump_json(parsed, line, indent=indent)
        if name in ("json_to_ini", "json_to_key_values"):
            text = self._require_string(values[0], line, name)
            value = self._parse_json_text(text, line)
            if not isinstance(value, dict):
                raise AslRuntimeError(
                    f"line {line}: {name} に渡せるのは"
                    "辞書の JSON だけです"
                )
            if name == "json_to_ini":
                return self._to_ini(value, line)
            return self._to_key_values(value, line)
        if name in ("format_ini", "sort_ini"):
            text = self._require_string(values[0], line, name)
            parsed_ini = self._parse_ini(text, line)
            if name == "sort_ini":
                parsed_ini = {
                    section: dict(sorted(entries.items()))
                    for section, entries in sorted(parsed_ini.items())
                }
            return self._to_ini(parsed_ini, line)
        if name == "sort_key_values":
            text = self._require_string(values[0], line, name)
            parsed_kv = self._parse_key_values(text, line)
            return self._to_key_values(
                dict(sorted(parsed_kv.items())), line
            )
        if name == "format_query_string":
            text = self._require_string(values[0], line, name)
            parsed_qs = self._parse_query_string(text, line)
            return self._to_query_string(
                dict(sorted(parsed_qs.items())), line
            )
        if name == "csv_column":
            return self._csv_column(values, line)
        if name == "markdown_table_shape":
            text = self._require_string(values[0], line, name)
            rows = self._parse_markdown_table(text, line)
            return {"rows": len(rows), "columns": len(rows[0])}
        if name in (
            "is_valid_query_string",
            "is_valid_key_values",
            "is_valid_markdown_table",
            "is_valid_ini",
        ):
            text = self._require_string(values[0], line, name)
            try:
                if name == "is_valid_query_string":
                    self._parse_query_string(text, line)
                elif name == "is_valid_key_values":
                    self._parse_key_values(text, line)
                elif name == "is_valid_markdown_table":
                    self._parse_markdown_table(text, line)
                else:
                    self._parse_ini(text, line)
            except AslRuntimeError:
                return False
            return True
        if name == "parse_ini":
            text = self._require_string(values[0], line, name)
            return self._parse_ini(text, line)
        if name == "to_ini":
            target = self._require_dict(values[0], line, name)
            return self._to_ini(target, line)
        if name == "json_lines_to_json":
            text = self._require_string(values[0], line, name)
            items = self._parse_json_lines_text(text, line)
            indent = self._json_indent(name, values, line)
            return self._dump_json(items, line, indent=indent)
        if name == "json_to_json_lines":
            text = self._require_string(values[0], line, name)
            value = self._parse_json_text(text, line)
            if not isinstance(value, list):
                raise AslRuntimeError(
                    f"line {line}: json_to_json_lines に渡せるのは"
                    "リストの JSON だけです"
                )
            lines = [
                self._dump_json(item, line) for item in value
            ]
            return "".join(f"{item}\n" for item in lines)
        if name == "json_depth":
            return self._json_depth(values[0], line)
        if name in (
            "csv_to_markdown_table",
            "markdown_table_to_csv",
            "format_csv",
        ):
            delimiter = self._csv_delimiter(name, values, line)
            text = self._require_string(values[0], line, name)
            if name == "markdown_table_to_csv":
                rows = self._parse_markdown_table(text, line)
                return self._to_csv_text(
                    rows, line, name, delimiter
                )
            parsed = self._parse_csv_rows(text, line, delimiter)
            rows = [row for row, _ in parsed]
            if name == "format_csv":
                return self._csv_text(rows, delimiter)
            return self._to_markdown_table(rows, line)
        if name == "sort_csv":
            return self._sort_csv(values, line)
        if name in ("csv_to_json", "json_to_csv"):
            delimiter = self._csv_delimiter(name, values, line)
            text = self._require_string(values[0], line, name)
            if name == "csv_to_json":
                rows = self._parse_csv_rows(text, line, delimiter)
                records = self._csv_records(rows, line)
                return self._dump_json(records, line, indent=2)
            value = self._parse_json_text(text, line)
            if not isinstance(value, list):
                raise AslRuntimeError(
                    f"line {line}: json_to_csv に渡せるのは"
                    "リストの JSON だけです"
                )
            if not value:
                return ""
            if all(isinstance(item, dict) for item in value):
                return self._to_csv_records_text(
                    value, line, name, delimiter
                )
            if all(isinstance(item, list) for item in value):
                return self._to_csv_text(
                    value, line, name, delimiter
                )
            raise AslRuntimeError(
                f"line {line}: json_to_csv の要素は辞書だけか"
                "リストだけにそろえてください"
            )
        if name == "parse_query_string":
            text = self._require_string(values[0], line, name)
            return self._parse_query_string(text, line)
        if name == "to_query_string":
            target = self._require_dict(values[0], line, name)
            return self._to_query_string(target, line)
        if name == "parse_key_values":
            text = self._require_string(values[0], line, name)
            return self._parse_key_values(text, line)
        if name == "to_key_values":
            target = self._require_dict(values[0], line, name)
            return self._to_key_values(target, line)
        if name == "parse_markdown_table":
            text = self._require_string(values[0], line, name)
            return self._parse_markdown_table(text, line)
        rows = self._require_list(values[0], line, name)
        return self._to_markdown_table(rows, line)

    @staticmethod
    def _check_data_text_result(
        text: str, line: int, name: str
    ) -> str:
        # 🧾 生成した文字列が上限を超えたら、黙って返さず知らせる。
        if len(text) > _TEXT_RESULT_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の結果は "
                f"{_TEXT_RESULT_LIMIT} 文字までです"
            )
        return text

    @classmethod
    def _sorted_data_value(cls, value: object) -> object:
        # 🧾 辞書のキーを入れ子も含めて文字コード順に並び替えた
        # 写しを返す。リストの中の辞書も同じ決まりで並び替え、
        # リスト自体の順は変えない。
        if isinstance(value, dict):
            return {
                key: cls._sorted_data_value(value[key])
                for key in sorted(value)
            }
        if isinstance(value, list):
            return [cls._sorted_data_value(item) for item in value]
        return value

    @staticmethod
    def _table_column_index(
        header: list[str], column: object, line: int, name: str
    ) -> int:
        # 🧾 列は見出しの名前か 0 始まりの位置で指定する。
        if isinstance(column, str):
            if column not in header:
                raise AslRuntimeError(
                    f"line {line}: {name} の列 '{column}' は"
                    "見出しにありません"
                )
            return header.index(column)
        if _is_number(column) and not isinstance(column, bool) and (
            not isinstance(column, float) or column.is_integer()
        ):
            index = int(column)
            if not 0 <= index < len(header):
                raise AslRuntimeError(
                    f"line {line}: {name} の列の位置は 0 から "
                    f"{len(header) - 1} までです"
                )
            return index
        raise AslRuntimeError(
            f"line {line}: {name} の列は見出しの名前か"
            "0 始まりの位置で書いてください"
        )

    def _records_to_markdown_table(
        self,
        records: list[object],
        line: int,
        name: str = "json_to_markdown_table",
    ) -> str:
        # 🧾 辞書のリストを見出し行付きの Markdown 表にする。
        # 見出しはキーが最初に現れた順に集め、無いキーの場所は
        # 空の値にする（CSV の records と同じ決まり）。
        header: list[str] = []
        for record in records:
            assert isinstance(record, dict)
            for key in record:
                if not key:
                    raise AslRuntimeError(
                        f"line {line}: {name} の"
                        "見出しになるキーは空にできません"
                    )
                if key not in header:
                    header.append(key)
        if not header:
            raise AslRuntimeError(
                f"line {line}: {name} には"
                "見出しになるキーがありません"
            )
        rows: list[object] = [header]
        for record in records:
            assert isinstance(record, dict)
            rows.append([record.get(key, "") for key in header])
        return self._to_markdown_table(rows, line, name=name)

    @staticmethod
    def _data_scalar_text(
        value: object, line: int, name: str, place: str
    ) -> str:
        # 🧾 1 つの値として書けるのは文字列・数値・真偽値だけ。
        # 真偽値は true / false、数値は表示形式で書く。
        if isinstance(value, str):
            text = value
        elif isinstance(value, bool):
            text = "true" if value else "false"
        elif _is_number(value):
            if isinstance(value, float) and not math.isfinite(value):
                raise AslRuntimeError(
                    f"line {line}: {name} の{place}の数値が"
                    "大きすぎます"
                )
            try:
                text = str(value)
            except ValueError:
                raise AslRuntimeError(
                    f"line {line}: {name} の{place}の数値が"
                    "大きすぎます"
                ) from None
        else:
            raise AslRuntimeError(
                f"line {line}: {name} の{place}に書けるのは"
                "文字列か数値か真偽値だけです"
            )
        if any(ord(char) < 32 or ord(char) == 127 for char in text):
            raise AslRuntimeError(
                f"line {line}: {name} の{place}に書けない文字が"
                "含まれています"
            )
        return text

    def _parse_query_string(
        self, text: str, line: int
    ) -> dict[str, str]:
        # 🧾 先頭の ? は 1 つだけ読み飛ばす。+ は空白、%XX は
        # UTF-8 のバイトとして読む。= の無い組は空の値にし、
        # 空の組・空のキー・重なったキー・# 以降は知らせる。
        if text.startswith("?"):
            text = text[1:]
        if not text:
            return {}
        if "#" in text:
            raise AslRuntimeError(
                f"line {line}: parse_query_string に # は"
                "入れられません"
            )
        result: dict[str, str] = {}
        for part in text.split("&"):
            if not part:
                raise AslRuntimeError(
                    f"line {line}: parse_query_string の組は"
                    "空にできません"
                )
            raw_key, separator, raw_value = part.partition("=")
            key = self._decode_query_part(raw_key, line)
            value = (
                self._decode_query_part(raw_value, line)
                if separator
                else ""
            )
            if not key:
                raise AslRuntimeError(
                    f"line {line}: parse_query_string のキーは"
                    "空にできません"
                )
            if key in result:
                raise AslRuntimeError(
                    f"line {line}: parse_query_string のキー "
                    f"'{key}' が重なっています"
                )
            result[key] = value
        return result

    @staticmethod
    def _decode_query_part(text: str, line: int) -> str:
        # 🧾 % の後ろは 16 進数 2 桁で、復号した中身は UTF-8
        # として読めるものだけを受け付ける。
        if re.search(r"%(?![0-9A-Fa-f]{2})", text):
            raise AslRuntimeError(
                f"line {line}: parse_query_string の % の形が"
                "違います"
            )
        try:
            decoded = unquote_plus(text, errors="strict")
        except UnicodeDecodeError:
            raise AslRuntimeError(
                f"line {line}: parse_query_string を UTF-8 として"
                "読めません"
            ) from None
        if any(
            ord(char) < 32 or ord(char) == 127 for char in decoded
        ):
            raise AslRuntimeError(
                f"line {line}: parse_query_string に書けない文字が"
                "含まれています"
            )
        return decoded

    def _to_query_string(
        self, target: dict, line: int
    ) -> str:
        # 🧾 キーと値を URL に置ける形に変え、空白は + にする。
        # 空の辞書は空の文字列。キーの順は入れた順のまま。
        parts: list[str] = []
        for key, value in target.items():
            if not key or any(
                ord(char) < 32 or ord(char) == 127 for char in key
            ):
                raise AslRuntimeError(
                    f"line {line}: to_query_string のキーは"
                    "空や書けない文字にできません"
                )
            text = self._data_scalar_text(
                value, line, "to_query_string", f"キー '{key}' の値"
            )
            parts.append(
                f"{quote_plus(key, safe='')}="
                f"{quote_plus(text, safe='')}"
            )
        return self._check_data_text_result(
            "&".join(parts), line, "to_query_string"
        )

    def _parse_key_values(
        self, text: str, line: int
    ) -> dict[str, str]:
        # 🧾 1 行に 1 組を「キー=値」で書く。空行と # で始まる行は
        # 読み飛ばし、キーと値の前後の空白は取り除く。値の中の
        # = や # はそのまま残す。
        result: dict[str, str] = {}
        for number, row in enumerate(text.splitlines(), start=1):
            stripped = row.strip()
            if not stripped or stripped.startswith("#"):
                continue
            raw_key, separator, raw_value = row.partition("=")
            key = raw_key.strip()
            if not separator or not self._is_data_key(key):
                raise AslRuntimeError(
                    f"line {line}: parse_key_values の {number} 行目は"
                    "「キー=値」の形で書いてください"
                )
            if key in result:
                raise AslRuntimeError(
                    f"line {line}: parse_key_values のキー '{key}' が"
                    f"重なっています（{number} 行目）"
                )
            result[key] = raw_value.strip()
        return result

    def _to_key_values(self, target: dict, line: int) -> str:
        # 🧾 辞書を「キー=値」の行にし、各行の後ろに改行を付ける。
        # 空の辞書は空の文字列。
        lines: list[str] = []
        for key, value in target.items():
            if not self._is_data_key(key):
                raise AslRuntimeError(
                    f"line {line}: to_key_values のキー '{key}' は"
                    "使えません"
                )
            text = self._data_scalar_text(
                value, line, "to_key_values", f"キー '{key}' の値"
            )
            lines.append(f"{key}={text}\n")
        return self._check_data_text_result(
            "".join(lines), line, "to_key_values"
        )

    @staticmethod
    def _is_data_key(key: str) -> bool:
        # 🧾 キーと値の行で使うキーは、空でなく、空白・#・= や
        # 書けない文字を含まないものにする。
        return bool(key) and not any(
            char.isspace()
            or char in "#="
            or ord(char) < 32
            or ord(char) == 127
            for char in key
        )

    def _parse_markdown_table(
        self, text: str, line: int
    ) -> list[list[str]]:
        # 🧾 1 行目を見出し、2 行目を --- の区切りとして読む。
        # 前後の空行は読み飛ばし、両端の | は有っても無くても
        # よい。セルの前後の空白は取り除き、\| は | そのもの。
        rows = text.splitlines()
        while rows and not rows[0].strip():
            rows.pop(0)
        while rows and not rows[-1].strip():
            rows.pop()
        if len(rows) < 2:
            raise AslRuntimeError(
                f"line {line}: parse_markdown_table には見出しと"
                "区切りの行が必要です"
            )
        parsed: list[list[str]] = []
        for number, row in enumerate(rows, start=1):
            if not row.strip():
                raise AslRuntimeError(
                    f"line {line}: parse_markdown_table の "
                    f"{number} 行目は空にできません"
                )
            cells = self._markdown_cells(row)
            if not cells:
                raise AslRuntimeError(
                    f"line {line}: parse_markdown_table の "
                    f"{number} 行目にセルがありません"
                )
            if parsed and len(cells) != len(parsed[0]):
                raise AslRuntimeError(
                    f"line {line}: parse_markdown_table の "
                    f"{number} 行目は {len(cells)} 列ですが、"
                    f"最初の行は {len(parsed[0])} 列です"
                )
            parsed.append(cells)
        if not all(
            re.fullmatch(r":?-{3,}:?", cell) for cell in parsed[1]
        ):
            raise AslRuntimeError(
                f"line {line}: parse_markdown_table の 2 行目は"
                "--- の区切りで書いてください"
            )
        return [parsed[0], *parsed[2:]]

    @staticmethod
    def _markdown_cells(row: str) -> list[str]:
        # 🧾 逃がしていない | で分け、両端の空の部分だけを取り除く。
        text = row.strip()
        cells: list[str] = []
        current: list[str] = []
        index = 0
        while index < len(text):
            char = text[index]
            if char == "\\" and index + 1 < len(text) and (
                text[index + 1] == "|"
            ):
                current.append("|")
                index += 2
            elif char == "|":
                cells.append("".join(current).strip())
                current = []
                index += 1
            else:
                current.append(char)
                index += 1
        cells.append("".join(current).strip())
        if text.startswith("|") and cells and not cells[0]:
            cells.pop(0)
        if text.endswith("|") and not text.endswith("\\|"):
            if cells and not cells[-1]:
                cells.pop()
        return cells

    def _to_markdown_table(
        self,
        rows: list[object],
        line: int,
        name: str = "to_markdown_table",
    ) -> str:
        # 🧾 行のリストの 1 行目を見出しにし、2 行目に --- の
        # 区切りを入れる。空のリストは空の文字列。セル中の | は
        # \| に変え、改行を含む値は知らせる。
        if not rows:
            return ""
        fields: list[list[str]] = []
        for index, row in enumerate(rows, start=1):
            if not isinstance(row, list):
                raise AslRuntimeError(
                    f"line {line}: {name} の {index} 行目は"
                    "リストで書いてください"
                )
            if not row:
                raise AslRuntimeError(
                    f"line {line}: {name} の {index} 行目は"
                    "空のリストにできません"
                )
            if fields and len(row) != len(fields[0]):
                raise AslRuntimeError(
                    f"line {line}: {name} の {index} 行目は "
                    f"{len(row)} 列ですが、最初の行は "
                    f"{len(fields[0])} 列です"
                )
            fields.append(
                [
                    self._data_scalar_text(
                        value,
                        line,
                        name,
                        f"{index} 行目 {column} 列目",
                    ).replace("|", "\\|")
                    for column, value in enumerate(row, start=1)
                ]
            )
        lines = [
            "| " + " | ".join(fields[0]) + " |",
            "| " + " | ".join("---" for _ in fields[0]) + " |",
        ]
        lines.extend(
            "| " + " | ".join(row) + " |" for row in fields[1:]
        )
        return self._check_data_text_result(
            "".join(f"{text}\n" for text in lines),
            line,
            name,
        )

    def _parse_ini(
        self, text: str, line: int
    ) -> dict[str, dict[str, str]]:
        # 🧾 [セクション] の見出しと「キー=値」の行を読む。空行と
        # # / ; で始まる行は読み飛ばし、前後の空白は取り除く。
        # セクションの外のキー、重なったセクションやキーは
        # 知らせる。値は変換せず文字列のままにする。
        result: dict[str, dict[str, str]] = {}
        current: dict[str, str] | None = None
        for number, row in enumerate(text.splitlines(), start=1):
            stripped = row.strip()
            if not stripped or stripped[0] in "#;":
                continue
            if stripped.startswith("["):
                if not stripped.endswith("]") or len(stripped) < 3:
                    raise AslRuntimeError(
                        f"line {line}: parse_ini の {number} 行目は"
                        "「[セクション]」の形で書いてください"
                    )
                section = stripped[1:-1].strip()
                if not self._is_ini_section(section):
                    raise AslRuntimeError(
                        f"line {line}: parse_ini のセクション名 "
                        f"'{section}' は使えません"
                        f"（{number} 行目）"
                    )
                if section in result:
                    raise AslRuntimeError(
                        f"line {line}: parse_ini のセクション "
                        f"'{section}' が重なっています"
                        f"（{number} 行目）"
                    )
                current = {}
                result[section] = current
                continue
            raw_key, separator, raw_value = row.partition("=")
            key = raw_key.strip()
            if current is None:
                raise AslRuntimeError(
                    f"line {line}: parse_ini の {number} 行目は"
                    "セクションの外に書けません"
                )
            if not separator or not self._is_data_key(key):
                raise AslRuntimeError(
                    f"line {line}: parse_ini の {number} 行目は"
                    "「キー=値」の形で書いてください"
                )
            if key in current:
                raise AslRuntimeError(
                    f"line {line}: parse_ini のキー '{key}' が"
                    f"重なっています（{number} 行目）"
                )
            current[key] = raw_value.strip()
        return result

    def _to_ini(self, target: dict, line: int) -> str:
        # 🧾 セクション名をキー、キーと値の辞書を値とする辞書を
        # INI 文字列にする。セクションの間には空行を 1 行入れ、
        # 各行の後ろに改行を付ける。空の辞書は空の文字列。
        blocks: list[str] = []
        for section, entries in target.items():
            if not self._is_ini_section(section):
                raise AslRuntimeError(
                    f"line {line}: to_ini のセクション名 "
                    f"'{section}' は使えません"
                )
            if not isinstance(entries, dict):
                raise AslRuntimeError(
                    f"line {line}: to_ini のセクション "
                    f"'{section}' の値は辞書で書いてください"
                )
            lines = [f"[{section}]"]
            for key, value in entries.items():
                if not self._is_data_key(key):
                    raise AslRuntimeError(
                        f"line {line}: to_ini のキー '{key}' は"
                        "使えません"
                    )
                text = self._data_scalar_text(
                    value,
                    line,
                    "to_ini",
                    f"セクション '{section}' のキー '{key}' の値",
                )
                lines.append(f"{key}={text}")
            blocks.append("\n".join(lines) + "\n")
        return self._check_data_text_result(
            "\n".join(blocks), line, "to_ini"
        )

    @staticmethod
    def _is_ini_section(section: str) -> bool:
        # 🧾 セクション名は空でなく、角括弧や書けない文字を
        # 含まないものにする（空白は中だけならよい）。
        return (
            bool(section)
            and section == section.strip()
            and not any(
                char in "[]"
                or ord(char) < 32
                or ord(char) == 127
                for char in section
            )
        )

    def _parse_toml(self, text: str, line: int) -> dict:
        # 🧾 TOML を辞書にする。日付・時刻は ISO 形式の文字列に
        # 直し、有限でない数値は知らせる（新しい値の型は作らない）。
        try:
            value = tomllib.loads(text)
        except tomllib.TOMLDecodeError as error:
            detail = str(error)
            match = re.search(
                r"\(at line (\d+), column (\d+)\)", detail
            )
            place = (
                f"（TOML の {match.group(1)} 行目 "
                f"{match.group(2)} 列目付近）"
                if match
                else ""
            )
            raise AslRuntimeError(
                f"line {line}: TOML として読めません{place}"
            ) from None
        except RecursionError:
            raise AslRuntimeError(
                f"line {line}: TOML の入れ子が深すぎます"
            ) from None
        converted = self._toml_value(value, line)
        self._check_json_value(converted, line)
        assert isinstance(converted, dict)
        return converted

    def _toml_value(self, value: object, line: int) -> object:
        # 🧾 日時・日付・時刻は文字列にし、入れ子も同じ決まりで
        # 直す。有限でない数値は _check_json_value が知らせる。
        if isinstance(value, dict):
            return {
                key: self._toml_value(item, line)
                for key, item in value.items()
            }
        if isinstance(value, list):
            return [self._toml_value(item, line) for item in value]
        if isinstance(
            value, (datetime.datetime, datetime.date, datetime.time)
        ):
            return value.isoformat()
        return value

    def _to_toml(self, target: dict, line: int) -> str:
        # 🧾 辞書を TOML 文字列にする。値だけの組を先に書き、
        # 辞書は [表]、辞書のリストは [[表]] の見出しで書く。
        # 空の辞書は空の文字列。
        lines: list[str] = []
        self._toml_table(target, [], lines, line, set())
        if not lines:
            return ""
        return self._check_data_text_result(
            "\n".join(lines) + "\n", line, "to_toml"
        )

    def _toml_table(
        self,
        table: dict,
        path: list[str],
        lines: list[str],
        line: int,
        seen: set[int],
    ) -> None:
        # 🧾 1 つの表を書く。自分自身を含む辞書は知らせる。
        if id(table) in seen:
            raise AslRuntimeError(
                f"line {line}: 自分自身を含む値は TOML に"
                "できません"
            )
        seen.add(id(table))
        try:
            deferred: list[tuple[str, object]] = []
            for key, value in table.items():
                if isinstance(value, dict) or (
                    isinstance(value, list)
                    and value
                    and all(isinstance(item, dict) for item in value)
                ):
                    deferred.append((key, value))
                else:
                    lines.append(
                        f"{self._toml_key(key)} = "
                        f"{self._toml_inline(value, line, seen)}"
                    )
            for key, value in deferred:
                if lines and lines[-1]:
                    lines.append("")
                if isinstance(value, dict):
                    lines.append(
                        f"[{self._toml_path([*path, key])}]"
                    )
                    self._toml_table(
                        value, [*path, key], lines, line, seen
                    )
                else:
                    assert isinstance(value, list)
                    for item in value:
                        if lines and lines[-1]:
                            lines.append("")
                        lines.append(
                            f"[[{self._toml_path([*path, key])}]]"
                        )
                        self._toml_table(
                            item, [*path, key], lines, line, seen
                        )
        finally:
            seen.discard(id(table))

    def _toml_inline(
        self, value: object, line: int, seen: set[int]
    ) -> str:
        # 🧾 1 行の中に書く値。文字列は引用符で囲んで逃がし、
        # リストは [ ]、辞書は { } の中に入れる。
        if isinstance(value, str):
            return self._toml_string(value)
        if isinstance(value, bool):
            return "true" if value else "false"
        if _is_number(value):
            if isinstance(value, float) and not math.isfinite(value):
                raise AslRuntimeError(
                    f"line {line}: 大きすぎる数値は TOML に"
                    "できません"
                )
            try:
                return repr(value)
            except ValueError:
                raise AslRuntimeError(
                    f"line {line}: 数値が大きすぎて TOML に"
                    "できません"
                ) from None
        if isinstance(value, (list, dict)):
            if id(value) in seen:
                raise AslRuntimeError(
                    f"line {line}: 自分自身を含む値は TOML に"
                    "できません"
                )
            seen.add(id(value))
            try:
                if isinstance(value, list):
                    inner = ", ".join(
                        self._toml_inline(item, line, seen)
                        for item in value
                    )
                    return f"[{inner}]"
                inner = ", ".join(
                    f"{self._toml_key(key)} = "
                    f"{self._toml_inline(item, line, seen)}"
                    for key, item in value.items()
                )
                return "{" + inner + "}"
            finally:
                seen.discard(id(value))
        raise AslRuntimeError(
            f"line {line}: to_toml に書けるのは文字列か数値か"
            "真偽値かリストか辞書だけです"
        )

    @staticmethod
    def _toml_string(text: str) -> str:
        # 🧾 JSON と同じ逃がし方で引用符に囲む（TOML の基本
        # 文字列でも同じ形が使える）。DEL は \u 形式に直す。
        return json.dumps(text, ensure_ascii=False).replace(
            "\x7f", "\\u007F"
        )

    @classmethod
    def _toml_key(cls, key: str) -> str:
        # 🧾 英数字・下線・ハイフンだけのキーはそのまま、それ
        # 以外は引用符で囲んで書く。
        if re.fullmatch(r"[A-Za-z0-9_-]+", key):
            return key
        return cls._toml_string(key)

    @classmethod
    def _toml_path(cls, path: list[str]) -> str:
        return ".".join(cls._toml_key(key) for key in path)

    def _csv_column(
        self, values: list[object], line: int
    ) -> list[str]:
        # 🧾 1 行目を見出しとして、指定した列の値を残りの行から
        # 順に取り出す。列は見出しの名前か 0 始まりの位置で
        # 書き、区切り文字は 3 つ目の引数で省略できる。
        delimiter = self._csv_delimiter(
            "csv_column", [values[0], *values[2:]], line
        )
        text = self._require_string(values[0], line, "csv_column")
        parsed = self._parse_csv_rows(text, line, delimiter)
        if not parsed:
            raise AslRuntimeError(
                f"line {line}: csv_column には見出しの行が"
                "必要です"
            )
        header = parsed[0][0]
        column = values[1]
        if isinstance(column, str):
            if column not in header:
                raise AslRuntimeError(
                    f"line {line}: csv_column の列 '{column}' は"
                    "見出しにありません"
                )
            index = header.index(column)
        elif _is_number(column) and not isinstance(column, bool) and (
            not isinstance(column, float) or column.is_integer()
        ):
            index = int(column)
            if not 0 <= index < len(header):
                raise AslRuntimeError(
                    f"line {line}: csv_column の列の位置は 0 から "
                    f"{len(header) - 1} までです"
                )
        else:
            raise AslRuntimeError(
                f"line {line}: csv_column の列は見出しの名前か"
                "0 始まりの位置で書いてください"
            )
        return [row[index] for row, _ in parsed[1:]]

    def _sort_csv(
        self, values: list[object], line: int
    ) -> str:
        # 🧾 1 行目を見出しとして、指定した列の文字列の
        # 文字コード順に残りの行を並び替える（安定な並び替えで、
        # 同じ値の行は元の順のまま）。列は見出しの名前か
        # 0 始まりの位置で書き、区切り文字は 3 つ目の引数で
        # 省略できる。
        delimiter = self._csv_delimiter(
            "sort_csv", [values[0], *values[2:]], line
        )
        text = self._require_string(values[0], line, "sort_csv")
        parsed = self._parse_csv_rows(text, line, delimiter)
        if not parsed:
            raise AslRuntimeError(
                f"line {line}: sort_csv には見出しの行が必要です"
            )
        header = parsed[0][0]
        column = values[1]
        if isinstance(column, str):
            if column not in header:
                raise AslRuntimeError(
                    f"line {line}: sort_csv の列 '{column}' は"
                    "見出しにありません"
                )
            index = header.index(column)
        elif _is_number(column) and not isinstance(column, bool) and (
            not isinstance(column, float) or column.is_integer()
        ):
            index = int(column)
            if not 0 <= index < len(header):
                raise AslRuntimeError(
                    f"line {line}: sort_csv の列の位置は 0 から "
                    f"{len(header) - 1} までです"
                )
        else:
            raise AslRuntimeError(
                f"line {line}: sort_csv の列は見出しの名前か"
                "0 始まりの位置で書いてください"
            )
        rows = [row for row, _ in parsed[1:]]
        rows.sort(key=lambda row: row[index])
        return self._csv_text([header, *rows], delimiter)

    def _json_depth(self, value: object, line: int) -> int:
        # 🧾 値の入れ子の深さ。数値・文字列・真偽値は 0、空の
        # リスト・辞書は 1、入れ子は中身の最大の深さに 1 を
        # 足す。JSON にできない値（None や有限でない数値、
        # 自分自身を含む値）は知らせる。
        self._check_json_value(value, line, for_write=True)
        return self._json_depth_inner(value, line)

    def _json_depth_inner(self, value: object, line: int) -> int:
        if isinstance(value, dict):
            if not value:
                return 1
            return 1 + max(
                self._json_depth_inner(item, line)
                for item in value.values()
            )
        if isinstance(value, list):
            if not value:
                return 1
            return 1 + max(
                self._json_depth_inner(item, line) for item in value
            )
        return 0

    # 📌 正規表現（Phase 27 / 42 / 53 / 64 / 75 / 86 / 97 / 108 / 119 / 130）
    def _pattern_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔎 pattern_matches(文字列, パターン) のように、対象の
        # 文字列を先に書く（contains / replace / split と同じ順）。
        # 最後の引数は省略できる指定で、"i" は大小を区別しない、
        # "m" は ^ $ が行頭・行末にも一致、"s" は . が改行にも
        # 一致する。パターンの書き方は一般的な正規表現にそろえ、
        # 文字列リテラルにそのまま書ける（\d は数字、\. は点）。
        if name == "pattern_escape":
            # 🔎 文字そのものとして探せる形に変える（. や * の
            # ような記号の前に \ を付ける）。空の文字列はそのまま。
            if not isinstance(values[0], str):
                raise AslRuntimeError(
                    f"line {line}: {name} に渡せるのは文字列だけです"
                )
            if len(values[0]) > _PATTERN_TEXT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の文字列は "
                    f"{_PATTERN_TEXT_LIMIT} 文字までです"
                )
            return re.escape(values[0])
        if name == "is_valid_pattern":
            # 🔎 パターンとして使えるかを true / false で返す。
            # 空・長すぎる・形の誤り・重すぎる形・知らない指定は
            # false（文字列でない引数だけはエラーにする）。
            if not isinstance(values[0], str):
                raise AslRuntimeError(
                    f"line {line}: {name} のパターンは"
                    "文字列で書いてください"
                )
            if len(values) > 1 and not isinstance(values[1], str):
                raise AslRuntimeError(
                    f"line {line}: {name} の指定は"
                    "文字列で書いてください"
                )
            try:
                self._compile_pattern(name, values[0], values[1:], line)
            except AslRuntimeError:
                return False
            return True
        if name in ("pattern_group_count", "pattern_group_names"):
            # 🔎 パターン自体のグループの個数（全体は数えない）と、
            # 名前付きグループの名前を番号の順に返す。
            pattern = self._compile_pattern(
                name, values[0], values[1:], line
            )
            if name == "pattern_group_count":
                return pattern.groups
            return [
                group_name
                for group_name, _ in sorted(
                    pattern.groupindex.items(), key=lambda item: item[1]
                )
            ]
        if name == "pattern_has_group":
            # 🔎 パターンにそのグループがあるかを返す。番号
            # （0 は一致全体）か名前で書き、無いグループは
            # エラーでなく false にする。形の違いはエラー。
            group_value = values[1]
            self._check_pattern_group_shape(name, group_value, line)
            pattern = self._compile_pattern(
                name, values[0], values[2:], line
            )
            if isinstance(group_value, str):
                return group_value in pattern.groupindex
            return int(group_value) <= pattern.groups
        if name == "pattern_matches_empty":
            # 🔎 空の文字列に一致するかを返す。形の誤りや重すぎる
            # パターンは、検証ではなく通常のエラーにする。
            pattern = self._compile_pattern(
                name, values[0], values[1:], line
            )
            return pattern.search("") is not None
        text = values[0]
        if not isinstance(text, str):
            raise AslRuntimeError(
                f"line {line}: {name} に渡せるのは文字列だけです"
            )
        if len(text) > _PATTERN_TEXT_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は "
                f"{_PATTERN_TEXT_LIMIT} 文字までです"
            )
        replacement: str | None = None
        limit: int | None = None
        end_limit: int | None = None
        position = 0
        group_value: object = None
        mask = "*"
        if name in (
            "pattern_replace",
            "pattern_replace_first",
            "pattern_replace_last",
            "pattern_replace_times",
            "pattern_replace_nth",
        ):
            if not isinstance(values[2], str):
                raise AslRuntimeError(
                    f"line {line}: {name} の置き換える文字列は"
                    "文字列で書いてください"
                )
            replacement = values[2]
            if name == "pattern_replace_times":
                # 🔎 置き換える回数は 0 以上の整数（0 はそのまま）。
                limit = self._pattern_limit(
                    name, values[3], "置き換える回数", 0, line
                )
                flag_values = values[4:]
            elif name == "pattern_replace_nth":
                # 🔎 置き換えるのは n 番目（1 始まり）の一致だけ。
                limit = self._pattern_limit(
                    name, values[3], "何番目か", 1, line
                )
                flag_values = values[4:]
            else:
                flag_values = values[3:]
        elif name in (
            "pattern_take_matches",
            "pattern_drop_matches",
            "pattern_has_at_least",
            "pattern_has_at_most",
            "pattern_has_exactly",
            "pattern_matches_min_length",
            "pattern_matches_max_length",
            "pattern_matches_of_length",
        ):
            # 🔎 件数と長さは 0 以上の整数。件数は一致の件数
            # より多くてもよく、長さは両端を含む。
            label = (
                "長さ"
                if name
                in (
                    "pattern_matches_min_length",
                    "pattern_matches_max_length",
                    "pattern_matches_of_length",
                )
                else "件数"
            )
            limit = self._pattern_limit(name, values[2], label, 0, line)
            flag_values = values[3:]
        elif name in (
            "pattern_matches_between",
            "pattern_remove_between",
            "pattern_replace_between",
        ):
            # 🔎 範囲は n 番目から m 番目まで（どちらも 1 始まりで
            # 両端を含む）。置換だけ置き換える文字列が間に入る。
            offset = 0
            if name == "pattern_replace_between":
                if not isinstance(values[2], str):
                    raise AslRuntimeError(
                        f"line {line}: {name} の置き換える文字列は"
                        "文字列で書いてください"
                    )
                replacement = values[2]
                offset = 1
            limit = self._pattern_limit(
                name, values[2 + offset], "開始の何番目か", 1, line
            )
            end_limit = self._pattern_limit(
                name, values[3 + offset], "終了の何番目か", 1, line
            )
            if end_limit < limit:
                raise AslRuntimeError(
                    f"line {line}: {name} の終了の何番目かは"
                    "開始の何番目か以上で書いてください"
                )
            flag_values = values[4 + offset :]
        elif name == "pattern_replace_group":
            # 🔎 グループは番号（0 は一致全体）か名前で書き、
            # 置き換える文字列の $1 などは一致全体を基準にする。
            group_value = values[2]
            self._check_pattern_group_shape(name, group_value, line)
            if not isinstance(values[3], str):
                raise AslRuntimeError(
                    f"line {line}: {name} の置き換える文字列は"
                    "文字列で書いてください"
                )
            replacement = values[3]
            flag_values = values[4:]
        elif name == "pattern_split_limit":
            # 🔎 分ける件数の上限は 1 以上の整数（1 はそのまま）。
            limit = self._pattern_limit(
                name, values[2], "分ける件数", 1, line
            )
            flag_values = values[3:]
        elif name in ("pattern_matches_at", "pattern_find_nth"):
            if name == "pattern_matches_at":
                # 🔎 一致を確かめる位置は 0 始まりで、文字列の
                # 長さと同じ位置（末尾）まで書ける。
                position = self._pattern_limit(
                    name, values[2], "位置", 0, line
                )
                if position > len(text):
                    raise AslRuntimeError(
                        f"line {line}: {name} の位置は "
                        f"0 から {len(text)} までの整数で"
                        "書いてください"
                    )
            else:
                # 🔎 取り出すのは n 番目（1 始まり）の一致。
                limit = self._pattern_limit(
                    name, values[2], "何番目か", 1, line
                )
            flag_values = values[3:]
        elif name in (
            "pattern_wrap_matches",
            "pattern_wrap_first_match",
            "pattern_wrap_last_match",
        ):
            # 🔎 一致の前後に付ける文字列は、どちらも文字列で
            # 書く（空の文字列でもよい）。
            for label, value in (
                ("前に付ける文字列", values[2]),
                ("後ろに付ける文字列", values[3]),
            ):
                if not isinstance(value, str):
                    raise AslRuntimeError(
                        f"line {line}: {name} の{label}は"
                        "文字列で書いてください"
                    )
            flag_values = values[4:]
        elif name in (
            "pattern_find_from",
            "pattern_find_all_from",
            "pattern_count_from",
        ):
            # 🔎 探し始める位置は 0 始まりで、文字列の長さと同じ
            # 位置（末尾）まで書ける。
            position = self._pattern_limit(
                name, values[2], "開始位置", 0, line
            )
            if position > len(text):
                raise AslRuntimeError(
                    f"line {line}: {name} の開始位置は "
                    f"0 から {len(text)} までの整数で"
                    "書いてください"
                )
            flag_values = values[3:]
        elif name in (
            "pattern_group",
            "pattern_group_all",
            "pattern_group_span",
            "pattern_group_spans_all",
            "pattern_named_group_all",
        ):
            group_value = values[2]
            self._check_pattern_group_shape(name, group_value, line)
            if name == "pattern_named_group_all" and not isinstance(
                group_value, str
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} のグループは"
                    "名前で書いてください"
                )
            flag_values = values[3:]
        elif name == "pattern_join_matches":
            # 🔎 一致同士をつなぐ区切りは文字列で書く
            # （空の文字列でもよい）。
            if not isinstance(values[2], str):
                raise AslRuntimeError(
                    f"line {line}: {name} の区切りは"
                    "文字列で書いてください"
                )
            flag_values = values[3:]
        elif name in (
            "pattern_matches_containing",
            "pattern_matches_starting_with",
            "pattern_matches_ending_with",
            "pattern_matches_not_containing",
            "pattern_matches_not_starting_with",
            "pattern_matches_not_ending_with",
        ):
            # 🔎 一致の中身で絞る部分・接頭辞・接尾辞は文字列で
            # 書く（空の文字列はどの一致にも合う）。
            label = {
                "pattern_matches_containing": "部分",
                "pattern_matches_starting_with": "接頭辞",
                "pattern_matches_ending_with": "接尾辞",
                "pattern_matches_not_containing": "部分",
                "pattern_matches_not_starting_with": "接頭辞",
                "pattern_matches_not_ending_with": "接尾辞",
            }[name]
            if not isinstance(values[2], str):
                raise AslRuntimeError(
                    f"line {line}: {name} の{label}は"
                    "文字列で書いてください"
                )
            flag_values = values[3:]
        elif name == "pattern_remove_nth":
            # 🔎 取り除くのは n 番目（1 始まり）の一致だけ。
            limit = self._pattern_limit(
                name, values[2], "何番目か", 1, line
            )
            flag_values = values[3:]
        elif name in (
            "pattern_every_nth_match",
            "pattern_nth_from_end_match",
        ):
            # 🔎 n 個おきの間隔と後ろからの何番目かは 1 以上の
            # 整数（1 個おきは全件、後ろから 1 番目は最後）。
            label = (
                "間隔"
                if name == "pattern_every_nth_match"
                else "何番目か"
            )
            limit = self._pattern_limit(name, values[2], label, 1, line)
            flag_values = values[3:]
        elif name == "pattern_matches_length_between":
            # 🔎 長さの範囲は 0 以上の整数で、両端を含む。大きい
            # 側は小さい側以上で書く。
            limit = self._pattern_limit(
                name, values[2], "短い側の長さ", 0, line
            )
            end_limit = self._pattern_limit(
                name, values[3], "長い側の長さ", 0, line
            )
            if end_limit < limit:
                raise AslRuntimeError(
                    f"line {line}: {name} の長い側の長さは"
                    "短い側の長さ以上で書いてください"
                )
            flag_values = values[4:]
        elif name == "pattern_wrap_nth_match":
            # 🔎 囲むのは n 番目（1 始まり）の一致だけ。前後に
            # 付ける文字列はどちらも文字列で書く（空でもよい）。
            limit = self._pattern_limit(
                name, values[2], "何番目か", 1, line
            )
            for label, value in (
                ("前に付ける文字列", values[3]),
                ("後ろに付ける文字列", values[4]),
            ):
                if not isinstance(value, str):
                    raise AslRuntimeError(
                        f"line {line}: {name} の{label}は"
                        "文字列で書いてください"
                    )
            flag_values = values[5:]
        elif name == "pattern_mask_between":
            # 🔎 伏せるのは n 番目から m 番目まで（どちらも
            # 1 始まりで両端を含む）の一致。伏せる文字は
            # 1 文字で、省略時は *（指定を書く場合は伏せる
            # 文字も書く）。
            limit = self._pattern_limit(
                name, values[2], "開始の何番目か", 1, line
            )
            end_limit = self._pattern_limit(
                name, values[3], "終了の何番目か", 1, line
            )
            if end_limit < limit:
                raise AslRuntimeError(
                    f"line {line}: {name} の終了の何番目かは"
                    "開始の何番目か以上で書いてください"
                )
            if len(values) > 4:
                if not isinstance(values[4], str) or len(values[4]) != 1:
                    raise AslRuntimeError(
                        f"line {line}: {name} の伏せる文字は "
                        "1 文字で書いてください"
                    )
                mask = values[4]
            flag_values = values[5:]
        elif name == "pattern_mask_nth":
            # 🔎 伏せるのは n 番目（1 始まり）の一致だけ。伏せる
            # 文字は 1 文字で、省略時は *（指定を書く場合は
            # 伏せる文字も書く）。
            limit = self._pattern_limit(
                name, values[2], "何番目か", 1, line
            )
            if len(values) > 3:
                if not isinstance(values[3], str) or len(values[3]) != 1:
                    raise AslRuntimeError(
                        f"line {line}: {name} の伏せる文字は "
                        "1 文字で書いてください"
                    )
                mask = values[3]
            flag_values = values[4:]
        elif name in ("pattern_mask", "pattern_mask_first", "pattern_mask_last"):
            # 🔎 伏せる文字は 1 文字だけ。省略時は * で、指定を
            # 書く場合は伏せる文字も書く。
            if len(values) > 2:
                if not isinstance(values[2], str) or len(values[2]) != 1:
                    raise AslRuntimeError(
                        f"line {line}: {name} の伏せる文字は "
                        "1 文字で書いてください"
                    )
                mask = values[2]
            flag_values = values[3:]
        else:
            flag_values = values[2:]
        pattern = self._compile_pattern(
            name,
            values[1],
            flag_values,
            line,
            end_anchor=name == "pattern_ends_with",
        )
        if name == "pattern_matches":
            # 🔎 文字列のどこかに一致すれば true（全体でなくてよい）。
            return pattern.search(text) is not None
        if name == "pattern_full_matches":
            # 🔎 文字列全体が一致したときだけ true。
            return pattern.fullmatch(text) is not None
        if name == "pattern_starts_with":
            # 🔎 文字列の先頭から一致すれば true（全体でなくてよい）。
            return pattern.match(text) is not None
        if name == "pattern_ends_with":
            # 🔎 文字列の末尾で終わる一致があれば true。組み立てる
            # ときに末尾へ固定しているため、重なった一致も見落とさない。
            return pattern.search(text) is not None
        if name == "pattern_find":
            # 🔎 最初に一致した部分を返す。一致しなければ空の文字列
            # （空の部分に一致した場合も空の文字列になる。区別したい
            # ときは pattern_matches / pattern_groups で確かめる）。
            found = pattern.search(text)
            return "" if found is None else found.group()
        if name == "pattern_find_from":
            # 🔎 指定した位置から探し、最初に一致した部分を返す。
            # 位置より前に始まる一致は対象にしない。
            found = pattern.search(text, position)
            return "" if found is None else found.group()
        if name == "pattern_find_all":
            # 🔎 一致した部分をすべて、現れた順にリストで返す。
            result = [found.group() for found in pattern.finditer(text)]
            if len(result) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            return result
        if name == "pattern_groups":
            # 🔎 最初の一致を、全体・1 番目のグループ・2 番目…の順に
            # リストで返す。一致しなければ空のリスト。一致しなかった
            # グループ（(卵)? のような任意の部分）は空の文字列にする。
            found = pattern.search(text)
            if found is None:
                return []
            return [found.group()] + [
                "" if group is None else group
                for group in found.groups()
            ]
        if name in (
            "pattern_count",
            "pattern_find_last",
            "pattern_position",
            "pattern_last_position",
            "pattern_groups_all",
            "pattern_positions",
            "pattern_spans",
            "pattern_named_groups_all",
        ):
            # 🔎 一致をすべて集めてから答える。件数の上限は
            # pattern_find_all と同じで、超えたらエラーにする。
            matches = list(pattern.finditer(text))
            if len(matches) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            if name == "pattern_count":
                return len(matches)
            if name == "pattern_find_last":
                # 🔎 最後に一致した部分。無ければ空の文字列。
                return matches[-1].group() if matches else ""
            if name == "pattern_position":
                # 🔎 最初の一致の始まる位置（0 始まり）。無ければ
                # -1（index_of と同じ流儀）。
                return matches[0].start() if matches else -1
            if name == "pattern_last_position":
                return matches[-1].start() if matches else -1
            if name == "pattern_positions":
                # 🔎 すべての一致の始まる位置を、現れた順に返す。
                return [found.start() for found in matches]
            if name == "pattern_spans":
                # 🔎 すべての一致を、開始位置と終了位置（その位置の
                # 文字は含まない）の組で返す。
                return [[found.start(), found.end()] for found in matches]
            if name == "pattern_named_groups_all":
                # 🔎 すべての一致の名前付きグループを辞書のリストで
                # 返す。一致しなかったグループは空の文字列にする。
                return [
                    {
                        key: "" if value is None else value
                        for key, value in found.groupdict().items()
                    }
                    for found in matches
                ]
            # 🔎 すべての一致を、pattern_groups と同じ形のリストの
            # リストで返す。一致しなければ空のリスト。
            return [
                [found.group()]
                + ["" if group is None else group for group in found.groups()]
                for found in matches
            ]
        if name == "pattern_matches_at":
            # 🔎 指定した位置から始まる一致があるかを返す。
            return pattern.match(text, position) is not None
        if name in (
            "pattern_any_line_matches",
            "pattern_all_lines_match",
        ):
            # 🔎 行の分け方は split_lines と同じ。行が無い文字列
            # （空の文字列）は、どちらも false にする。
            lines = self._split_lines(text)
            if not lines:
                return False
            if name == "pattern_any_line_matches":
                return any(
                    pattern.search(line_text) is not None
                    for line_text in lines
                )
            return all(
                pattern.search(line_text) is not None
                for line_text in lines
            )
        if name in ("pattern_before", "pattern_after"):
            # 🔎 最初の一致より前・後ろを取り出す。一致が無ければ
            # 前は文字列全体、後ろは空の文字列（partition と同じ）。
            found = pattern.search(text)
            if found is None:
                return text if name == "pattern_before" else ""
            if name == "pattern_before":
                return text[: found.start()]
            return text[found.end() :]
        if name == "pattern_group_all":
            # 🔎 すべての一致から、指定したグループだけを順に
            # 取り出す。一致しなかった任意のグループは空の文字列。
            group_number = self._pattern_group_number(
                pattern, group_value, name, line
            )
            result = [
                found.group(group_number) or ""
                for found in pattern.finditer(text)
            ]
            if len(result) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            return result
        if name == "pattern_find_nth":
            # 🔎 n 番目（1 始まり）の一致。無ければ空の文字列。
            assert limit is not None
            for index, found in enumerate(pattern.finditer(text), 1):
                if index == limit:
                    return found.group()
            return ""
        if name in (
            "pattern_longest_match",
            "pattern_shortest_match",
            "pattern_unique_matches",
            "pattern_match_lengths",
            "pattern_total_match_length",
            "pattern_match_ratio",
            "pattern_join_matches",
        ):
            # 🔎 一致をすべて集めてから答える。最長・最短の
            # 同点は先に現れた一致で、一致が無ければ空の文字列。
            # 重複を除いた一覧は現れた順を保つ。割合は一致した
            # 文字数の合計を文字列の長さで割り、空の文字列は 0。
            matches = [found.group() for found in pattern.finditer(text)]
            if name == "pattern_longest_match":
                return max(matches, key=len) if matches else ""
            if name == "pattern_shortest_match":
                return min(matches, key=len) if matches else ""
            if name == "pattern_total_match_length":
                return sum(len(match) for match in matches)
            if name == "pattern_match_ratio":
                if not text:
                    return 0.0
                return sum(len(match) for match in matches) / len(text)
            if name == "pattern_join_matches":
                separator = values[2]
                assert isinstance(separator, str)
                total = sum(len(match) for match in matches) + len(
                    separator
                ) * max(0, len(matches) - 1)
                if total > _TEXT_RESULT_LIMIT:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果は "
                        f"{_TEXT_RESULT_LIMIT} 文字までです"
                    )
                return separator.join(matches)
            if name == "pattern_unique_matches":
                result = list(dict.fromkeys(matches))
            else:
                result = [len(match) for match in matches]
            if len(result) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            return result
        if name == "pattern_lines_without_matching":
            # 🔎 改行で分けた行のうち、どこにも一致しない行だけを
            # 返す。分け方は split_lines と同じ。
            result = [
                line_text
                for line_text in self._split_lines(text)
                if pattern.search(line_text) is None
            ]
            if len(result) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            return result
        if name in ("pattern_find_all_from", "pattern_count_from"):
            # 🔎 指定した位置から探した一致の全件と件数。位置より
            # 前に始まる一致は対象にしない。
            result = [
                found.group()
                for found in pattern.finditer(text, position)
            ]
            if name == "pattern_count_from":
                return len(result)
            if len(result) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            return result
        if name == "pattern_group_span":
            # 🔎 最初の一致から、番号（0 は全体）か名前で指定した
            # グループの開始・終了位置の組を返す。一致しない場合と、
            # 任意のグループが一致しなかった場合は空のリスト。
            group_number = self._pattern_group_number(
                pattern, group_value, name, line
            )
            found = pattern.search(text)
            if found is None:
                return []
            start, end = found.span(group_number)
            if start == -1:
                return []
            return [start, end]
        if name == "pattern_remove_nth":
            # 🔎 n 番目（1 始まり）の一致だけを取り除く。
            # 無ければそのまま返す。
            return self._pattern_replace(
                pattern, text, "", name, line, nth=limit
            )
        if name in (
            "pattern_take_matches",
            "pattern_drop_matches",
            "pattern_matches_between",
            "pattern_match_frequencies",
            "pattern_most_common_match",
            "pattern_least_common_match",
        ):
            # 🔎 一致をすべて集めてから答える。件数を限る抽出は
            # 一致より多く指定してもある分だけ、範囲の抽出は
            # 両端を含み、範囲が一致の件数を超えた分は無いものと
            # する。出現回数は最初に現れた順で、同点の最頻・
            # 最少は先に現れた一致、一致が無ければ空の文字列。
            matches = [found.group() for found in pattern.finditer(text)]
            if len(matches) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            if name == "pattern_take_matches":
                assert limit is not None
                return matches[:limit]
            if name == "pattern_drop_matches":
                assert limit is not None
                return matches[limit:]
            if name == "pattern_matches_between":
                assert limit is not None and end_limit is not None
                return matches[limit - 1 : end_limit]
            frequencies: dict[str, int] = {}
            for match in matches:
                frequencies[match] = frequencies.get(match, 0) + 1
            if name == "pattern_match_frequencies":
                return frequencies
            if not frequencies:
                return ""
            if name == "pattern_most_common_match":
                return max(frequencies, key=lambda key: frequencies[key])
            return min(frequencies, key=lambda key: frequencies[key])
        if name in (
            "pattern_count_lines_matching",
            "pattern_count_lines_without_matching",
            "pattern_first_line_matching",
            "pattern_last_line_matching",
        ):
            # 🔎 行の分け方は split_lines と同じ。件数は一致する
            # 行としない行を数え、最初・最後は一致する行だけを
            # 対象にし、無ければ空の文字列にする。
            lines = self._split_lines(text)
            matching = [
                line_text
                for line_text in lines
                if pattern.search(line_text) is not None
            ]
            if name == "pattern_count_lines_matching":
                return len(matching)
            if name == "pattern_count_lines_without_matching":
                return len(lines) - len(matching)
            if name == "pattern_first_line_matching":
                return matching[0] if matching else ""
            return matching[-1] if matching else ""
        if name == "pattern_group_spans_all":
            # 🔎 すべての一致から、番号（0 は全体）か名前で指定
            # したグループの開始・終了位置の組を順に返す。任意の
            # グループが一致しなかった一致は空のリストにする。
            group_number = self._pattern_group_number(
                pattern, group_value, name, line
            )
            result = []
            for found in pattern.finditer(text):
                start, end = found.span(group_number)
                result.append([] if start == -1 else [start, end])
                if len(result) > _PATTERN_RESULT_LIMIT:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果は "
                        f"{_PATTERN_RESULT_LIMIT} 件までです"
                    )
            return result
        if name in (
            "pattern_remove_between",
            "pattern_replace_between",
        ):
            # 🔎 n 番目から m 番目まで（両端を含む）の一致だけを
            # 取り除く・置き換える。範囲に一致が無ければそのまま。
            return self._pattern_replace(
                pattern,
                text,
                "" if name == "pattern_remove_between" else replacement,
                name,
                line,
                range_start=limit,
                range_end=end_limit,
            )
        if name in (
            "pattern_has_at_least",
            "pattern_has_at_most",
            "pattern_has_exactly",
            "pattern_sort_matches",
            "pattern_reverse_matches",
            "pattern_matches_min_length",
            "pattern_matches_max_length",
            "pattern_gaps",
            "pattern_gap_lengths",
            "pattern_before_last",
            "pattern_after_last",
            "pattern_named_group_all",
            "pattern_remove_lines_matching",
        ):
            # 🔎 件数の判定は一致の件数と比べ、並び替えは文字
            # コード順、逆順は現れた順の逆にする。長さでの抽出は
            # 両端を含み、一致の間の部分は最初と最後の外側を
            # 含めない。最後の一致の前後は、一致が無ければ前が
            # 文字列全体・後ろが空の文字列になる。名前付き
            # グループの全件は、一致しなかった任意のグループを
            # 空の文字列にし、無い名前はエラーにする。行の
            # 取り除きは split_lines と同じ分け方でつなぎ直す。
            if name == "pattern_remove_lines_matching":
                result_lines = [
                    line_text
                    for line_text in self._split_lines(text)
                    if pattern.search(line_text) is None
                ]
                return "\n".join(result_lines)
            found_matches = list(pattern.finditer(text))
            if len(found_matches) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            matches = [found.group() for found in found_matches]
            if name in (
                "pattern_has_at_least",
                "pattern_has_at_most",
                "pattern_has_exactly",
            ):
                assert limit is not None
                if name == "pattern_has_at_least":
                    return len(matches) >= limit
                if name == "pattern_has_at_most":
                    return len(matches) <= limit
                return len(matches) == limit
            if name == "pattern_sort_matches":
                return sorted(matches)
            if name == "pattern_reverse_matches":
                return matches[::-1]
            if name in (
                "pattern_matches_min_length",
                "pattern_matches_max_length",
            ):
                assert limit is not None
                if name == "pattern_matches_min_length":
                    return [
                        match for match in matches if len(match) >= limit
                    ]
                return [
                    match for match in matches if len(match) <= limit
                ]
            if name in ("pattern_gaps", "pattern_gap_lengths"):
                gaps = [
                    text[found_matches[index].end() : found_matches[index + 1].start()]
                    for index in range(len(found_matches) - 1)
                ]
                if name == "pattern_gaps":
                    return gaps
                return [len(gap) for gap in gaps]
            if name in ("pattern_before_last", "pattern_after_last"):
                if not found_matches:
                    return text if name == "pattern_before_last" else ""
                last_match = found_matches[-1]
                if name == "pattern_before_last":
                    return text[: last_match.start()]
                return text[last_match.end() :]
            group_number = self._pattern_group_number(
                pattern, group_value, name, line
            )
            return [
                found.group(group_number) or ""
                for found in found_matches
            ]
        if name in (
            "pattern_matches_are_unique",
            "pattern_all_matches_same",
            "pattern_longest_matches",
            "pattern_shortest_matches",
            "pattern_matches_of_length",
            "pattern_matches_containing",
            "pattern_matches_starting_with",
            "pattern_matches_ending_with",
            "pattern_mask_first",
            "pattern_mask_last",
            "pattern_remove_lines_without_matching",
            "pattern_line_numbers_matching",
            "pattern_average_match_length",
        ):
            # 🔎 重複が無いかと全部同じかは、一致が 0 件・1 件でも
            # true にする。最長・最短は同点の全件を現れた順に
            # 返し、重複も残す。長さ・部分・接頭辞・接尾辞での
            # 抽出は現れた順を保つ。最初・最後のマスクは一致が
            # 無ければそのままで、空の部分への一致もそのまま残す。
            # 行は split_lines と同じ分け方で、行番号は 1 始まり。
            # 平均は一致が無ければ 0.0 にする。
            if name in (
                "pattern_remove_lines_without_matching",
                "pattern_line_numbers_matching",
            ):
                lines = self._split_lines(text)
                if name == "pattern_remove_lines_without_matching":
                    return "\n".join(
                        line_text
                        for line_text in lines
                        if pattern.search(line_text) is not None
                    )
                result = [
                    number
                    for number, line_text in enumerate(lines, 1)
                    if pattern.search(line_text) is not None
                ]
                if len(result) > _PATTERN_RESULT_LIMIT:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果は "
                        f"{_PATTERN_RESULT_LIMIT} 件までです"
                    )
                return result
            found_matches = list(pattern.finditer(text))
            if len(found_matches) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            matches = [found.group() for found in found_matches]
            if name == "pattern_matches_are_unique":
                return len(set(matches)) == len(matches)
            if name == "pattern_all_matches_same":
                return len(set(matches)) <= 1
            if name in (
                "pattern_longest_matches",
                "pattern_shortest_matches",
            ):
                if not matches:
                    return []
                lengths = [len(match) for match in matches]
                target = (
                    max(lengths)
                    if name == "pattern_longest_matches"
                    else min(lengths)
                )
                return [
                    match for match in matches if len(match) == target
                ]
            if name == "pattern_matches_of_length":
                assert limit is not None
                return [
                    match for match in matches if len(match) == limit
                ]
            if name in (
                "pattern_matches_containing",
                "pattern_matches_starting_with",
                "pattern_matches_ending_with",
            ):
                needle = values[2]
                assert isinstance(needle, str)
                if name == "pattern_matches_containing":
                    return [
                        match for match in matches if needle in match
                    ]
                if name == "pattern_matches_starting_with":
                    return [
                        match
                        for match in matches
                        if match.startswith(needle)
                    ]
                return [
                    match for match in matches if match.endswith(needle)
                ]
            if name == "pattern_average_match_length":
                if not matches:
                    return 0.0
                return sum(len(match) for match in matches) / len(matches)
            if not found_matches:
                return text
            found = (
                found_matches[0]
                if name == "pattern_mask_first"
                else found_matches[-1]
            )
            return (
                text[: found.start()]
                + mask * len(found.group())
                + text[found.end() :]
            )
        if name in (
            "pattern_has_empty_match",
            "pattern_has_nonempty_match",
            "pattern_matches_not_containing",
            "pattern_matches_not_starting_with",
            "pattern_matches_not_ending_with",
            "pattern_count_unique_matches",
            "pattern_median_match_length",
            "pattern_first_match_length",
            "pattern_last_match_length",
            "pattern_line_numbers_without_matching",
            "pattern_mask_nth",
            "pattern_wrap_first_match",
            "pattern_wrap_last_match",
        ):
            # 🔎 空の部分への一致と空でない一致があるかを分けて
            # 確かめる。部分・接頭辞・接尾辞に合わない一致の
            # 抽出は現れた順を保ち、空の文字列を指定すると
            # どの一致にも合うため結果は空になる。種類数は
            # 重複を除いた件数、中央値は偶数件なら真ん中の
            # 2 件の平均で、一致が無ければ 0.0。最初・最後の
            # 長さは一致が無ければ -1（空の部分への一致の 0 と
            # 区別する）。行番号は 1 始まりで split_lines と
            # 同じ分け方。n 番目のマスクと最初・最後の囲みは
            # 対象の一致が無ければそのまま返す。
            if name == "pattern_line_numbers_without_matching":
                lines = self._split_lines(text)
                result = [
                    number
                    for number, line_text in enumerate(lines, 1)
                    if pattern.search(line_text) is None
                ]
                if len(result) > _PATTERN_RESULT_LIMIT:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果は "
                        f"{_PATTERN_RESULT_LIMIT} 件までです"
                    )
                return result
            found_matches = list(pattern.finditer(text))
            if len(found_matches) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            matches = [found.group() for found in found_matches]
            if name == "pattern_has_empty_match":
                return any(match == "" for match in matches)
            if name == "pattern_has_nonempty_match":
                return any(match != "" for match in matches)
            if name in (
                "pattern_matches_not_containing",
                "pattern_matches_not_starting_with",
                "pattern_matches_not_ending_with",
            ):
                needle = values[2]
                assert isinstance(needle, str)
                if name == "pattern_matches_not_containing":
                    return [
                        match for match in matches if needle not in match
                    ]
                if name == "pattern_matches_not_starting_with":
                    return [
                        match
                        for match in matches
                        if not match.startswith(needle)
                    ]
                return [
                    match
                    for match in matches
                    if not match.endswith(needle)
                ]
            if name == "pattern_count_unique_matches":
                return len(set(matches))
            if name == "pattern_median_match_length":
                if not matches:
                    return 0.0
                lengths = sorted(len(match) for match in matches)
                middle = len(lengths) // 2
                if len(lengths) % 2:
                    return float(lengths[middle])
                return (lengths[middle - 1] + lengths[middle]) / 2
            if name in (
                "pattern_first_match_length",
                "pattern_last_match_length",
            ):
                if not matches:
                    return -1
                if name == "pattern_first_match_length":
                    return len(matches[0])
                return len(matches[-1])
            if name == "pattern_mask_nth":
                assert limit is not None
                if limit > len(found_matches):
                    return text
                found = found_matches[limit - 1]
                return (
                    text[: found.start()]
                    + mask * len(found.group())
                    + text[found.end() :]
                )
            if not found_matches:
                return text
            left, right = values[2], values[3]
            assert isinstance(left, str) and isinstance(right, str)
            if len(text) + len(left) + len(right) > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            found = (
                found_matches[0]
                if name == "pattern_wrap_first_match"
                else found_matches[-1]
            )
            return (
                text[: found.start()]
                + left
                + found.group()
                + right
                + text[found.end() :]
            )
        if name in (
            "pattern_center_matches",
            "pattern_every_nth_match",
            "pattern_matches_length_between",
            "pattern_nth_from_end_match",
            "pattern_reverse_each_match",
            "pattern_sort_matches_by_length",
            "pattern_wrap_nth_match",
            "pattern_mask_between",
            "pattern_count_empty_matches",
            "pattern_count_nonempty_matches",
            "pattern_max_match_length",
            "pattern_min_match_length",
            "pattern_total_gap_length",
        ):
            # 🔎 中央は奇数件で 1 件・偶数件で 2 件、n 個おきは
            # 最初の一致から数える。長さの範囲は両端を含み、
            # 後ろから n 番目は対象が無ければ空の文字列。一致
            # ごとの反転はその場で文字を逆にし、長さ順は同じ
            # 長さでは現れた順を保つ。n 番目の囲みと範囲の
            # マスクは対象の一致が無ければそのまま返す。長さの
            # 最大・最小は一致が無ければ -1（空の部分への一致の
            # 0 と区別する）。間の部分の合計は最初と最後の外側を
            # 含めず、一致が 1 件以下なら 0。
            found_matches = list(pattern.finditer(text))
            if len(found_matches) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            matches = [found.group() for found in found_matches]
            if name == "pattern_center_matches":
                if not matches:
                    return []
                middle = len(matches) // 2
                if len(matches) % 2:
                    return [matches[middle]]
                return [matches[middle - 1], matches[middle]]
            if name == "pattern_every_nth_match":
                assert limit is not None
                return matches[::limit]
            if name == "pattern_matches_length_between":
                assert limit is not None and end_limit is not None
                return [
                    match
                    for match in matches
                    if limit <= len(match) <= end_limit
                ]
            if name == "pattern_nth_from_end_match":
                assert limit is not None
                if limit > len(matches):
                    return ""
                return matches[-limit]
            if name == "pattern_sort_matches_by_length":
                return sorted(matches, key=len)
            if name == "pattern_count_empty_matches":
                return sum(1 for match in matches if match == "")
            if name == "pattern_count_nonempty_matches":
                return sum(1 for match in matches if match != "")
            if name in (
                "pattern_max_match_length",
                "pattern_min_match_length",
            ):
                if not matches:
                    return -1
                lengths = [len(match) for match in matches]
                if name == "pattern_max_match_length":
                    return max(lengths)
                return min(lengths)
            if name == "pattern_total_gap_length":
                return sum(
                    found_matches[index].start()
                    - found_matches[index - 1].end()
                    for index in range(1, len(found_matches))
                )
            if name == "pattern_reverse_each_match":
                result = []
                last = 0
                for found in found_matches:
                    result.append(text[last : found.start()])
                    result.append(found.group()[::-1])
                    last = found.end()
                result.append(text[last:])
                return "".join(result)
            if name == "pattern_mask_between":
                assert limit is not None and end_limit is not None
                result = []
                last = 0
                for number, found in enumerate(found_matches, 1):
                    result.append(text[last : found.start()])
                    if limit <= number <= end_limit:
                        result.append(mask * len(found.group()))
                    else:
                        result.append(found.group())
                    last = found.end()
                result.append(text[last:])
                return "".join(result)
            assert limit is not None
            if limit > len(found_matches):
                return text
            left, right = values[3], values[4]
            assert isinstance(left, str) and isinstance(right, str)
            if len(text) + len(left) + len(right) > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            found = found_matches[limit - 1]
            return (
                text[: found.start()]
                + left
                + found.group()
                + right
                + text[found.end() :]
            )
        if name == "pattern_named_groups":
            # 🔎 最初の一致の名前付きグループを辞書で返す。一致
            # しなければ空の辞書、一致しなかったグループは空の
            # 文字列にする（pattern_groups と同じ流儀）。
            found = pattern.search(text)
            if found is None:
                return {}
            return {
                key: "" if value is None else value
                for key, value in found.groupdict().items()
            }
        if name == "pattern_group":
            # 🔎 最初の一致から、番号（0 は全体）か名前で指定した
            # グループだけを取り出す。一致しない場合と、任意の
            # グループが一致しなかった場合は空の文字列にする。
            group_number = self._pattern_group_number(
                pattern, group_value, name, line
            )
            found = pattern.search(text)
            if found is None:
                return ""
            return found.group(group_number) or ""
        if name == "pattern_lines_matching":
            # 🔎 改行で分けた行のうち、どこかに一致する行だけを
            # 返す。分け方は split_lines と同じで、最後の改行の
            # 後ろに空の行は作らない。
            result = [
                line_text
                for line_text in self._split_lines(text)
                if pattern.search(line_text) is not None
            ]
            if len(result) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            return result
        if name == "pattern_split_keep":
            # 🔎 一致した部分を区切りとして残しながら分ける。
            # 部分と区切りが交互に並び、空の部分も残す。
            result = []
            last = 0
            for found in pattern.finditer(text):
                result.append(text[last : found.start()])
                result.append(found.group())
                last = found.end()
                if len(result) > _PATTERN_RESULT_LIMIT:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果は "
                        f"{_PATTERN_RESULT_LIMIT} 件までです"
                    )
            result.append(text[last:])
            if len(result) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            return result
        if name in ("pattern_split", "pattern_split_limit"):
            # 🔎 一致した部分を区切りにして分ける。空の部分も残す
            # （split と同じ）。グループの中身は結果に入れない
            # （re.split は入れてしまうため、一致位置から分ける）。
            # pattern_split_limit は件数の上限までで分け、残りは
            # 最後の要素にそのまま残す。
            result = []
            last = 0
            for found in pattern.finditer(text):
                if limit is not None and len(result) >= limit - 1:
                    break
                result.append(text[last : found.start()])
                last = found.end()
            result.append(text[last:])
            if len(result) > _PATTERN_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_PATTERN_RESULT_LIMIT} 件までです"
                )
            return result
        if name in ("pattern_remove_first", "pattern_remove_last"):
            # 🔎 最初・最後の一致だけを取り除く。
            return self._pattern_replace(
                pattern,
                text,
                "",
                name,
                line,
                1 if name == "pattern_remove_first" else None,
                last=name == "pattern_remove_last",
            )
        if name == "pattern_wrap_matches":
            # 🔎 一致した部分を、指定した文字列で前後から囲む。
            # 空の部分への一致も囲む。結果は文字列の上限まで。
            left, right = values[2], values[3]
            assert isinstance(left, str) and isinstance(right, str)
            result = []
            total = 0
            last = 0
            for found in pattern.finditer(text):
                chunk = (
                    text[last : found.start()]
                    + left
                    + found.group()
                    + right
                )
                total += len(chunk)
                if total > _TEXT_RESULT_LIMIT:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果は "
                        f"{_TEXT_RESULT_LIMIT} 文字までです"
                    )
                result.append(chunk)
                last = found.end()
            tail = text[last:]
            if total + len(tail) > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            result.append(tail)
            return "".join(result)
        if name == "pattern_remove":
            # 🔎 一致した部分をすべて取り除く。
            return self._pattern_replace(pattern, text, "", name, line)
        if name == "pattern_mask":
            # 🔎 一致した部分を、同じ文字数の伏せる文字に変える。
            # 空の部分への一致はそのまま残す。
            result = []
            last = 0
            for found in pattern.finditer(text):
                result.append(text[last : found.start()])
                result.append(mask * len(found.group()))
                last = found.end()
            result.append(text[last:])
            return "".join(result)
        # 🔎 pattern_replace はすべて、pattern_replace_first は
        # 最初の 1 件、pattern_replace_last は最後の 1 件、
        # pattern_replace_times は指定の回数まで置き換える
        # （回数 0 はそのまま）。pattern_replace_group は各一致の
        # 指定したグループだけを置き換える。
        assert replacement is not None
        if name == "pattern_replace_group":
            return self._pattern_replace_group(
                pattern, text, group_value, replacement, name, line
            )
        times = None
        if name == "pattern_replace_first":
            times = 1
        elif name == "pattern_replace_times":
            times = limit
        return self._pattern_replace(
            pattern,
            text,
            replacement,
            name,
            line,
            times,
            last=name == "pattern_replace_last",
            nth=limit if name == "pattern_replace_nth" else None,
        )

    @staticmethod
    def _pattern_limit(
        name: str, value: object, label: str, minimum: int, line: int
    ) -> int:
        # 🔎 回数・件数は真偽値でない整数で、下限以上だけ認める。
        # 小数の整数値（2.0 のような形）も整数として扱う。
        if (
            not _is_number(value)
            or (isinstance(value, float) and not value.is_integer())
            or value < minimum
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の{label}は"
                f"{minimum} 以上の整数で書いてください"
            )
        return int(value)

    @staticmethod
    def _check_pattern_group_shape(
        name: str, value: object, line: int
    ) -> None:
        # 🔎 グループは 0 以上の整数（0 は一致全体）か、空でない
        # 名前の文字列で書く。真偽値は整数として扱わない。
        if isinstance(value, str):
            if value:
                return
        elif _is_number(value) and (
            not isinstance(value, float) or value.is_integer()
        ) and value >= 0:
            return
        raise AslRuntimeError(
            f"line {line}: {name} のグループは "
            "0 以上の整数か名前で書いてください"
        )

    @staticmethod
    def _pattern_group_number(
        pattern: re.Pattern[str], value: object, name: str, line: int
    ) -> int:
        # 🔎 番号か名前で書かれたグループを番号へ直す。パターンに
        # 無いグループは、一致が無くても先に知らせる。
        if isinstance(value, str):
            if value in pattern.groupindex:
                return pattern.groupindex[value]
        elif _is_number(value) and int(value) <= pattern.groups:
            return int(value)
        raise AslRuntimeError(
            f"line {line}: {name} に対応するグループがありません"
        )

    def _compile_pattern(
        self,
        name: str,
        value: object,
        flag_values: list[object],
        line: int,
        end_anchor: bool = False,
    ) -> re.Pattern[str]:
        # 🔎 パターンと指定を確かめてから組み立てる。空のパターン、
        # 長すぎるパターン、知らない指定、重すぎる形は、探し始める
        # 前に行番号付きの日本語エラーで止める。
        if not isinstance(value, str):
            raise AslRuntimeError(
                f"line {line}: {name} のパターンは"
                "文字列で書いてください"
            )
        if not value:
            raise AslRuntimeError(
                f"line {line}: {name} のパターンは空にできません"
            )
        if len(value) > _PATTERN_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} のパターンは "
                f"{_PATTERN_LIMIT} 文字までです"
            )
        flags = 0
        if flag_values:
            flag_text = flag_values[0]
            if not isinstance(flag_text, str):
                raise AslRuntimeError(
                    f"line {line}: {name} の指定は"
                    "文字列で書いてください"
                )
            known = {"i": re.IGNORECASE, "m": re.MULTILINE, "s": re.DOTALL}
            for char in flag_text:
                if char not in known:
                    raise AslRuntimeError(
                        f"line {line}: {name} の指定 '{char}' は"
                        "使えません（i / m / s だけです）"
                    )
                if flags & known[char]:
                    raise AslRuntimeError(
                        f"line {line}: {name} の指定 '{char}' が"
                        "重なっています"
                    )
                flags |= known[char]
        self._check_pattern_weight(value, name, line)
        try:
            compiled = re.compile(value, flags)
        except re.error as error:
            position = (error.pos or 0) + 1
            raise AslRuntimeError(
                f"line {line}: {name} のパターンが正しくありません"
                f"（パターンの {position} 文字目付近: {error.msg}）"
            ) from None
        if not end_anchor:
            return compiled
        # 🔎 末尾で終わる一致だけを探せる形にする。先頭の全体指定
        # （(?i) など）は、その範囲だけに効く形へ直してから包む。
        return re.compile(self._end_anchored_pattern(value), flags)

    @staticmethod
    def _end_anchored_pattern(value: str) -> str:
        # 🔎 パターン全体を 1 つのまとまりにして、文字列の末尾で
        # 終わることを求める。コメントと全体指定が先頭にある形も、
        # 意味を変えずに包めるようにする。
        prefix = ""
        rest = value
        while rest.startswith("(?#"):
            end = rest.find(")")
            if end == -1:
                break
            prefix += rest[: end + 1]
            rest = rest[end + 1 :]
        flag_chars: list[str] = []
        while True:
            found = re.match(r"\(\?([aiLmsux]+)\)", rest)
            if found is None:
                break
            for char in found.group(1):
                if char not in flag_chars:
                    flag_chars.append(char)
            rest = rest[found.end() :]
        if flag_chars:
            rest = f"(?{''.join(flag_chars)}:{rest})"
        return f"{prefix}(?:{rest})\\Z"

    @classmethod
    def _check_pattern_weight(
        cls, pattern: str, name: str, line: int
    ) -> None:
        # 🔎 終わらなくなるほど重い形を、探し始める前に止める。
        # 2 回以上繰り返すグループの中に繰り返しや選択肢（|）が
        # ある形（(a+)+ や (a|aa)+ など）は、一致しない文字列で
        # 試し方が爆発的に増えるため受け付けない。0 回か 1 回の
        # グループ（([0-9]+)? など）は爆発しないため認める。
        # 後方参照と先読み・
        # 後読みも、重さと分かりにくさから受け付けない。繰り返し
        # 回数の上限もここで確かめる。形そのものの誤り（括弧の
        # 対応違いなど）は組み立て時のエラーに任せる。
        # 💡 グループごとに「中に繰り返しがあるか」「中に選択肢が
        # あるか」を覚え、閉じたグループへ繰り返しが付いた時点で
        # 中身を確かめる。入れ子の内側の情報は外側へも伝える。
        stack: list[list[bool]] = [[False, False]]
        last_group: list[bool] | None = None
        quantified = False
        position = 0
        while position < len(pattern):
            char = pattern[position]
            if char == "\\":
                following = pattern[position + 1 : position + 2]
                if following and following in "123456789":
                    raise AslRuntimeError(
                        f"line {line}: {name} のパターンでは"
                        "後方参照（\\1 など）は使えません"
                    )
                last_group = None
                quantified = False
                position += 2
                continue
            if char == "[":
                position = cls._skip_character_class(pattern, position)
                last_group = None
                quantified = False
                continue
            if char == "(":
                position, opened = cls._pattern_group_open(
                    pattern, position, name, line
                )
                if opened:
                    stack.append([False, False])
                last_group = None
                quantified = False
                continue
            if char == ")":
                closed = stack.pop() if len(stack) > 1 else [False, False]
                # 💡 内側の繰り返し・選択肢は、外側のグループの
                # 中身としても数える（((a+))+ も止めるため）。
                stack[-1][0] = stack[-1][0] or closed[0]
                stack[-1][1] = stack[-1][1] or closed[1]
                last_group = closed
                quantified = False
                position += 1
                continue
            if char == "|":
                stack[-1][1] = True
                last_group = None
                quantified = False
                position += 1
                continue
            if char in "*+?":
                if quantified and char in "+?":
                    # 💡 繰り返しの後ろの +（所有格）と ?（控えめ）は
                    # 繰り返しそのものではなく、付け足しの指定。
                    position += 1
                    continue
                if char in "*+":
                    cls._check_quantified_group(last_group, name, line)
                stack[-1][0] = True
                quantified = True
                position += 1
                continue
            if char == "{":
                bounds = re.match(
                    r"\{([0-9]*)(?:,([0-9]*))?\}", pattern[position:]
                )
                if bounds is not None and (
                    bounds.group(1) or bounds.group(2)
                ):
                    for bound in bounds.groups():
                        if bound and int(bound) > _PATTERN_REPEAT_LIMIT:
                            raise AslRuntimeError(
                                f"line {line}: {name} のパターンの"
                                "繰り返し回数は "
                                f"{_PATTERN_REPEAT_LIMIT} までです"
                            )
                    # 💡 上限が 1 回までの繰り返し（{0,1} や {1}）は
                    # 重さが爆発しないため、グループの中身は問わない。
                    upper = bounds.group(2)
                    if "," in bounds.group(0):
                        repeats = int(upper) if upper else None
                    else:
                        repeats = int(bounds.group(1))
                    if repeats is None or repeats > 1:
                        cls._check_quantified_group(
                            last_group, name, line
                        )
                    stack[-1][0] = True
                    quantified = True
                    position += bounds.end()
                    continue
            last_group = None
            quantified = False
            position += 1

    @staticmethod
    def _check_quantified_group(
        group: list[bool] | None, name: str, line: int
    ) -> None:
        # 🔎 2 回以上繰り返す相手がグループで、その中に繰り返しや
        # 選択肢がある形は止める（重さの爆発を防ぐため）。
        if group is not None and (group[0] or group[1]):
            raise AslRuntimeError(
                f"line {line}: {name} のパターンは重すぎるため"
                "使えません（2 回以上繰り返すグループの中に"
                "繰り返しや | は書けません）"
            )

    @staticmethod
    def _skip_character_class(pattern: str, position: int) -> int:
        # 🔎 [abc] の中は文字そのものとして読む（中の * や | は
        # 繰り返し・選択肢ではない）。先頭の ] は文字として扱う。
        position += 1
        if pattern[position : position + 1] == "^":
            position += 1
        if pattern[position : position + 1] == "]":
            position += 1
        while position < len(pattern):
            if pattern[position] == "\\":
                position += 2
                continue
            if pattern[position] == "]":
                return position + 1
            position += 1
        return position

    @staticmethod
    def _pattern_group_open(
        pattern: str, position: int, name: str, line: int
    ) -> tuple[int, bool]:
        # 🔎 グループの始まりを読む。戻り値は次の位置と、閉じ括弧を
        # 待つグループかどうか。先読み・後読み・後方参照・条件分岐は
        # 受け付けず、(?i) のような指定だけの形はグループにしない。
        rest = pattern[position:]
        for prefix, label in (
            ("(?=", "先読み（(?=...)）"),
            ("(?!", "先読み（(?!...)）"),
            ("(?<=", "後読み（(?<=...)）"),
            ("(?<!", "後読み（(?<!...)）"),
            ("(?P=", "後方参照（(?P=...)）"),
            ("(?(", "条件分岐（(?(...)...)）"),
        ):
            if rest.startswith(prefix):
                raise AslRuntimeError(
                    f"line {line}: {name} のパターンでは"
                    f"{label}は使えません"
                )
        if rest.startswith("(?#"):
            # 💡 コメントは閉じ括弧まで読み飛ばす。
            end = pattern.find(")", position)
            return (len(pattern) if end == -1 else end + 1), False
        flags_only = re.match(r"\(\?[aiLmsux-]+\)", rest)
        if flags_only is not None:
            return position + flags_only.end(), False
        for prefix in ("(?:", "(?>", "(?P<", "(?<"):
            if rest.startswith(prefix):
                if prefix in ("(?P<", "(?<"):
                    end = pattern.find(">", position)
                    if end == -1:
                        return len(pattern), True
                    return end + 1, True
                return position + len(prefix), True
        scoped = re.match(r"\(\?[aiLmsux-]+:", rest)
        if scoped is not None:
            return position + scoped.end(), True
        return position + 1, True

    def _pattern_replace(
        self,
        pattern: re.Pattern[str],
        text: str,
        replacement: str,
        name: str,
        line: int,
        times: int | None = None,
        last: bool = False,
        nth: int | None = None,
        range_start: int | None = None,
        range_end: int | None = None,
    ) -> str:
        # 🔎 置き換える文字列では $0 が一致全体、$1 / ${1} が
        # グループ、${名前} が名前付きグループ、$$ が $ そのもの。
        # それ以外の $ は書き間違いとして止める（一致が無くても
        # 先に確かめる）。結果は文字列の上限までにする。times が
        # あれば左からその回数までだけ置き換える（0 はそのまま）。
        # last の場合は最後の一致だけ、nth の場合は n 番目の
        # 一致だけ、range_start / range_end の場合はその範囲
        # （両端を含む）の一致だけを置き換える。
        pieces = self._replacement_pieces(pattern, replacement, name, line)
        if last:
            found_last: re.Match[str] | None = None
            for found in pattern.finditer(text):
                found_last = found
            if found_last is None:
                return text
            result_text = (
                text[: found_last.start()]
                + self._expanded_replacement(found_last, pieces)
                + text[found_last.end() :]
            )
            if len(result_text) > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            return result_text
        result: list[str] = []
        total = 0
        last = 0
        done = 0
        for found in pattern.finditer(text):
            if times is not None and done >= times:
                break
            done += 1
            selected = True
            if nth is not None and done != nth:
                selected = False
            if range_start is not None and not (
                range_start <= done <= (range_end or done)
            ):
                selected = False
            chunk = text[last : found.start()] + (
                self._expanded_replacement(found, pieces)
                if selected
                else found.group()
            )
            total += len(chunk)
            if total > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            result.append(chunk)
            last = found.end()
        tail = text[last:]
        if total + len(tail) > _TEXT_RESULT_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の結果は "
                f"{_TEXT_RESULT_LIMIT} 文字までです"
            )
        result.append(tail)
        return "".join(result)

    def _pattern_replace_group(
        self,
        pattern: re.Pattern[str],
        text: str,
        group_value: object,
        replacement: str,
        name: str,
        line: int,
    ) -> str:
        # 🔎 各一致の中で、指定したグループの部分だけを置き換える。
        # 置き換える文字列の $1 などは一致全体を基準にし、任意の
        # グループが一致しなかった一致はそのまま残す。グループ 0
        # （一致全体）を指定した場合は通常の置換と同じになる。
        group_number = self._pattern_group_number(
            pattern, group_value, name, line
        )
        pieces = self._replacement_pieces(pattern, replacement, name, line)
        result: list[str] = []
        total = 0
        last = 0
        for found in pattern.finditer(text):
            start, end = found.span(group_number)
            if start == -1:
                continue
            chunk = text[last:start] + self._expanded_replacement(
                found, pieces
            )
            total += len(chunk)
            if total > _TEXT_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果は "
                    f"{_TEXT_RESULT_LIMIT} 文字までです"
                )
            result.append(chunk)
            last = end
        tail = text[last:]
        if total + len(tail) > _TEXT_RESULT_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の結果は "
                f"{_TEXT_RESULT_LIMIT} 文字までです"
            )
        result.append(tail)
        return "".join(result)

    @staticmethod
    def _expanded_replacement(
        found: re.Match[str], pieces: list[str | int]
    ) -> str:
        # 🔎 $1 などの部分を、その一致のグループの中身へ直す。
        # 一致しなかったグループは空の文字列にする。
        return "".join(
            piece
            if isinstance(piece, str)
            else (found.group(piece) or "")
            for piece in pieces
        )

    @staticmethod
    def _replacement_pieces(
        pattern: re.Pattern[str],
        replacement: str,
        name: str,
        line: int,
    ) -> list[str | int]:
        # 🔎 置き換える文字列を、文字そのものとグループ番号の並びに
        # 分ける。無いグループを指す $ はここで止める。
        pieces: list[str | int] = []
        position = 0
        while position < len(replacement):
            char = replacement[position]
            if char != "$":
                pieces.append(char)
                position += 1
                continue
            following = replacement[position + 1 : position + 2]
            if following == "$":
                pieces.append("$")
                position += 2
                continue
            if following == "{":
                end = replacement.find("}", position + 2)
                if end == -1:
                    raise AslRuntimeError(
                        f"line {line}: {name} の置き換える文字列の "
                        "${...} が閉じていません"
                    )
                key = replacement[position + 2 : end]
                if key.isascii() and key.isdigit():
                    number = int(key) if len(key) <= 9 else -1
                    if number < 0 or number > pattern.groups:
                        raise AslRuntimeError(
                            f"line {line}: {name} の置き換える文字列の "
                            f"${{{key}}} に対応するグループがありません"
                        )
                    pieces.append(number)
                elif key in pattern.groupindex:
                    pieces.append(pattern.groupindex[key])
                else:
                    raise AslRuntimeError(
                        f"line {line}: {name} の置き換える文字列の "
                        f"${{{key}}} に対応するグループがありません"
                    )
                position = end + 1
                continue
            if following and following in "0123456789":
                number = int(following)
                if number > pattern.groups:
                    raise AslRuntimeError(
                        f"line {line}: {name} の置き換える文字列の "
                        f"${number} に対応するグループがありません"
                    )
                pieces.append(number)
                position += 2
                continue
            raise AslRuntimeError(
                f"line {line}: {name} の置き換える文字列では "
                "$ の後ろに数字か {名前} か $ を書いてください"
            )
        return pieces


    # 📌 ハッシュと符号化（Phase 28）
    def _encoding_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔐 文字列を UTF-8 のバイト列として扱う。ハッシュは
        # 元に戻せない要約で、符号化（Base64・16 進数・URL）は
        # 誰でも戻せる形への書き換え。どちらも暗号化ではない。
        text = self._require_string(values[0], line, name)
        if len(text) > _ENCODING_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は "
                f"{_ENCODING_LIMIT} 文字までです"
            )
        if name in ("hash_shake128", "hash_shake256"):
            # 🔐 出力の長さをバイト数で指定できるハッシュ。
            # 省略時は 32 バイト（64 桁）。短い出力は長い出力の
            # 先頭と一致する。長すぎる指定は書き方の誤りとする。
            length = 32
            if len(values) == 2:
                length = self._require_integer(
                    values[1], line, name, "バイト数"
                )
            if not 1 <= length <= 512:
                raise AslRuntimeError(
                    f"line {line}: {name} のバイト数は "
                    "1 から 512 までで書いてください"
                )
            algorithm = (
                hashlib.shake_128
                if name == "hash_shake128"
                else hashlib.shake_256
            )
            return algorithm(text.encode("utf-8")).hexdigest(length)
        if name in (
            "hash_md5",
            "hash_sha1",
            "hash_sha224",
            "hash_sha256",
            "hash_sha384",
            "hash_sha512",
            "hash_sha3_256",
            "hash_sha3_512",
            "hash_sha3_224",
            "hash_sha3_384",
            "hash_blake2s",
            "hash_blake2b",
            "hash_sha512_224",
            "hash_sha512_256",
        ):
            # 🔐 小文字の 16 進数で返す。同じ文字列からは常に
            # 同じ値になり、少しでも違うと大きく変わる。方式は
            # 名前に含め、桁数だけでは決めない（SHA-256 と
            # SHA3-256 はどちらも 64 桁）。
            algorithm = {
                # 🔐 MD5・SHA-1 は古い方式で、改ざん防止には
                # 使えない。古い値との照合用にだけ用意する。
                "hash_md5": lambda data: hashlib.md5(
                    data, usedforsecurity=False
                ),
                "hash_sha1": lambda data: hashlib.sha1(
                    data, usedforsecurity=False
                ),
                "hash_sha224": hashlib.sha224,
                "hash_sha256": hashlib.sha256,
                "hash_sha384": hashlib.sha384,
                "hash_sha512": hashlib.sha512,
                "hash_sha3_256": hashlib.sha3_256,
                "hash_sha3_512": hashlib.sha3_512,
                "hash_sha3_224": hashlib.sha3_224,
                "hash_sha3_384": hashlib.sha3_384,
                "hash_blake2s": hashlib.blake2s,
                "hash_blake2b": hashlib.blake2b,
                # 🔐 SHA-512 を切り詰めた方式で、SHA-224 /
                # SHA-256 とは別の値になる。
                "hash_sha512_224": lambda data: hashlib.new(
                    "sha512_224", data
                ),
                "hash_sha512_256": lambda data: hashlib.new(
                    "sha512_256", data
                ),
            }[name]
            return algorithm(text.encode("utf-8")).hexdigest()
        if name in (
            "hmac_sha224",
            "hmac_sha256",
            "hmac_sha384",
            "hmac_sha512",
            "hmac_sha3_256",
            "hmac_sha3_512",
            "hmac_sha3_224",
            "hmac_sha3_384",
            "hmac_sha512_224",
            "hmac_sha512_256",
            "hmac_blake2s",
            "hmac_blake2b",
            "hmac_matches",
        ):
            # 🔐 鍵と組み合わせたハッシュ。鍵を知らない相手は
            # 同じ値を再現できないため、改ざんの確認に使える
            # （鍵そのものは結果から分からない）。鍵も文字列で、
            # 空の鍵は書き方の誤りとして知らせる。照合では方式の
            # 省略時は SHA-256 とし、大文字・小文字は区別しない。
            key = self._require_string(values[1], line, name)
            if not key:
                raise AslRuntimeError(
                    f"line {line}: {name} の鍵は"
                    "空でない文字列で書いてください"
                )
            if len(key) > _ENCODING_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: {name} の鍵は "
                    f"{_ENCODING_LIMIT} 文字までです"
                )
            algorithms = {
                "sha224": (hashlib.sha224, 56),
                "sha256": (hashlib.sha256, 64),
                "sha384": (hashlib.sha384, 96),
                "sha512": (hashlib.sha512, 128),
                "sha3_256": (hashlib.sha3_256, 64),
                "sha3_512": (hashlib.sha3_512, 128),
                "sha3_224": (hashlib.sha3_224, 56),
                "sha3_384": (hashlib.sha3_384, 96),
                # 🔐 SHA-512 を切り詰めた方式で、SHA-224 /
                # SHA-256 の HMAC とは別の値になる。
                "sha512_224": (
                    lambda data=b"": hashlib.new(
                        "sha512_224", data
                    ),
                    56,
                ),
                "sha512_256": (
                    lambda data=b"": hashlib.new(
                        "sha512_256", data
                    ),
                    64,
                ),
                "blake2s": (hashlib.blake2s, 64),
                "blake2b": (hashlib.blake2b, 128),
            }
            if name == "hmac_matches":
                algorithm_name = "sha256"
                if len(values) == 4:
                    algorithm_name = self._require_string(
                        values[3], line, name
                    )
                chosen = algorithms.get(algorithm_name)
                if chosen is None:
                    raise AslRuntimeError(
                        f"line {line}: {name} の方式は "
                        '"sha224" / "sha256" / "sha384" / '
                        '"sha512" / "sha3_224" / "sha3_256" / '
                        '"sha3_384" / "sha3_512" / '
                        '"sha512_224" / "sha512_256" / '
                        '"blake2s" / "blake2b" '
                        "のどれかで書いてください"
                    )
                digest, digits = chosen
                expected = (
                    self._require_string(values[2], line, name)
                    .strip()
                    .lower()
                )
                if len(expected) != digits or any(
                    char not in "0123456789abcdef"
                    for char in expected
                ):
                    raise AslRuntimeError(
                        f"line {line}: {name} の値は "
                        f"{algorithm_name} の {digits} 桁の"
                        "16 進数で書いてください"
                    )
            else:
                digest, digits = algorithms[name.removeprefix("hmac_")]
                expected = None
            actual = hmac.new(
                key.encode("utf-8"),
                text.encode("utf-8"),
                digest,
            ).hexdigest()
            if expected is None:
                return actual
            return hmac.compare_digest(actual, expected)
        if name in (
            "checksum_crc32",
            "checksum_adler32",
            "checksum_fnv1a_32",
            "checksum_fnv1a_64",
            "checksum_djb2",
            "checksum_fnv1_32",
            "checksum_fnv1_64",
            "checksum_sdbm",
        ):
            # 🔐 壊れていないかの確認用で、ハッシュより短い。
            # 0 以上の整数で返す。改ざんの防止には使えない。
            # FNV-1a は 32 ビット版と 64 ビット版、djb2 は
            # 32 ビットに収めた値を返す。空の文字列では
            # それぞれの初期値を返す。
            return self._checksum_value(
                text.encode("utf-8"),
                {
                    "checksum_crc32": "crc32",
                    "checksum_adler32": "adler32",
                    "checksum_fnv1a_32": "fnv1a32",
                    "checksum_fnv1a_64": "fnv1a64",
                    "checksum_djb2": "djb2",
                    "checksum_fnv1_32": "fnv132",
                    "checksum_fnv1_64": "fnv164",
                    "checksum_sdbm": "sdbm",
                }[name],
            )
        if name == "checksum_matches":
            # 🔐 チェックサムの数と比べる。種類の省略時は CRC32。
            # 形の違う種類や範囲外の数は、一致しないのではなく
            # 書き方の誤りとして知らせる。
            expected = self._require_integer(
                values[1], line, name, "比べる数"
            )
            kind = "crc32"
            if len(values) == 3:
                kind = self._require_string(values[2], line, name)
            limits = {
                "crc32": 4294967295,
                "adler32": 4294967295,
                "fnv1a32": 4294967295,
                "fnv1a64": 18446744073709551615,
                "djb2": 4294967295,
                "fnv132": 4294967295,
                "fnv164": 18446744073709551615,
                "sdbm": 4294967295,
            }
            if kind not in limits:
                raise AslRuntimeError(
                    f"line {line}: {name} の種類は "
                    '"crc32" / "adler32" / "fnv1a32" / '
                    '"fnv1a64" / "djb2" / "fnv132" / '
                    '"fnv164" / "sdbm" のどれかで書いてください'
                )
            if not 0 <= expected <= limits[kind]:
                raise AslRuntimeError(
                    f"line {line}: {name} の比べる数は "
                    f"0 から {limits[kind]} までで書いてください"
                )
            actual = self._checksum_value(
                text.encode("utf-8"), kind
            )
            return actual == expected
        if name == "hash_matches":
            # 🔐 方式を書かない場合は従来どおりハッシュ値の長さ
            # （64 / 96 / 128 桁）から SHA-256 / SHA-384 /
            # SHA-512 を決める。SHA-224 や SHA3 のように長さだけ
            # では決まらない方式は、3 つ目の引数で名前を書く。
            # 大文字・小文字は区別しない。比べ方はかかる時間が
            # 位置で変わらない方法にする。
            expected = self._require_string(values[1], line, name)
            stripped = expected.strip().lower()
            named = {
                "md5": (
                    lambda data: hashlib.md5(
                        data, usedforsecurity=False
                    ),
                    32,
                ),
                "sha1": (
                    lambda data: hashlib.sha1(
                        data, usedforsecurity=False
                    ),
                    40,
                ),
                "sha224": (hashlib.sha224, 56),
                "sha256": (hashlib.sha256, 64),
                "sha384": (hashlib.sha384, 96),
                "sha512": (hashlib.sha512, 128),
                "sha3_256": (hashlib.sha3_256, 64),
                "sha3_512": (hashlib.sha3_512, 128),
                "sha3_224": (hashlib.sha3_224, 56),
                "sha3_384": (hashlib.sha3_384, 96),
                "blake2s": (hashlib.blake2s, 64),
                "blake2b": (hashlib.blake2b, 128),
                "sha512_224": (
                    lambda data: hashlib.new("sha512_224", data),
                    56,
                ),
                "sha512_256": (
                    lambda data: hashlib.new("sha512_256", data),
                    64,
                ),
            }
            if len(values) == 3:
                algorithm_name = self._require_string(
                    values[2], line, name
                )
                chosen = named.get(algorithm_name)
                if chosen is None:
                    raise AslRuntimeError(
                        f"line {line}: {name} の方式は "
                        '"md5" / "sha1" / "sha224" / '
                        '"sha256" / "sha384" / "sha512" / '
                        '"sha3_224" / "sha3_256" / "sha3_384" / '
                        '"sha3_512" / "blake2s" / "blake2b" / '
                        '"sha512_224" / "sha512_256" '
                        "のどれかで書いてください"
                    )
                algorithm, digits = chosen
                if len(stripped) != digits or any(
                    char not in "0123456789abcdef"
                    for char in stripped
                ):
                    raise AslRuntimeError(
                        f"line {line}: {name} のハッシュ値は "
                        f"{algorithm_name} の {digits} 桁の"
                        "16 進数で書いてください"
                    )
            else:
                algorithms = {
                    64: hashlib.sha256,
                    96: hashlib.sha384,
                    128: hashlib.sha512,
                }
                algorithm = algorithms.get(len(stripped))
                if algorithm is None or any(
                    char not in "0123456789abcdef"
                    for char in stripped
                ):
                    raise AslRuntimeError(
                        f"line {line}: {name} のハッシュ値は "
                        "64・96・128 桁の 16 進数で書いてください"
                    )
            actual = algorithm(text.encode("utf-8")).hexdigest()
            return hmac.compare_digest(actual, stripped)
        if name in (
            "is_valid_base64",
            "is_valid_hex",
            "is_valid_url_encoded",
            "is_valid_base64_url",
            "is_valid_base32",
            "is_valid_base85",
            "is_valid_base32_hex",
            "is_valid_ascii85",
            "is_valid_quoted_printable",
            "is_valid_base58",
            "is_valid_z85",
            "is_valid_base45",
            "is_valid_base62",
            "is_valid_base32_crockford",
            "is_valid_base36",
            "is_valid_base91",
            "is_valid_uu",
        ):
            # 🔐 形として読めるかだけを true / false で返す。
            # 中身が文字列（UTF-8）として読めるかまでは見ない。
            try:
                if name == "is_valid_base64":
                    self._base64_bytes(text, name, line)
                elif name == "is_valid_hex":
                    self._hex_bytes(text, name, line)
                elif name == "is_valid_base64_url":
                    self._base64_url_bytes(text, name, line)
                elif name == "is_valid_base32":
                    self._base32_bytes(text, name, line)
                elif name == "is_valid_base85":
                    self._base85_bytes(text, name, line)
                elif name == "is_valid_base32_hex":
                    self._base32_hex_bytes(text, name, line)
                elif name == "is_valid_ascii85":
                    self._ascii85_bytes(text, name, line)
                elif name == "is_valid_quoted_printable":
                    self._quoted_printable_bytes(text, name, line)
                elif name == "is_valid_base58":
                    self._base58_bytes(text, name, line)
                elif name == "is_valid_z85":
                    self._z85_bytes(text, name, line)
                elif name == "is_valid_base45":
                    self._base45_bytes(text, name, line)
                elif name == "is_valid_base62":
                    self._base62_bytes(text, name, line)
                elif name == "is_valid_base32_crockford":
                    self._base32_crockford_bytes(text, name, line)
                elif name == "is_valid_base36":
                    self._base36_bytes(text, name, line)
                elif name == "is_valid_base91":
                    self._base91_bytes(text, name, line)
                elif name == "is_valid_uu":
                    self._uu_bytes(text, name, line)
                else:
                    self._url_bytes(text, name, line)
            except AslRuntimeError:
                return False
            return True
        if name == "is_valid_hash":
            # 🔐 ハッシュ値の形だけを見る。方式を書かない場合は
            # 対応する方式のどれかの桁数（56 / 64 / 96 / 128）の
            # 16 進数なら true。方式の書き違いは false ではなく
            # 書き方の誤りとして知らせる。前後の空白は取り除き、
            # 大文字・小文字は区別しない。
            digits_by_algorithm = {
                "md5": 32,
                "sha1": 40,
                "sha224": 56,
                "sha256": 64,
                "sha384": 96,
                "sha512": 128,
                "sha3_224": 56,
                "sha3_256": 64,
                "sha3_384": 96,
                "sha3_512": 128,
                "blake2s": 64,
                "blake2b": 128,
                "sha512_224": 56,
                "sha512_256": 64,
            }
            if len(values) == 2:
                algorithm_name = self._require_string(
                    values[1], line, name
                )
                digits = digits_by_algorithm.get(algorithm_name)
                if digits is None:
                    raise AslRuntimeError(
                        f"line {line}: {name} の方式は "
                        '"md5" / "sha1" / "sha224" / '
                        '"sha256" / "sha384" / "sha512" / '
                        '"sha3_224" / "sha3_256" / "sha3_384" / '
                        '"sha3_512" / "blake2s" / "blake2b" / '
                        '"sha512_224" / "sha512_256" '
                        "のどれかで書いてください"
                    )
                allowed = {digits}
            else:
                allowed = set(digits_by_algorithm.values())
            stripped = text.strip()
            return len(stripped) in allowed and all(
                char in "0123456789abcdefABCDEF"
                for char in stripped
            )
        if name in (
            "ascii85_to_hex",
            "hex_to_ascii85",
            "quoted_printable_to_hex",
            "hex_to_quoted_printable",
        ):
            # 🔐 文字列に戻さず、バイト列のまま形だけ変える。
            if name == "ascii85_to_hex":
                result = self._ascii85_bytes(text, name, line).hex()
            elif name == "hex_to_ascii85":
                result = base64.a85encode(
                    self._hex_bytes(text, name, line)
                ).decode("ascii")
            elif name == "quoted_printable_to_hex":
                result = self._quoted_printable_bytes(
                    text, name, line
                ).hex()
            else:
                result = self._quoted_printable_encode(
                    self._hex_bytes(text, name, line)
                )
            return self._check_encoding_result(result, name, line)
        if name in (
            "base58_to_hex",
            "hex_to_base58",
            "z85_to_hex",
            "hex_to_z85",
        ):
            # 🔐 文字列に戻さず、バイト列のまま形だけ変える。
            if name == "base58_to_hex":
                result = self._base58_bytes(text, name, line).hex()
            elif name == "hex_to_base58":
                result = self._base58_encode(
                    self._hex_bytes(text, name, line), name, line
                )
            elif name == "z85_to_hex":
                result = self._z85_bytes(text, name, line).hex()
            else:
                result = self._z85_encode(
                    self._hex_bytes(text, name, line), name, line
                )
            return self._check_encoding_result(result, name, line)
        if name in (
            "base45_to_hex",
            "hex_to_base45",
            "base62_to_hex",
            "hex_to_base62",
        ):
            # 🔐 文字列に戻さず、バイト列のまま形だけ変える。
            if name == "base45_to_hex":
                result = self._base45_bytes(text, name, line).hex()
            elif name == "hex_to_base45":
                result = self._base45_encode(
                    self._hex_bytes(text, name, line)
                )
            elif name == "base62_to_hex":
                result = self._base62_bytes(text, name, line).hex()
            else:
                result = self._base62_encode(
                    self._hex_bytes(text, name, line), name, line
                )
            return self._check_encoding_result(result, name, line)
        if name in ("base91_to_hex", "hex_to_base91"):
            # 🔐 文字列に戻さず、バイト列のまま形だけ変える。
            if name == "base91_to_hex":
                result = self._base91_bytes(text, name, line).hex()
            else:
                result = self._base91_encode(
                    self._hex_bytes(text, name, line)
                )
            return self._check_encoding_result(result, name, line)
        if name == "encode_base91":
            # 🔐 13 / 14 ビットを 2 文字にする符号化で、
            # Base64 より短くなる。
            result = self._base91_encode(text.encode("utf-8"))
            return self._check_encoding_result(result, name, line)
        if name == "decode_base91":
            return self._decode_bytes(
                self._base91_bytes(text, name, line), name, line
            )
        if name == "encode_uu":
            # 🔐 45 バイトごとに 1 行にし、行頭に長さの文字を
            # 付ける。0 は空白ではなく ` で書く。
            result = self._uu_encode(text.encode("utf-8"))
            return self._check_encoding_result(result, name, line)
        if name == "decode_uu":
            return self._decode_bytes(
                self._uu_bytes(text, name, line), name, line
            )
        if name == "encode_base45":
            # 🔐 2 バイトを 3 文字、余った 1 バイトを 2 文字に
            # する。空白も使う文字の 1 つなので、復号では前後の
            # 空白を取り除かない。
            result = self._base45_encode(text.encode("utf-8"))
            return self._check_encoding_result(result, name, line)
        if name == "decode_base45":
            return self._decode_bytes(
                self._base45_bytes(text, name, line), name, line
            )
        if name == "encode_base62":
            # 🔐 数字・大文字・小文字だけを使う。先頭の 0 バイトは
            # 0 の並びとして残す。
            result = self._base62_encode(
                text.encode("utf-8"), name, line
            )
            return self._check_encoding_result(result, name, line)
        if name == "decode_base62":
            return self._decode_bytes(
                self._base62_bytes(text, name, line), name, line
            )
        if name in (
            "base32_crockford_to_hex",
            "hex_to_base32_crockford",
            "base36_to_hex",
            "hex_to_base36",
        ):
            # 🔐 文字列に戻さず、バイト列のまま形だけ変える。
            if name == "base32_crockford_to_hex":
                result = self._base32_crockford_bytes(
                    text, name, line
                ).hex()
            elif name == "hex_to_base32_crockford":
                result = self._base32_crockford_encode(
                    self._hex_bytes(text, name, line)
                )
            elif name == "base36_to_hex":
                result = self._base36_bytes(text, name, line).hex()
            else:
                result = self._base36_encode(
                    self._hex_bytes(text, name, line), name, line
                )
            return self._check_encoding_result(result, name, line)
        if name == "encode_base32_crockford":
            # 🔐 見間違えやすい文字を除いた 32 文字で、5 ビット
            # ずつ書き、埋めの = は付けない。
            result = self._base32_crockford_encode(
                text.encode("utf-8")
            )
            return self._check_encoding_result(result, name, line)
        if name == "decode_base32_crockford":
            return self._decode_bytes(
                self._base32_crockford_bytes(text, name, line),
                name,
                line,
            )
        if name == "encode_base36":
            # 🔐 数字と小文字だけを使う。先頭の 0 バイトは
            # 0 の並びとして残す。
            result = self._base36_encode(
                text.encode("utf-8"), name, line
            )
            return self._check_encoding_result(result, name, line)
        if name == "decode_base36":
            return self._decode_bytes(
                self._base36_bytes(text, name, line), name, line
            )
        if name == "encode_base58":
            # 🔐 見間違えやすい 0・O・I・l を除いた 58 文字で
            # 書く。先頭の 0 バイトは 1 の並びとして残す。
            result = self._base58_encode(
                text.encode("utf-8"), name, line
            )
            return self._check_encoding_result(result, name, line)
        if name == "decode_base58":
            return self._decode_bytes(
                self._base58_bytes(text, name, line), name, line
            )
        if name == "encode_z85":
            # 🔐 4 バイトを 5 文字にする符号化で、引用符と
            # バックスラッシュを含まない 85 文字を使う。
            result = self._z85_encode(
                text.encode("utf-8"), name, line
            )
            return self._check_encoding_result(result, name, line)
        if name == "decode_z85":
            return self._decode_bytes(
                self._z85_bytes(text, name, line), name, line
            )
        if name == "encode_punycode":
            # 🔐 ASCII の文字はそのまま残し、それ以外を ASCII の
            # 文字と数字で表す。ドメイン名の検証はしない。
            try:
                result = text.encode("punycode").decode("ascii")
            except UnicodeError:
                raise AslRuntimeError(
                    f"line {line}: {name} の文字列は"
                    "Punycode に変換できません"
                ) from None
            return self._check_encoding_result(result, name, line)
        if name == "decode_punycode":
            return self._punycode_text(text, name, line)
        if name == "is_valid_punycode":
            # 🔐 encode_punycode の出力と一致する形だけを真とする。
            try:
                self._punycode_text(text, name, line)
            except AslRuntimeError:
                return False
            return True
        if name == "encode_ascii85":
            # 🔐 4 バイトを 5 文字にする符号化で、Base85 とは
            # 使う文字の範囲が違う（! から u まで）。
            result = base64.a85encode(
                text.encode("utf-8")
            ).decode("ascii")
            return self._check_encoding_result(result, name, line)
        if name == "decode_ascii85":
            return self._decode_bytes(
                self._ascii85_bytes(text, name, line), name, line
            )
        if name in (
            "base32_hex_to_hex",
            "hex_to_base32_hex",
            "base85_to_hex",
            "hex_to_base85",
        ):
            # 🔐 文字列に戻さず、バイト列のまま形だけ変える。
            if name == "base32_hex_to_hex":
                result = self._base32_hex_bytes(
                    text, name, line
                ).hex()
            elif name == "hex_to_base32_hex":
                result = base64.b32hexencode(
                    self._hex_bytes(text, name, line)
                ).decode("ascii")
            elif name == "base85_to_hex":
                result = self._base85_bytes(text, name, line).hex()
            else:
                result = base64.b85encode(
                    self._hex_bytes(text, name, line)
                ).decode("ascii")
            return self._check_encoding_result(result, name, line)
        if name == "encode_quoted_printable":
            # 🔐 メールで使う形。読める ASCII はそのまま残し、
            # それ以外（空白・タブ・改行・= も含む）は =XX に
            # する。行の折り返しは入れない。
            result = self._quoted_printable_encode(
                text.encode("utf-8")
            )
            return self._check_encoding_result(result, name, line)
        if name == "decode_quoted_printable":
            return self._decode_bytes(
                self._quoted_printable_bytes(text, name, line),
                name,
                line,
            )
        if name == "encode_base85":
            # 🔐 4 バイトを 5 文字にする符号化で、Base64 より
            # 短くなる。使う文字は空白を含まない。
            result = base64.b85encode(
                text.encode("utf-8")
            ).decode("ascii")
            return self._check_encoding_result(result, name, line)
        if name == "decode_base85":
            return self._decode_bytes(
                self._base85_bytes(text, name, line), name, line
            )
        if name == "encode_base32_hex":
            # 🔐 Base32 の文字を 0 から 9 と A から V にした形。
            # 並び順が元のバイト列の順とそろう。
            result = base64.b32hexencode(
                text.encode("utf-8")
            ).decode("ascii")
            return self._check_encoding_result(result, name, line)
        if name == "decode_base32_hex":
            return self._decode_bytes(
                self._base32_hex_bytes(text, name, line), name, line
            )
        if name in ("base32_to_hex", "hex_to_base32"):
            # 🔐 文字列に戻さず、バイト列のまま形だけ変える。
            if name == "base32_to_hex":
                result = self._base32_bytes(text, name, line).hex()
            else:
                result = base64.b32encode(
                    self._hex_bytes(text, name, line)
                ).decode("ascii")
            return self._check_encoding_result(result, name, line)
        if name == "encode_base32":
            # 🔐 大文字と数字 2 から 7 で書き、長さを 8 の倍数に
            # そろえる = の埋めを付ける。
            result = base64.b32encode(
                text.encode("utf-8")
            ).decode("ascii")
            return self._check_encoding_result(result, name, line)
        if name == "decode_base32":
            return self._decode_bytes(
                self._base32_bytes(text, name, line), name, line
            )
        if name in (
            "base64_to_base64_url",
            "base64_url_to_base64",
            "hex_to_base64_url",
            "base64_url_to_hex",
        ):
            # 🔐 文字列に戻さず、バイト列のまま形だけ変える。
            if name == "base64_to_base64_url":
                data = self._base64_bytes(text, name, line)
                result = (
                    base64.urlsafe_b64encode(data)
                    .decode("ascii")
                    .rstrip("=")
                )
            elif name == "base64_url_to_base64":
                data = self._base64_url_bytes(text, name, line)
                result = base64.b64encode(data).decode("ascii")
            elif name == "hex_to_base64_url":
                data = self._hex_bytes(text, name, line)
                result = (
                    base64.urlsafe_b64encode(data)
                    .decode("ascii")
                    .rstrip("=")
                )
            else:
                result = self._base64_url_bytes(
                    text, name, line
                ).hex()
            return self._check_encoding_result(result, name, line)
        if name == "encode_url_plus":
            # 🔐 フォーム送信の形。空白は + にし、それ以外は
            # encode_url と同じく %XX にする（+ そのものは %2B）。
            result = quote_plus(text, safe="")
            return self._check_encoding_result(result, name, line)
        if name == "decode_url_plus":
            # 🔐 + を空白に戻してから %XX を読む。%2B は + の
            # まま残るため、encode_url_plus と往復できる。
            return self._decode_bytes(
                self._url_bytes(
                    text.replace("+", " "), name, line
                ),
                name,
                line,
            )
        if name == "encode_base64_url":
            # 🔐 + と / の代わりに - と _ を使い、= の埋めは
            # 付けない。URL の中にそのまま置ける形。
            result = (
                base64.urlsafe_b64encode(text.encode("utf-8"))
                .decode("ascii")
                .rstrip("=")
            )
            return self._check_encoding_result(result, name, line)
        if name == "decode_base64_url":
            return self._decode_bytes(
                self._base64_url_bytes(text, name, line), name, line
            )
        if name == "base64_to_hex":
            # 🔐 文字列に戻さず、バイト列のまま形だけ変える。
            result = self._base64_bytes(text, name, line).hex()
            return self._check_encoding_result(result, name, line)
        if name == "hex_to_base64":
            result = base64.b64encode(
                self._hex_bytes(text, name, line)
            ).decode("ascii")
            return self._check_encoding_result(result, name, line)
        if name == "encode_html":
            # 🔐 < > & と引用符を、HTML の中で文字として
            # 表示される形に変える。
            result = html.escape(text, quote=True)
            return self._check_encoding_result(result, name, line)
        if name == "decode_html":
            return html.unescape(text)
        if name == "encode_base64":
            # 🔐 標準の文字（A-Z a-z 0-9 + /）と = の埋めで書き、
            # 改行は入れない。
            result = base64.b64encode(
                text.encode("utf-8")
            ).decode("ascii")
            return self._check_encoding_result(result, name, line)
        if name == "decode_base64":
            return self._decode_bytes(
                self._base64_bytes(text, name, line), name, line
            )
        if name == "encode_hex":
            # 🔐 UTF-8 のバイトごとに 2 桁の小文字 16 進数にする。
            result = text.encode("utf-8").hex()
            return self._check_encoding_result(result, name, line)
        if name == "decode_hex":
            return self._decode_bytes(
                self._hex_bytes(text, name, line), name, line
            )
        if name == "encode_url":
            # 🔐 予約されていない文字だけそのまま残し、それ以外は
            # UTF-8 のバイトごとに %XX にする。空白は + ではなく
            # %20 にする。
            pieces = []
            for char in text:
                if char in _URL_SAFE:
                    pieces.append(char)
                else:
                    pieces.extend(
                        f"%{byte:02X}"
                        for byte in char.encode("utf-8")
                    )
            return self._check_encoding_result(
                "".join(pieces), name, line
            )
        # 🔐 decode_url は %XX をバイトに戻す。+ は空白ではなく
        # + そのものとして扱う（encode_url が空白を %20 にする
        # ため、往復で意味が変わらない）。
        return self._decode_bytes(
            self._url_bytes(text, name, line), name, line
        )

    @staticmethod
    def _check_encoding_result(
        result: str, name: str, line: int
    ) -> str:
        # 🔐 符号化で長くなった結果も上限までに抑える。
        if len(result) > _ENCODING_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の結果は "
                f"{_ENCODING_LIMIT} 文字までです"
            )
        return result

    @staticmethod
    def _decode_bytes(data: bytes, name: str, line: int) -> str:
        # 🔐 戻したバイト列は UTF-8 の文字列でなければ受け付けない
        # （黙って別の文字に置き換えない）。
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError:
            raise AslRuntimeError(
                f"line {line}: {name} の中身は"
                "文字列（UTF-8）として読めません"
            ) from None

    @staticmethod
    def _checksum_value(data: bytes, kind: str) -> int:
        # 🔐 チェックサムの計算を 1 か所に集める。FNV-1a は
        # 1 バイトごとに排他的論理和と素数との掛け算を繰り返し、
        # djb2 は 33 倍して足す。どちらも決まったビット数に
        # 収めるため、空の文字列では初期値を返す。
        if kind == "crc32":
            return zlib.crc32(data)
        if kind == "adler32":
            return zlib.adler32(data)
        if kind == "djb2":
            value = 5381
            for byte in data:
                value = ((value * 33) + byte) & 0xFFFFFFFF
            return value
        if kind == "sdbm":
            value = 0
            for byte in data:
                value = (byte + value * 65599) & 0xFFFFFFFF
            return value
        if kind in ("fnv1a32", "fnv132"):
            value, prime, mask = 2166136261, 16777619, 0xFFFFFFFF
        else:
            value = 14695981039346656037
            prime = 1099511628211
            mask = 0xFFFFFFFFFFFFFFFF
        for byte in data:
            if kind.startswith("fnv1a"):
                value = ((value ^ byte) * prime) & mask
            else:
                # 🔐 FNV-1 は掛け算が先で、排他的論理和が後。
                value = ((value * prime) & mask) ^ byte
        return value

    @staticmethod
    def _base91_encode(data: bytes) -> str:
        # 🔐 ビット列から 13 ビットを取り出し、値が小さい
        # ときだけ 14 ビットに広げて 2 文字で書く。
        pieces = []
        buffer = 0
        bits = 0
        for byte in data:
            buffer |= byte << bits
            bits += 8
            if bits > 13:
                value = buffer & 8191
                if value > 88:
                    buffer >>= 13
                    bits -= 13
                else:
                    value = buffer & 16383
                    buffer >>= 14
                    bits -= 14
                pieces.append(_BASE91_ALPHABET[value % 91])
                pieces.append(_BASE91_ALPHABET[value // 91])
        if bits:
            pieces.append(_BASE91_ALPHABET[buffer % 91])
            if bits > 7 or buffer > 90:
                pieces.append(_BASE91_ALPHABET[buffer // 91])
        return "".join(pieces)

    @classmethod
    def _base91_bytes(
        cls, text: str, name: str, line: int
    ) -> bytes:
        # 🔐 前後の空白だけ取り除く。使えない文字と、符号化
        # し直した形と一致しないものは受け付けない。
        stripped = text.strip()
        if any(char not in _BASE91_ALPHABET for char in stripped):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base91 の形ではありません"
            )
        data = bytearray()
        buffer = 0
        bits = 0
        pending = -1
        for char in stripped:
            value = _BASE91_ALPHABET.index(char)
            if pending < 0:
                pending = value
                continue
            value = pending + value * 91
            buffer |= value << bits
            bits += 13 if (value & 8191) > 88 else 14
            while bits >= 8:
                data.append(buffer & 0xFF)
                buffer >>= 8
                bits -= 8
            pending = -1
        if pending >= 0:
            data.append((buffer | (pending << bits)) & 0xFF)
        result = bytes(data)
        if cls._base91_encode(result) != stripped:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base91 の形ではありません"
            )
        return result

    @staticmethod
    def _uu_encode(data: bytes) -> str:
        # 🔐 3 バイトを 4 文字にし、45 バイトごとに改行する。
        # 行頭はその行のバイト数で、0 の文字は ` で書く。
        lines = []
        for start in range(0, len(data), 45):
            chunk = data[start : start + 45]
            pieces = [chr(len(chunk) + 32)]
            for index in range(0, len(chunk), 3):
                group = chunk[index : index + 3]
                padded = group + b"\x00" * (3 - len(group))
                values = (
                    padded[0] >> 2,
                    ((padded[0] & 3) << 4) | (padded[1] >> 4),
                    ((padded[1] & 15) << 2) | (padded[2] >> 6),
                    padded[2] & 63,
                )
                pieces.extend(
                    "`" if value == 0 else chr(value + 32)
                    for value in values
                )
            lines.append("".join(pieces))
        return "\n".join(lines)

    @classmethod
    def _uu_bytes(cls, text: str, name: str, line: int) -> bytes:
        # 🔐 行頭の長さと中身が合わない形、45 バイトを超える
        # 行、符号化し直した形と一致しないものは受け付けない。
        # 0 の文字は空白でも ` でも読める。末尾の改行は 1 つ
        # だけ許す。空の文字列は空のバイト列。
        body = text[:-1] if text.endswith("\n") else text
        if not body:
            if text:
                raise AslRuntimeError(
                    f"line {line}: {name} の文字列は"
                    "uuencode の形ではありません"
                )
            return b""
        data = bytearray()
        for row in body.split("\n"):
            if not row or not 33 <= ord(row[0]) <= 77:
                raise AslRuntimeError(
                    f"line {line}: {name} の文字列は"
                    "uuencode の形ではありません"
                )
            length = ord(row[0]) - 32
            encoded = row[1:]
            if len(encoded) != ((length + 2) // 3) * 4 or any(
                not 32 <= ord(char) <= 96 for char in encoded
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} の文字列は"
                    "uuencode の形ではありません"
                )
            values = [
                0 if char in " `" else ord(char) - 32
                for char in encoded
            ]
            decoded = bytearray()
            for index in range(0, len(values), 4):
                first, second, third, fourth = values[
                    index : index + 4
                ]
                decoded.extend(
                    (
                        (first << 2) | (second >> 4),
                        ((second & 15) << 4) | (third >> 2),
                        ((third & 3) << 6) | fourth,
                    )
                )
            data.extend(decoded[:length])
        result = bytes(data)
        if cls._uu_encode(result) != body.replace(" ", "`"):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "uuencode の形ではありません"
            )
        return result

    @staticmethod
    def _base32_crockford_encode(data: bytes) -> str:
        # 🔐 バイト列を 5 ビットずつ切り、32 文字で書く。
        # 末尾に余ったビットは 0 で埋め、= の埋めは付けない。
        pieces = []
        buffer = 0
        bits = 0
        for byte in data:
            buffer = (buffer << 8) | byte
            bits += 8
            while bits >= 5:
                bits -= 5
                pieces.append(
                    _BASE32_CROCKFORD_ALPHABET[
                        (buffer >> bits) & 31
                    ]
                )
            buffer &= (1 << bits) - 1
        if bits:
            pieces.append(
                _BASE32_CROCKFORD_ALPHABET[
                    (buffer << (5 - bits)) & 31
                ]
            )
        return "".join(pieces)

    @staticmethod
    def _base32_crockford_bytes(
        text: str, name: str, line: int
    ) -> bytes:
        # 🔐 前後の空白だけ取り除く。小文字も読め、見間違え
        # やすい I・L は 1、O は 0 として読み、区切りの - は
        # 無視する。バイト列にできない長さ（8 文字の組で
        # 1・3・6 文字余る形）と、末尾の余りビットが 0 で
        # ない形は受け付けない。
        stripped = text.strip().upper().replace("-", "")
        stripped = (
            stripped.replace("I", "1")
            .replace("L", "1")
            .replace("O", "0")
        )
        if len(stripped) % 8 in (1, 3, 6) or any(
            char not in _BASE32_CROCKFORD_ALPHABET
            for char in stripped
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Crockford Base32 の形ではありません"
            )
        data = bytearray()
        buffer = 0
        bits = 0
        for char in stripped:
            buffer = (buffer << 5) | (
                _BASE32_CROCKFORD_ALPHABET.index(char)
            )
            bits += 5
            if bits >= 8:
                bits -= 8
                data.append((buffer >> bits) & 0xFF)
            buffer &= (1 << bits) - 1
        if buffer:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Crockford Base32 の形ではありません"
            )
        return bytes(data)

    @staticmethod
    def _base36_encode(data: bytes, name: str, line: int) -> str:
        # 🔐 全体を 1 つの数として 36 進数に直す。先頭の
        # 0 バイトは数にすると消えるため、0 の並びで残す。
        if len(data) > _BASE58_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の対象は "
                f"{_BASE58_LIMIT} バイトまでです"
            )
        leading = len(data) - len(data.lstrip(b"\x00"))
        number = int.from_bytes(data, "big") if data else 0
        digits = []
        while number:
            number, remainder = divmod(number, 36)
            digits.append(_BASE36_ALPHABET[remainder])
        return "0" * leading + "".join(reversed(digits))

    @staticmethod
    def _base36_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 前後の空白だけ取り除く。大文字・小文字は区別
        # しない。使えない文字と、戻したバイト列が上限を
        # 超える形は受け付けない。先頭の 0 は 0 バイトとして
        # 数える。
        stripped = text.strip().lower()
        if any(char not in _BASE36_ALPHABET for char in stripped):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base36 の形ではありません"
            )
        leading = len(stripped) - len(stripped.lstrip("0"))
        number = 0
        for char in stripped:
            number = number * 36 + _BASE36_ALPHABET.index(char)
            if number.bit_length() > _BASE58_LIMIT * 8:
                raise AslRuntimeError(
                    f"line {line}: {name} の対象は "
                    f"{_BASE58_LIMIT} バイトまでです"
                )
        body = (
            number.to_bytes(
                (number.bit_length() + 7) // 8, "big"
            )
            if number
            else b""
        )
        data = b"\x00" * leading + body
        if len(data) > _BASE58_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の対象は "
                f"{_BASE58_LIMIT} バイトまでです"
            )
        return data

    @staticmethod
    def _base45_encode(data: bytes) -> str:
        # 🔐 2 バイトの組は 3 文字、余った 1 バイトは 2 文字。
        # 下の桁から先に書く決まり（RFC 9285）。
        pieces = []
        for start in range(0, len(data) - 1, 2):
            number = data[start] * 256 + data[start + 1]
            pieces.append(_BASE45_ALPHABET[number % 45])
            pieces.append(_BASE45_ALPHABET[(number // 45) % 45])
            pieces.append(_BASE45_ALPHABET[number // 2025])
        if len(data) % 2:
            number = data[-1]
            pieces.append(_BASE45_ALPHABET[number % 45])
            pieces.append(_BASE45_ALPHABET[number // 45])
        return "".join(pieces)

    @staticmethod
    def _base45_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 空白も使う文字の 1 つなので取り除かない。3 文字の
        # 組は 2 バイト、末尾の 2 文字は 1 バイトに収まる値だけ
        # を受け付け、1 文字だけ余る形は受け付けない。
        if len(text) % 3 == 1 or any(
            char not in _BASE45_ALPHABET for char in text
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base45 の形ではありません"
            )
        data = bytearray()
        position = 0
        while position < len(text):
            group = text[position : position + 3]
            number = sum(
                _BASE45_ALPHABET.index(char) * 45**index
                for index, char in enumerate(group)
            )
            limit = 65535 if len(group) == 3 else 255
            if number > limit:
                raise AslRuntimeError(
                    f"line {line}: {name} の文字列は"
                    "Base45 の形ではありません"
                )
            data.extend(
                number.to_bytes(2 if len(group) == 3 else 1, "big")
            )
            position += 3
        return bytes(data)

    @staticmethod
    def _base62_encode(data: bytes, name: str, line: int) -> str:
        # 🔐 全体を 1 つの数として 62 進数に直す。先頭の
        # 0 バイトは数にすると消えるため、0 の並びで残す。
        if len(data) > _BASE58_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の対象は "
                f"{_BASE58_LIMIT} バイトまでです"
            )
        leading = len(data) - len(data.lstrip(b"\x00"))
        number = int.from_bytes(data, "big") if data else 0
        digits = []
        while number:
            number, remainder = divmod(number, 62)
            digits.append(_BASE62_ALPHABET[remainder])
        return "0" * leading + "".join(reversed(digits))

    @staticmethod
    def _base62_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 前後の空白だけ取り除く。使えない文字と、戻した
        # バイト列が上限を超える形は受け付けない。先頭の 0 は
        # 0 バイトとして数える。
        stripped = text.strip()
        if any(char not in _BASE62_ALPHABET for char in stripped):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base62 の形ではありません"
            )
        leading = len(stripped) - len(stripped.lstrip("0"))
        number = 0
        for char in stripped:
            number = number * 62 + _BASE62_ALPHABET.index(char)
            if number.bit_length() > _BASE58_LIMIT * 8:
                raise AslRuntimeError(
                    f"line {line}: {name} の対象は "
                    f"{_BASE58_LIMIT} バイトまでです"
                )
        body = (
            number.to_bytes(
                (number.bit_length() + 7) // 8, "big"
            )
            if number
            else b""
        )
        data = b"\x00" * leading + body
        if len(data) > _BASE58_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の対象は "
                f"{_BASE58_LIMIT} バイトまでです"
            )
        return data

    @staticmethod
    def _base58_encode(data: bytes, name: str, line: int) -> str:
        # 🔐 全体を 1 つの数として 58 進数に直す。先頭の
        # 0 バイトは数にすると消えるため、1 の並びで残す。
        if len(data) > _BASE58_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の対象は "
                f"{_BASE58_LIMIT} バイトまでです"
            )
        leading = len(data) - len(data.lstrip(b"\x00"))
        number = int.from_bytes(data, "big") if data else 0
        digits = []
        while number:
            number, remainder = divmod(number, 58)
            digits.append(_BASE58_ALPHABET[remainder])
        return "1" * leading + "".join(reversed(digits))

    @staticmethod
    def _base58_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 前後の空白だけ取り除く。使えない文字と、戻した
        # バイト列が上限を超える形は受け付けない。先頭の 1 は
        # 0 バイトとして数えるため、同じバイト列の書き方は
        # 1 つだけになる。
        stripped = text.strip()
        if any(char not in _BASE58_ALPHABET for char in stripped):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base58 の形ではありません"
            )
        leading = len(stripped) - len(stripped.lstrip("1"))
        number = 0
        for char in stripped:
            number = number * 58 + _BASE58_ALPHABET.index(char)
            if number.bit_length() > _BASE58_LIMIT * 8:
                raise AslRuntimeError(
                    f"line {line}: {name} の対象は "
                    f"{_BASE58_LIMIT} バイトまでです"
                )
        body = (
            number.to_bytes(
                (number.bit_length() + 7) // 8, "big"
            )
            if number
            else b""
        )
        data = b"\x00" * leading + body
        if len(data) > _BASE58_LIMIT:
            raise AslRuntimeError(
                f"line {line}: {name} の対象は "
                f"{_BASE58_LIMIT} バイトまでです"
            )
        return data

    @staticmethod
    def _z85_encode(data: bytes, name: str, line: int) -> str:
        # 🔐 4 バイトの組ごとに 85 進数の 5 文字へ直す。
        # 組にできない長さは、埋めを勝手に足さず知らせる。
        if len(data) % 4:
            raise AslRuntimeError(
                f"line {line}: {name} の対象は"
                "4 バイトの倍数で書いてください"
            )
        pieces = []
        for start in range(0, len(data), 4):
            number = int.from_bytes(
                data[start : start + 4], "big"
            )
            digits = [""] * 5
            for position in range(4, -1, -1):
                number, remainder = divmod(number, 85)
                digits[position] = _Z85_ALPHABET[remainder]
            pieces.append("".join(digits))
        return "".join(pieces)

    @staticmethod
    def _z85_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 前後の空白だけ取り除く。長さは 5 の倍数で、
        # 5 文字の値が 4 バイトに収まる形だけを受け付ける。
        stripped = text.strip()
        if len(stripped) % 5 or any(
            char not in _Z85_ALPHABET for char in stripped
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Z85 の形ではありません"
            )
        data = bytearray()
        for start in range(0, len(stripped), 5):
            number = 0
            for char in stripped[start : start + 5]:
                number = number * 85 + _Z85_ALPHABET.index(char)
            if number > 0xFFFFFFFF:
                raise AslRuntimeError(
                    f"line {line}: {name} の文字列は"
                    "Z85 の形ではありません"
                )
            data.extend(number.to_bytes(4, "big"))
        return bytes(data)

    @staticmethod
    def _base64_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 前後の空白だけ取り除き、途中にある空白・使えない
        # 文字・足りない = の埋めは形の誤りとして止める。
        stripped = text.strip()
        try:
            return base64.b64decode(
                stripped.encode("ascii"), validate=True
            )
        except (binascii.Error, UnicodeEncodeError):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base64 の形ではありません"
            ) from None

    @staticmethod
    def _base64_url_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 - と _ を使う形。= の埋めは有っても無くてもよいが、
        # 標準の + と / は受け付けない。
        stripped = text.strip()
        if any(
            char
            not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            "abcdefghijklmnopqrstuvwxyz0123456789-_="
            for char in stripped
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "URL 用 Base64 の形ではありません"
            )
        padded = stripped.rstrip("=")
        if "=" in padded or len(padded) % 4 == 1:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "URL 用 Base64 の形ではありません"
            )
        padded += "=" * (-len(padded) % 4)
        try:
            return base64.urlsafe_b64decode(padded.encode("ascii"))
        except (binascii.Error, UnicodeEncodeError):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "URL 用 Base64 の形ではありません"
            ) from None

    @staticmethod
    def _base32_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 大文字・小文字のどちらでもよい。= の埋めは有っても
        # 無くてもよいが、付ける場合は長さに合った個数だけに
        # 限る。末尾の余りビットが 0 でない形も受け付けない。
        stripped = text.strip().upper()
        core = stripped.rstrip("=")
        padding = len(stripped) - len(core)
        expected = (-len(core)) % 8
        if (
            "=" in core
            or len(core) % 8 in (1, 3, 6)
            or (padding and padding != expected)
            or any(
                char not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
                for char in core
            )
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base32 の形ではありません"
            )
        try:
            data = base64.b32decode(
                (core + "=" * expected).encode("ascii")
            )
        except (binascii.Error, UnicodeEncodeError):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base32 の形ではありません"
            ) from None
        if base64.b32encode(data).decode("ascii").rstrip("=") != core:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base32 の形ではありません"
            )
        return data

    @staticmethod
    def _base85_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 前後の空白だけ取り除く。5 文字で 4 バイトに戻し、
        # 末尾の短い組は 2 文字から 4 文字まで。長さが 5 の
        # 倍数より 1 多い形、使えない文字、値が大きすぎる組、
        # 同じバイト列に複数の書き方がある形は受け付けない。
        stripped = text.strip()
        if len(stripped) % 5 == 1:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base85 の形ではありません"
            )
        try:
            data = base64.b85decode(stripped.encode("ascii"))
        except (ValueError, UnicodeEncodeError):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base85 の形ではありません"
            ) from None
        if base64.b85encode(data).decode("ascii") != stripped:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base85 の形ではありません"
            )
        return data

    @staticmethod
    def _ascii85_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 前後の空白だけ取り除く。文字は ! から u までで、
        # 0 の組を表す z の略記や途中の空白、値が大きすぎる組、
        # 同じバイト列に複数の書き方がある形は受け付けない
        # （encode_ascii85 の出力と一致する形だけ）。
        stripped = text.strip()
        if len(stripped) % 5 == 1 or any(
            not "!" <= char <= "u" for char in stripped
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Ascii85 の形ではありません"
            )
        try:
            data = base64.a85decode(stripped.encode("ascii"))
        except (ValueError, UnicodeEncodeError):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Ascii85 の形ではありません"
            ) from None
        if base64.a85encode(data).decode("ascii") != stripped:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Ascii85 の形ではありません"
            )
        return data

    @staticmethod
    def _quoted_printable_encode(data: bytes) -> str:
        # 🔐 読める ASCII はそのまま残し、空白・タブ・改行・=
        # とそれ以外は =XX にする。行の折り返しは入れない。
        return "".join(
            chr(byte)
            if 33 <= byte <= 126 and byte != 61
            else f"={byte:02X}"
            for byte in data
        )

    @staticmethod
    def _punycode_text(text: str, name: str, line: int) -> str:
        # 🔐 ASCII だけを受け付け、符号化し直して元の形と一致
        # するものだけを返す（同じ文字列に複数の書き方がある形や
        # 区切りの無い形は受け付けない）。前後の空白も文字として
        # 扱うため取り除かない。
        if any(ord(char) > 127 for char in text):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Punycode の形ではありません"
            )
        try:
            decoded = text.encode("ascii").decode("punycode")
            canonical = decoded.encode("punycode").decode("ascii")
        except (UnicodeError, OverflowError):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Punycode の形ではありません"
            ) from None
        if canonical != text:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Punycode の形ではありません"
            )
        return decoded

    @staticmethod
    def _quoted_printable_bytes(
        text: str, name: str, line: int
    ) -> bytes:
        # 🔐 = の後ろには 16 進数 2 桁が必要（小文字も可）。
        # 行末の = による折り返しや、途中の改行は受け付けない。
        # = 以外の文字は ASCII の読める文字（空白・タブ含む）
        # だけに限る。
        data = bytearray()
        position = 0
        while position < len(text):
            char = text[position]
            if char != "=":
                if not (" " <= char <= "~" or char == "\t"):
                    raise AslRuntimeError(
                        f"line {line}: {name} の文字列は"
                        "Quoted-Printable の形ではありません"
                    )
                data.append(ord(char))
                position += 1
                continue
            digits = text[position + 1 : position + 3]
            if len(digits) != 2 or any(
                digit not in "0123456789abcdefABCDEF"
                for digit in digits
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} の = の後ろには"
                    "16 進数を 2 桁書いてください"
                )
            data.append(int(digits, 16))
            position += 3
        return bytes(data)

    @staticmethod
    def _base32_hex_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 文字は 0 から 9 と A から V。大文字・小文字の
        # どちらでもよい。= の埋めは有っても無くてもよいが、
        # 付ける場合は長さに合った個数だけに限る。末尾の
        # 余りビットが 0 でない形も受け付けない。
        stripped = text.strip().upper()
        core = stripped.rstrip("=")
        padding = len(stripped) - len(core)
        expected = (-len(core)) % 8
        if (
            "=" in core
            or len(core) % 8 in (1, 3, 6)
            or (padding and padding != expected)
            or any(
                char not in "0123456789ABCDEFGHIJKLMNOPQRSTUV"
                for char in core
            )
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base32hex の形ではありません"
            )
        try:
            data = base64.b32hexdecode(
                (core + "=" * expected).encode("ascii")
            )
        except (binascii.Error, UnicodeEncodeError):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base32hex の形ではありません"
            ) from None
        if (
            base64.b32hexencode(data).decode("ascii").rstrip("=")
            != core
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "Base32hex の形ではありません"
            )
        return data

    @staticmethod
    def _hex_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 前後の空白だけ取り除く。桁数は偶数で、数字は
        # 大文字・小文字のどちらでもよい。0x の前置きは付けない。
        stripped = text.strip()
        if len(stripped) % 2 or any(
            char not in "0123456789abcdefABCDEF" for char in stripped
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "16 進数の形ではありません"
            )
        try:
            return bytes.fromhex(stripped)
        except ValueError:
            raise AslRuntimeError(
                f"line {line}: {name} の文字列は"
                "16 進数の形ではありません"
            ) from None

    @staticmethod
    def _url_bytes(text: str, name: str, line: int) -> bytes:
        # 🔐 % の後ろには 16 進数 2 桁が必要。それ以外の文字は
        # そのまま UTF-8 のバイトにする。
        data = bytearray()
        position = 0
        while position < len(text):
            char = text[position]
            if char != "%":
                data.extend(char.encode("utf-8"))
                position += 1
                continue
            digits = text[position + 1 : position + 3]
            if len(digits) != 2 or any(
                digit not in "0123456789abcdefABCDEF"
                for digit in digits
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} の % の後ろには"
                    "16 進数を 2 桁書いてください"
                )
            data.append(int(digits, 16))
            position += 3
        return bytes(data)

    # 📌 ファイルの読み書き（Phase 12）と操作の拡充（Phase 25）
    def _file_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📁 相対パスは作業フォルダ基準（import の「取り込む
        # ファイルのフォルダ基準」とは違う。データファイルは
        # 実行する場所から見た場所で扱う）。絶対パスも書ける。
        # 内容は UTF-8 の文字列で、改行変換はしない（バイト列の
        # まま読み書きするので、書いた内容をそのまま読み戻せる）。
        # 📁 パス操作（Phase 34）は文字列だけを扱い、ファイルや
        # フォルダの実在は確かめない。区切りは実行環境の流儀で
        # 読み、結果もその流儀で返す。
        if name == "join_path":
            parts = [
                self._require_path(value, line, name) for value in values
            ]
            for part in parts[1:]:
                if Path(part).is_absolute():
                    raise AslRuntimeError(
                        f"line {line}: {name} の 2 つ目以降のパスは"
                        "絶対パスにできません"
                        "（前の部分が消えてしまうためです）"
                    )
            return str(Path(parts[0], *parts[1:]))
        if name in (
            "path_name",
            "path_folder",
            "path_extension",
            "path_stem",
            "is_absolute_path",
        ):
            target = Path(self._require_path(values[0], line, name))
            if name == "path_name":
                return target.name
            if name == "path_folder":
                # 📁 フォルダ部分が無い相対パスは空の文字列。
                # ルート直下はルートそのものを返す。
                parent = str(target.parent)
                return "" if parent == "." else parent
            if name == "path_extension":
                # 📁 拡張子は点なしで返す。隠しファイルの先頭の
                # 点や末尾の点は拡張子として扱わない。
                return target.suffix.removeprefix(".")
            if name == "path_stem":
                # 📁 末尾の点だけの名前は点を取り除く
                # （"memo." は "memo"）。隠しファイルの先頭の
                # 点は名前の一部として残す。
                if (
                    not target.suffix
                    and target.name.endswith(".")
                    and target.name not in (".", "..")
                ):
                    return target.name[:-1]
                return target.stem
            return target.is_absolute()
        # 📁 パスの形だけを扱う拡充（Phase 40）。実在は確かめず、
        # 区切りは実行環境の流儀で読んで返す。
        if name in ("path_parts", "normalize_path"):
            target_text = self._require_path(values[0], line, name)
            if name == "path_parts":
                return list(Path(target_text).parts)
            return os.path.normpath(target_text)
        if name == "replace_extension":
            return self._replace_extension(values, line)
        if name == "relative_path":
            return self._relative_path(values, line)
        if name in (
            "path_ancestors",
            "path_depth",
            "path_extensions",
            "strip_extensions",
            "is_relative_path",
            "is_hidden_path",
            "has_extension",
            "is_same_path",
            "is_path_inside",
            "common_path",
            "with_path_name",
            "add_path_suffix",
        ):
            return self._path_expansion3(name, values, line)
        # 📁 list_files は引数なしで作業フォルダそのものを指す。
        if name in (
            "absolute_path",
            "split_path",
            "with_path_folder",
            "add_path_prefix",
            "is_path_root",
        ):
            return self._path_expansion4(name, values, line)
        if name in (
            "sanitize_file_name",
            "contract_home_path",
            "lower_path_extension",
            "upper_path_extension",
            "unique_path",
            "is_same_entry",
        ):
            return self._path_expansion6(name, values, line)
        if name in (
            "has_same_extension",
            "has_same_folder",
            "parent_path",
            "insert_path_part",
            "remove_path_part",
            "replace_path_part",
        ):
            return self._path_expansion7(name, values, line)
        if name in (
            "has_same_name",
            "is_path_ancestor",
            "path_part",
            "drop_first_path_part",
            "drop_last_path_part",
            "reverse_path_parts",
            "take_path_parts",
        ):
            return self._path_expansion8(name, values, line)
        if name in (
            "has_same_stem",
            "is_path_descendant",
            "take_last_path_parts",
            "drop_path_parts",
            "drop_last_path_parts",
            "slice_path_parts",
            "move_path_part",
            "swap_path_parts",
        ):
            return self._path_expansion9(name, values, line)
        if name in (
            "is_path_child",
            "is_path_parent",
            "is_same_path_depth",
            "first_path_part",
            "last_path_part",
            "center_path_parts",
            "duplicate_path_part",
            "rotate_path_parts",
            "sort_path_parts",
            "unique_path_parts",
        ):
            return self._path_expansion10(name, values, line)
        if name in ("current_folder", "home_folder"):
            return str(
                Path.cwd() if name == "current_folder" else Path.home()
            )
        if name in (
            "is_valid_file_name",
            "ensure_extension",
            "remove_extension",
            "with_path_stem",
            "expand_home_path",
        ):
            return self._path_expansion5(name, values, line)
        if name in (
            "list_files",
            "list_files_recursive",
            "list_folders",
            "list_regular_files",
            "count_entries",
            "list_hidden_entries",
            "list_symlinks",
            "count_files",
            "count_folders",
            "extension_counts",
            "count_hidden_entries",
            "count_symlinks",
            "total_file_size",
            "list_empty_files",
            "count_empty_files",
            "average_file_size",
            "extension_total_sizes",
            "list_nonempty_files",
            "count_nonempty_files",
            "median_file_size",
            "extension_average_sizes",
        ) and not values:
            path_text = "."
        else:
            path_text = self._require_path(values[0], line, name)
        path = Path(path_text)
        if name in ("file_exists", "folder_exists"):
            # 📁 ファイル（フォルダ）として存在するときだけ true。
            # 反対の種類や壊れたリンクは false（エラーにしない）。
            try:
                return (
                    path.is_file()
                    if name == "file_exists"
                    else path.is_dir()
                )
            except OSError:
                return False
        # 📁 種類を問わない存在確認と種類（Phase 40）。壊れた
        # リンクも「ある」ものとして数え、種類はリンクを先に
        # 見る（削除などリンク自体を対象にする流儀とそろえる）。
        if name == "path_exists":
            try:
                return path.is_symlink() or path.exists()
            except OSError:
                return False
        if name == "path_kind":
            try:
                if path.is_symlink():
                    return "リンク"
                if path.is_file():
                    return "ファイル"
                if path.is_dir():
                    return "フォルダ"
                if path.exists():
                    return "その他"
            except OSError:
                pass
            return "なし"
        if name in ("list_folders", "list_regular_files"):
            return self._list_entries_by_kind(
                name, path, path_text, line
            )
        if name in ("is_readable_path", "is_writable_path"):
            return os.access(
                path,
                os.R_OK if name == "is_readable_path" else os.W_OK,
            )
        if name in ("list_files_with_extension", "count_entries"):
            return self._file_expansion5(name, values, path, path_text, line)
        if name == "is_executable_path":
            return os.access(path, os.X_OK)
        if name == "is_broken_symlink":
            return path.is_symlink() and not path.exists()
        if name in (
            "is_regular_file",
            "is_regular_folder",
            "is_newer_file",
            "is_larger_file",
            "count_hidden_entries",
            "count_symlinks",
            "total_file_size",
        ):
            return self._file_expansion7(
                name, values, path, path_text, line
            )
        if name in (
            "is_older_file",
            "is_smaller_file",
            "list_empty_files",
            "count_empty_files",
            "average_file_size",
            "extension_total_sizes",
        ):
            return self._file_expansion8(
                name, values, path, path_text, line
            )
        if name in (
            "is_same_size_file",
            "is_same_age_file",
            "list_nonempty_files",
            "count_nonempty_files",
            "median_file_size",
        ):
            return self._file_expansion9(
                name, values, path, path_text, line
            )
        if name in (
            "list_larger_files",
            "count_larger_files",
            "extension_average_sizes",
        ):
            return self._file_expansion10(
                name, values, path, path_text, line
            )
        if name in (
            "list_hidden_entries",
            "list_symlinks",
            "count_files",
            "count_folders",
            "extension_counts",
        ):
            return self._file_expansion6(name, path, path_text, line)
        if name in (
            "is_empty_folder",
            "is_empty_file",
            "is_symlink_path",
            "read_link",
            "newest_file",
            "largest_file",
            "oldest_file",
            "smallest_file",
        ):
            return self._file_expansion4(name, path, path_text, line)
        if name == "list_files":
            return self._list_files(path, path_text, line)
        if name == "list_files_recursive":
            return self._list_files_recursive(path, path_text, line)
        if name == "folder_size":
            return self._folder_size(path, path_text, line)
        if name == "touch_file":
            return self._touch_file(path, path_text, line)
        if name == "ensure_folder":
            return self._ensure_folder(path, path_text, line)
        if name == "delete_folder":
            return self._delete_folder(path, path_text, line)
        if name == "file_modified":
            self._require_file(
                path, path_text, line, "更新日時を読めません"
            )
            try:
                moment = datetime.datetime.fromtimestamp(
                    path.stat().st_mtime
                )
            except OSError as error:
                raise AslRuntimeError(
                    f"line {line}: "
                    f"{self._file_error('更新日時を読めません', path_text, error)}"
                ) from None
            # 📁 now と同じ「2026-12-23 13:05:09」の形（ローカル時刻）。
            return moment.strftime("%Y-%m-%d %H:%M:%S")
        if name == "make_folder":
            return self._make_folder(path, path_text, line)
        if name == "delete_file":
            self._require_file(path, path_text, line, "削除できません")
            try:
                path.unlink()
            except OSError as error:
                raise AslRuntimeError(
                    f"line {line}: "
                    f"{self._file_error('削除できません', path_text, error)}"
                ) from None
            return path_text
        if name == "file_size":
            self._require_file(path, path_text, line, "大きさを読めません")
            try:
                return path.stat().st_size
            except OSError as error:
                raise AslRuntimeError(
                    f"line {line}: "
                    f"{self._file_error('大きさを読めません', path_text, error)}"
                ) from None
        if name in ("rename_file", "copy_file"):
            return self._move_or_copy(name, values, path, path_text, line)
        if name in ("read_file", "read_lines"):
            try:
                data = path.read_bytes()
            except OSError as error:
                raise AslRuntimeError(
                    f"line {line}: {self._file_error('読めません', path_text, error)}"
                ) from None
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                raise AslRuntimeError(
                    f"line {line}: ファイルの文字コードが "
                    f"UTF-8 ではありません: {path_text}"
                ) from None
            # 📁 行単位の読み取りは split_lines と同じ分け方。
            # 最後の改行の後ろに空の行は作らず、空のファイルは
            # 0 行、途中の空行は残す。
            if name == "read_lines":
                return self._split_lines(text)
            return text
        if name in ("write_lines", "append_lines", "append_line"):
            return self._write_lines(name, values, path, path_text, line)
        # 📁 書き込み・追記。内容の型を確かめてから開くので、
        # 型の誤りで既存の内容を消すことはない。write_file は
        # 上書き（無ければ作る）、append_file は末尾へ足す
        # （無ければ作る）。親フォルダは作らない。どちらも
        # 書いた文字列をそのまま返す（文でも式でも使える）。
        text = values[1]
        if not isinstance(text, str):
            raise AslRuntimeError(
                f"line {line}: {name} の内容は文字列で書いてください"
                "（text(値) で文字列にできます）"
            )
        try:
            with path.open("ab" if name == "append_file" else "wb") as file:
                file.write(text.encode("utf-8"))
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: {self._file_error('書けません', path_text, error)}"
            ) from None
        return text

    # 📁 行単位の書き込み・追記（Phase 34）。1 行は改行を含まない
    # 文字列で、書くときは各行の後ろに LF を付ける（空のリストは
    # 空のファイル）。内容を確かめてから開くので、形の誤りで
    # 既存の内容を消したり足したりすることはない。追記では、
    # 既存の末尾に改行が無ければ区切りの LF を先に足し、前の
    # 行とくっつかないようにする。戻り値は write_file /
    # append_file と同じく書いた値（行のリストは写し）。
    def _write_lines(
        self,
        name: str,
        values: list[object],
        path: Path,
        path_text: str,
        line: int,
    ) -> object:
        if name == "append_line":
            text = values[1]
            if not isinstance(text, str):
                raise AslRuntimeError(
                    f"line {line}: {name} の行は文字列で書いてください"
                    "（text(値) で文字列にできます）"
                )
            lines = [text]
        else:
            raw = values[1]
            if not isinstance(raw, list):
                raise AslRuntimeError(
                    f"line {line}: {name} の行は文字列のリストで"
                    "書いてください"
                )
            lines = []
            for index, item in enumerate(raw):
                if not isinstance(item, str):
                    raise AslRuntimeError(
                        f"line {line}: {name} の {index + 1} 行目は"
                        "文字列で書いてください"
                        "（text(値) で文字列にできます）"
                    )
                lines.append(item)
        for index, item in enumerate(lines):
            if "\n" in item or "\r" in item:
                where = (
                    "行"
                    if name == "append_line"
                    else f"{index + 1} 行目"
                )
                raise AslRuntimeError(
                    f"line {line}: {name} の{where}に改行は"
                    "入れられません"
                    "（行ごとに分けて渡してください）"
                )
        body = "".join(f"{item}\n" for item in lines).encode("utf-8")
        try:
            if name == "write_lines":
                with path.open("wb") as file:
                    file.write(body)
            else:
                with path.open("a+b") as file:
                    if body:
                        file.seek(0, 2)
                        if file.tell() > 0:
                            file.seek(-1, 2)
                            if file.read(1) not in (b"\n", b"\r"):
                                file.write(b"\n")
                        file.write(body)
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: {self._file_error('書けません', path_text, error)}"
            ) from None
        if name == "append_line":
            return lines[0]
        return list(lines)

    # 📁 フォルダの中身の一覧（Phase 25）。直下の名前だけを
    # 文字コード順に並べて返し、入れ子はたどらない。ファイルも
    # フォルダも含み、隠しファイルも含む。
    def _list_files(
        self, path: Path, path_text: str, line: int
    ) -> list[str]:
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        try:
            return sorted(entry.name for entry in path.iterdir())
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: フォルダの一覧を読めません: "
                f"{path_text} ({error})"
            ) from None

    # 📁 フォルダを 1 つ作る（Phase 25）。親フォルダは作らない
    # （write_file と同じ）。すでにフォルダがあればそのまま
    # 成功として扱い、ファイルがあればエラーで止める。
    def _make_folder(
        self, path: Path, path_text: str, line: int
    ) -> str:
        if path.is_dir():
            return path_text
        if path.is_symlink() or path.exists():
            raise AslRuntimeError(
                f"line {line}: フォルダを作れません"
                f"（同じ名前のファイルがあります）: {path_text}"
            )
        try:
            path.mkdir()
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: "
                f"{self._folder_error(path_text, error)}"
            ) from None
        return path_text

    # 📁 空のファイルを用意する（Phase 40）。無ければ作り、
    # あれば中身を変えずに更新日時だけを今にする。親フォルダは
    # 作らない。フォルダや壊れたリンクはエラーで止める。
    def _touch_file(
        self, path: Path, path_text: str, line: int
    ) -> str:
        if path.is_dir() and not path.is_symlink():
            raise AslRuntimeError(
                f"line {line}: ファイルを用意できません"
                f"（フォルダです）: {path_text}"
            )
        if path.is_symlink() and not path.exists():
            raise AslRuntimeError(
                f"line {line}: ファイルを用意できません"
                f"（リンク先がありません）: {path_text}"
            )
        if path.exists() and not path.is_file():
            raise AslRuntimeError(
                f"line {line}: ファイルを用意できません"
                f"（ファイルではありません）: {path_text}"
            )
        try:
            path.touch(exist_ok=True)
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: "
                f"{self._file_error('用意できません', path_text, error)}"
            ) from None
        return path_text

    # 📁 フォルダを途中の分まで用意する（Phase 40）。すでに
    # フォルダがあればそのまま成功し、途中にファイルがあれば
    # エラーで止める（make_folder の「親は作らない」と役割を分ける）。
    def _ensure_folder(
        self, path: Path, path_text: str, line: int
    ) -> str:
        if path.is_dir():
            return path_text
        if path.is_symlink() or path.exists():
            raise AslRuntimeError(
                f"line {line}: フォルダを作れません"
                f"（同じ名前のファイルがあります）: {path_text}"
            )
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: "
                f"{self._folder_error(path_text, error)}"
            ) from None
        return path_text

    # 📁 空のフォルダだけを削除する（Phase 40）。中身がある
    # フォルダは消さずにエラーで止める（取り返しがつかない
    # ため）。リンクはリンク先を消さないよう対象にしない。
    def _delete_folder(
        self, path: Path, path_text: str, line: int
    ) -> str:
        if path.is_symlink():
            raise AslRuntimeError(
                f"line {line}: フォルダを削除できません"
                f"（リンクです）: {path_text}"
            )
        if not path.exists():
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        if not path.is_dir():
            raise AslRuntimeError(
                f"line {line}: フォルダを削除できません"
                f"（フォルダではありません）: {path_text}"
            )
        try:
            path.rmdir()
        except OSError as error:
            if isinstance(error, OSError) and any(path.iterdir()):
                raise AslRuntimeError(
                    f"line {line}: フォルダを削除できません"
                    f"（中身があります）: {path_text}"
                ) from None
            raise AslRuntimeError(
                f"line {line}: フォルダを削除できません: "
                f"{path_text} ({error})"
            ) from None
        return path_text

    # 📁 入れ子のファイル一覧（Phase 40）。指定フォルダからの
    # 相対パスを文字コード順に並べて返す。隠しファイルも含み、
    # フォルダへのリンクはたどらない（輪にならないため）。
    # リンク自体はファイルとして数える。件数は上限まで。
    def _list_files_recursive(
        self, path: Path, path_text: str, line: int
    ) -> list[str]:
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        found: list[str] = []

        def _fail(error: OSError) -> None:
            raise AslRuntimeError(
                f"line {line}: フォルダの一覧を読めません: "
                f"{path_text} ({error})"
            )

        for folder, subfolders, files in os.walk(
            path, onerror=_fail, followlinks=False
        ):
            subfolders.sort()
            for entry in sorted(files):
                found.append(
                    str(Path(folder, entry).relative_to(path))
                )
                if len(found) > 1000000:
                    raise AslRuntimeError(
                        f"line {line}: list_files_recursive の"
                        "結果が多すぎます（1000000 件まで）"
                    )
        return sorted(found)

    # 📁 フォルダ全体の大きさ（Phase 40）。入れ子のファイルの
    # バイト数の合計で、隠しファイルも含む。リンクはたどらず
    # 数にも入れない（リンク先を二重に数えないため）。
    def _folder_size(
        self, path: Path, path_text: str, line: int
    ) -> int:
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        total = 0

        def _fail(error: OSError) -> None:
            raise AslRuntimeError(
                f"line {line}: フォルダの大きさを読めません: "
                f"{path_text} ({error})"
            )

        for folder, _subfolders, files in os.walk(
            path, onerror=_fail, followlinks=False
        ):
            for entry in files:
                target = Path(folder, entry)
                if target.is_symlink():
                    continue
                try:
                    total += target.stat().st_size
                except OSError as error:
                    _fail(error)
        return total

    # 📁 拡張子の付け替え（Phase 40）。新しい拡張子は点なしでも
    # 点付きでもよく、空の文字列で拡張子を取り除く。実在は
    # 確かめない。隠しファイルの先頭の点は名前の一部として残す。
    def _replace_extension(
        self, values: list[object], line: int
    ) -> str:
        target = Path(
            self._require_path(values[0], line, "replace_extension")
        )
        extension = values[1]
        if not isinstance(extension, str):
            raise AslRuntimeError(
                f"line {line}: replace_extension の拡張子は"
                "文字列で書いてください"
            )
        extension = extension.removeprefix(".")
        if (
            extension != extension.strip()
            or any(mark in extension for mark in './\\\x00')
        ):
            raise AslRuntimeError(
                f"line {line}: replace_extension の拡張子に"
                "区切りや点や空白は入れられません"
            )
        if not target.name or target.name in (".", ".."):
            raise AslRuntimeError(
                f"line {line}: replace_extension のパスには"
                "名前が必要です"
            )
        # 📁 末尾の点だけの名前は path_stem と同じく点を取り除く。
        stem = target.stem
        if (
            not target.suffix
            and target.name.endswith(".")
            and target.name not in (".", "..")
        ):
            stem = target.name[:-1]
        new_name = f"{stem}.{extension}" if extension else stem
        parent = str(target.parent)
        if parent == ".":
            return new_name
        return str(Path(parent, new_name))

    # 📁 基準フォルダからの相対パス（Phase 40）。文字列だけを
    # 扱い実在は確かめない。絶対パス同士・相対パス同士だけを
    # 比べ、同じ場所は "." を返す。
    def _relative_path(
        self, values: list[object], line: int
    ) -> str:
        target_text = self._require_path(
            values[0], line, "relative_path"
        )
        start_text = self._require_path(
            values[1], line, "relative_path"
        )
        if Path(target_text).is_absolute() != Path(
            start_text
        ).is_absolute():
            raise AslRuntimeError(
                f"line {line}: relative_path は絶対パス同士か"
                "相対パス同士で書いてください"
            )
        try:
            return os.path.relpath(target_text, start_text)
        except ValueError:
            raise AslRuntimeError(
                f"line {line}: relative_path の 2 つのパスは"
                "比べられません"
            ) from None


    # 📁 パス文字列の分解・比較・整理（Phase 51）。ファイルや
    # フォルダの実在は確かめず、区切りは実行環境の流儀で読む。
    # 比較では "." や ".." を字面のまま整理してから比べるため、
    # リンク先や大文字・小文字の同一視はしない。
    def _path_expansion3(
        self, name: str, values: list[object], line: int
    ) -> object:
        target_text = self._require_path(values[0], line, name)
        target = Path(target_text)
        normalized = os.path.normpath(target_text)
        normalized_path = Path(normalized)
        if name == "path_ancestors":
            if normalized == ".":
                return []
            return [str(parent) for parent in normalized_path.parents]
        if name == "path_depth":
            if normalized == ".":
                return 0
            return len(
                [
                    part
                    for part in normalized_path.parts
                    if part != normalized_path.anchor
                ]
            )
        if name == "path_extensions":
            return [
                suffix.removeprefix(".")
                for suffix in target.suffixes
            ]
        if name == "strip_extensions":
            if not target.name or target.name in (".", ".."):
                return target_text
            stripped = target
            while stripped.suffix:
                stripped = stripped.with_suffix("")
            if (
                stripped.name.endswith(".")
                and stripped.name not in (".", "..")
            ):
                stripped = stripped.with_name(stripped.name[:-1])
            parent = str(stripped.parent)
            return (
                stripped.name
                if parent == "."
                else str(Path(parent, stripped.name))
            )
        if name == "is_relative_path":
            return not target.is_absolute()
        if name == "is_hidden_path":
            return any(
                part.startswith(".") and part not in (".", "..")
                for part in target.parts
            )
        if name == "has_extension":
            if len(values) == 1:
                return bool(target.suffix)
            extension = values[1]
            if not isinstance(extension, str):
                raise AslRuntimeError(
                    f"line {line}: has_extension の拡張子は"
                    "文字列で書いてください"
                )
            extension = extension.removeprefix(".")
            if (
                not extension
                or extension != extension.strip()
                or any(mark in extension for mark in './\\\x00')
            ):
                raise AslRuntimeError(
                    f"line {line}: has_extension の拡張子に"
                    "区切りや点や空白は入れられません"
                )
            return target.suffix == f".{extension}"
        if name in ("is_same_path", "is_path_inside", "common_path"):
            other_text = self._require_path(values[1], line, name)
            other_normalized = os.path.normpath(other_text)
            if name == "common_path":
                if target.is_absolute() != Path(
                    other_text
                ).is_absolute():
                    raise AslRuntimeError(
                        f"line {line}: common_path は絶対パス同士か"
                        "相対パス同士で書いてください"
                    )
                try:
                    common = os.path.commonpath(
                        [normalized, other_normalized]
                    )
                except ValueError:
                    raise AslRuntimeError(
                        f"line {line}: common_path の 2 つのパスは"
                        "比べられません"
                    ) from None
                return common or "."
            if target.is_absolute() != Path(other_text).is_absolute():
                return False
            if name == "is_same_path":
                return normalized == other_normalized
            if normalized == other_normalized:
                return False
            try:
                common = os.path.commonpath(
                    [normalized, other_normalized]
                )
            except ValueError:
                return False
            if other_normalized == ".":
                return not normalized.startswith(".." + os.sep) and (
                    normalized != ".."
                )
            return common == other_normalized
        if name == "with_path_name":
            new_name = values[1]
            if not isinstance(new_name, str):
                raise AslRuntimeError(
                    f"line {line}: with_path_name の名前は"
                    "文字列で書いてください"
                )
            if (
                not new_name.strip()
                or new_name in (".", "..")
                or any(mark in new_name for mark in '/\\\x00')
            ):
                raise AslRuntimeError(
                    f"line {line}: with_path_name の名前に"
                    "区切りは入れられません"
                )
            if not target.name or target.name in (".", ".."):
                raise AslRuntimeError(
                    f"line {line}: with_path_name のパスには"
                    "名前が必要です"
                )
            parent = str(target.parent)
            return (
                new_name
                if parent == "."
                else str(Path(parent, new_name))
            )
        # 📁 add_path_suffix は最後の拡張子の前に付け足す。
        suffix_text = values[1]
        if not isinstance(suffix_text, str):
            raise AslRuntimeError(
                f"line {line}: add_path_suffix の付け足す部分は"
                "文字列で書いてください"
            )
        if not suffix_text or any(
            mark in suffix_text for mark in '/\\\x00'
        ):
            raise AslRuntimeError(
                f"line {line}: add_path_suffix の付け足す部分に"
                "区切りは入れられません"
            )
        if not target.name or target.name in (".", ".."):
            raise AslRuntimeError(
                f"line {line}: add_path_suffix のパスには"
                "名前が必要です"
            )
        stem = target.stem
        extension = target.suffix
        if (
            not extension
            and target.name.endswith(".")
            and target.name not in (".", "..")
        ):
            stem = target.name[:-1]
        new_name = f"{stem}{suffix_text}{extension}"
        parent = str(target.parent)
        return (
            new_name
            if parent == "."
            else str(Path(parent, new_name))
        )


    # 📁 パス文字列の絶対化・分解・付け替え（Phase 62）。
    # 実在は確かめず、リンク先の解決もしない。absolute_path は
    # 作業フォルダを基準に "." や ".." を字面のまま整理する。
    def _path_expansion4(
        self, name: str, values: list[object], line: int
    ) -> object:
        target_text = self._require_path(values[0], line, name)
        target = Path(target_text)
        if name == "absolute_path":
            return os.path.abspath(target_text)
        if name == "split_path":
            parent = str(target.parent)
            return ["" if parent == "." else parent, target.name]
        if name == "is_path_root":
            normalized = os.path.normpath(target_text)
            return bool(target.anchor) and normalized == target.anchor
        if not target.name or target.name in (".", ".."):
            raise AslRuntimeError(
                f"line {line}: {name} のパスには名前が必要です"
            )
        if name == "with_path_folder":
            folder_text = self._require_path(values[1], line, name)
            if os.path.normpath(folder_text) == ".":
                return target.name
            return str(Path(folder_text, target.name))
        # 📁 add_path_prefix は名前の先頭へ付け足す。隠し
        # ファイルの先頭の点は名前の一部として残す。
        prefix_text = values[1]
        if not isinstance(prefix_text, str):
            raise AslRuntimeError(
                f"line {line}: add_path_prefix の付け足す部分は"
                "文字列で書いてください"
            )
        if not prefix_text or any(
            mark in prefix_text for mark in '/\\\x00'
        ):
            raise AslRuntimeError(
                f"line {line}: add_path_prefix の付け足す部分に"
                "区切りは入れられません"
            )
        parent = str(target.parent)
        new_name = f"{prefix_text}{target.name}"
        return (
            new_name
            if parent == "."
            else str(Path(parent, new_name))
        )

    # 📁 種類別の一覧（Phase 62）。直下の名前だけを文字コード順に
    # 返し、リンクはどちらの一覧にも入れない（種類はリンクとして
    # 分ける path_kind の流儀とそろえる）。
    def _list_entries_by_kind(
        self, name: str, path: Path, path_text: str, line: int
    ) -> list[str]:
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        try:
            entries = list(path.iterdir())
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: フォルダの一覧を読めません: "
                f"{path_text} ({error})"
            ) from None
        if name == "list_folders":
            return sorted(
                entry.name
                for entry in entries
                if entry.is_dir() and not entry.is_symlink()
            )
        return sorted(
            entry.name
            for entry in entries
            if entry.is_file() and not entry.is_symlink()
        )

    # 📁 空・リンクの判定と選択（Phase 62）。判定は無いものや
    # 種類の違うものを false とし、エラーにしない。read_link は
    # リンクでなければエラーで止める。newest_file / largest_file は
    # 直下の通常ファイルだけを見て、無ければ none、同点は名前の
    # 小さい方を選ぶ。
    def _file_expansion4(
        self, name: str, path: Path, path_text: str, line: int
    ) -> object:
        if name == "is_symlink_path":
            return path.is_symlink()
        if name == "is_empty_file":
            try:
                return (
                    path.is_file()
                    and not path.is_symlink()
                    and path.stat().st_size == 0
                )
            except OSError:
                return False
        if name == "is_empty_folder":
            if not path.is_dir() or path.is_symlink():
                return False
            try:
                return not any(path.iterdir())
            except OSError:
                return False
        if name == "read_link":
            if not path.is_symlink():
                if path.exists():
                    raise AslRuntimeError(
                        f"line {line}: リンク先を読めません"
                        f"（リンクではありません）: {path_text}"
                    )
                raise AslRuntimeError(
                    f"line {line}: ファイルが見つかりません: {path_text}"
                )
            try:
                return os.readlink(path)
            except OSError as error:
                raise AslRuntimeError(
                    f"line {line}: リンク先を読めません: "
                    f"{path_text} ({error})"
                ) from None
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        try:
            entries = [
                entry
                for entry in path.iterdir()
                if entry.is_file() and not entry.is_symlink()
            ]
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: フォルダの一覧を読めません: "
                f"{path_text} ({error})"
            ) from None
        if not entries:
            return None
        try:
            if name in ("newest_file", "oldest_file"):
                pick = max if name == "newest_file" else min
                best = pick(entry.stat().st_mtime for entry in entries)
                return min(
                    entry.name
                    for entry in entries
                    if entry.stat().st_mtime == best
                )
            pick_size = max if name == "largest_file" else min
            best_size = pick_size(
                entry.stat().st_size for entry in entries
            )
            return min(
                entry.name
                for entry in entries
                if entry.stat().st_size == best_size
            )
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: ファイルの情報を読めません: "
                f"{path_text} ({error})"
            ) from None


    # 📁 拡張子の形の確認（Phase 73）。点付きでもよく、区切りや
    # 点や空白や空の拡張子は受け付けない（has_extension と
    # 同じ決まり）。点なしの拡張子を返す。
    @staticmethod
    def _require_extension(
        value: object, line: int, name: str
    ) -> str:
        if not isinstance(value, str):
            raise AslRuntimeError(
                f"line {line}: {name} の拡張子は"
                "文字列で書いてください"
            )
        extension = value.removeprefix(".")
        if (
            not extension
            or extension != extension.strip()
            or any(mark in extension for mark in './\\\x00')
        ):
            raise AslRuntimeError(
                f"line {line}: {name} の拡張子に"
                "区切りや点や空白は入れられません"
            )
        return extension

    # 📁 名前の検証とパス文字列の変換（Phase 73）。実在は
    # 確かめない。is_valid_file_name は区切りを含まない 1 つの
    # 名前として使えるかで、使えない文字・末尾の点や空白・
    # 予約名は false、文字列でない引数はエラーにする。
    # expand_home_path は先頭の "~" だけをホームフォルダへ
    # 広げ、"~名前" の形は受け付けない。
    def _path_expansion5(
        self, name: str, values: list[object], line: int
    ) -> object:
        if name == "is_valid_file_name":
            value = values[0]
            if not isinstance(value, str):
                raise AslRuntimeError(
                    f"line {line}: is_valid_file_name の名前は"
                    "文字列で書いてください"
                )
            if (
                not value.strip()
                or value in (".", "..")
                or value != value.strip()
                or value.endswith(".")
                or any(
                    mark in value for mark in '/\\<>:"|?*\x00'
                )
                or any(ord(mark) < 32 for mark in value)
            ):
                return False
            stem = value.split(".", 1)[0].upper()
            reserved = {"CON", "PRN", "AUX", "NUL"} | {
                f"{prefix}{number}"
                for prefix in ("COM", "LPT")
                for number in range(1, 10)
            }
            return stem not in reserved
        target_text = self._require_path(values[0], line, name)
        target = Path(target_text)
        if name == "expand_home_path":
            if target_text == "~":
                return str(Path.home())
            if target_text.startswith("~" + os.sep):
                return str(Path(Path.home(), target_text[2:]))
            if target_text.startswith("~"):
                raise AslRuntimeError(
                    f"line {line}: expand_home_path は先頭の"
                    "「~」だけを広げられます"
                    "（「~名前」の形は書けません）"
                )
            return target_text
        if not target.name or target.name in (".", ".."):
            raise AslRuntimeError(
                f"line {line}: {name} のパスには名前が必要です"
            )
        parent = str(target.parent)
        if name == "ensure_extension":
            extension = self._require_extension(values[1], line, name)
            if target.suffix == f".{extension}":
                return target_text
            base = target_text
            if target.name.endswith("."):
                base = target_text[:-1]
            return f"{base}.{extension}"
        if name == "remove_extension":
            stem = target.stem
            if (
                not target.suffix
                and target.name.endswith(".")
                and target.name not in (".", "..")
            ):
                stem = target.name[:-1]
            return (
                stem
                if parent == "."
                else str(Path(parent, stem))
            )
        # 📁 with_path_stem は拡張子を保ったまま名前の本体だけを
        # 付け替える。末尾の点だけの名前は点を残す。
        stem_text = values[1]
        if not isinstance(stem_text, str):
            raise AslRuntimeError(
                f"line {line}: with_path_stem の名前は"
                "文字列で書いてください"
            )
        if (
            not stem_text.strip()
            or stem_text in (".", "..")
            or stem_text != stem_text.strip()
            or stem_text.endswith(".")
            or any(mark in stem_text for mark in '/\\\x00')
        ):
            raise AslRuntimeError(
                f"line {line}: with_path_stem の名前に"
                "区切りは入れられません"
            )
        suffix = target.suffix
        if (
            not suffix
            and target.name.endswith(".")
            and target.name not in (".", "..")
        ):
            suffix = "."
        new_name = f"{stem_text}{suffix}"
        return (
            new_name
            if parent == "."
            else str(Path(parent, new_name))
        )

    # 📁 拡張子別の一覧と直下の件数（Phase 73）。一覧は直下の
    # 通常ファイルだけを文字コード順に返し、リンクは入れない
    # （list_regular_files と同じ流儀）。拡張子の大文字・
    # 小文字は区別する。count_entries はリンクや隠しものも
    # 含めた直下の全部を数える。
    def _file_expansion5(
        self,
        name: str,
        values: list[object],
        path: Path,
        path_text: str,
        line: int,
    ) -> object:
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        try:
            entries = list(path.iterdir())
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: フォルダの一覧を読めません: "
                f"{path_text} ({error})"
            ) from None
        if name == "count_entries":
            return len(entries)
        extension = self._require_extension(values[1], line, name)
        return sorted(
            entry.name
            for entry in entries
            if entry.is_file()
            and not entry.is_symlink()
            and entry.suffix == f".{extension}"
        )

    # 📁 名前の安全化とパス文字列の変換（Phase 84）。
    # sanitize_file_name は使えない文字を "_" に置き換え、
    # 前後の空白と末尾の点を取り除く。空や "." / ".." は
    # "_"、予約名は本体の末尾に "_" を付ける。contract_home_path は
    # ホームフォルダ自身とその中だけを "~" の形に短くし、
    # 相対パスとホームの外はそのまま返す（リンク先は解決
    # しない）。拡張子の大小変換は最後の拡張子だけを変える。
    # unique_path は実在（壊れたリンクを含む）と重ならない
    # 名前を "-1"、"-2" の順に探す。is_same_entry はリンク先
    # までたどって同じ実体かで、無いものや壊れたリンクは
    # false にする。
    def _path_expansion6(
        self, name: str, values: list[object], line: int
    ) -> object:
        if name == "sanitize_file_name":
            value = values[0]
            if not isinstance(value, str):
                raise AslRuntimeError(
                    f"line {line}: sanitize_file_name の名前は"
                    "文字列で書いてください"
                )
            cleaned = "".join(
                "_"
                if mark in '/\\<>:"|?*' or ord(mark) < 32
                else mark
                for mark in value
            ).strip()
            cleaned = cleaned.rstrip(". ").strip()
            if cleaned in ("", ".", ".."):
                return "_"
            stem = cleaned.split(".", 1)[0].upper()
            reserved = {"CON", "PRN", "AUX", "NUL"} | {
                f"{prefix}{number}"
                for prefix in ("COM", "LPT")
                for number in range(1, 10)
            }
            if stem in reserved:
                head, dot, rest = cleaned.partition(".")
                cleaned = f"{head}_{dot}{rest}"
            return cleaned
        target_text = self._require_path(values[0], line, name)
        target = Path(target_text)
        if name == "is_same_entry":
            other_text = self._require_path(values[1], line, name)
            try:
                return os.path.samefile(target, Path(other_text))
            except OSError:
                return False
        if name == "contract_home_path":
            if not target.is_absolute():
                return target_text
            normalized = Path(os.path.normpath(target_text))
            home = Path(os.path.normpath(str(Path.home())))
            if normalized == home:
                return "~"
            try:
                relative = normalized.relative_to(home)
            except ValueError:
                return target_text
            return str(Path("~", relative))
        if not target.name or target.name in (".", ".."):
            raise AslRuntimeError(
                f"line {line}: {name} のパスには名前が必要です"
            )
        parent = str(target.parent)
        if name in ("lower_path_extension", "upper_path_extension"):
            if not target.suffix:
                return target_text
            suffix = (
                target.suffix.lower()
                if name == "lower_path_extension"
                else target.suffix.upper()
            )
            new_name = f"{target.stem}{suffix}"
            return (
                new_name
                if parent == "."
                else str(Path(parent, new_name))
            )
        # 📁 unique_path は重ならない名前を探すだけで、作らない。
        if not target.is_symlink() and not target.exists():
            return target_text
        stem = target.stem
        suffix = target.suffix
        if (
            not suffix
            and target.name.endswith(".")
            and target.name not in (".", "..")
        ):
            stem = target.name[:-1]
            suffix = "."
        number = 1
        while True:
            candidate_name = f"{stem}-{number}{suffix}"
            candidate = (
                Path(candidate_name)
                if parent == "."
                else Path(parent, candidate_name)
            )
            if not candidate.is_symlink() and not candidate.exists():
                return str(candidate)
            number += 1

    # 📁 隠しものとリンクの一覧、種類別・拡張子別の件数
    # （Phase 84）。直下だけを見て、名前は文字コード順に返す。
    # count_files / count_folders / extension_counts はリンクを
    # 数えず、通常ファイル・フォルダだけを対象にする。
    # extension_counts のキーは点なしの拡張子で、大文字・
    # 小文字は区別し、拡張子が無いものは空の文字列に数える。
    def _file_expansion6(
        self, name: str, path: Path, path_text: str, line: int
    ) -> object:
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        try:
            entries = list(path.iterdir())
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: フォルダの一覧を読めません: "
                f"{path_text} ({error})"
            ) from None
        if name == "list_hidden_entries":
            return sorted(
                entry.name
                for entry in entries
                if entry.name.startswith(".")
            )
        if name == "list_symlinks":
            return sorted(
                entry.name for entry in entries if entry.is_symlink()
            )
        if name == "count_files":
            return sum(
                1
                for entry in entries
                if entry.is_file() and not entry.is_symlink()
            )
        if name == "count_folders":
            return sum(
                1
                for entry in entries
                if entry.is_dir() and not entry.is_symlink()
            )
        counts: dict[str, int] = {}
        for entry in entries:
            if entry.is_file() and not entry.is_symlink():
                extension = entry.suffix.removeprefix(".")
                counts[extension] = counts.get(extension, 0) + 1
        return {key: counts[key] for key in sorted(counts)}

    # 📁 拡張子・置き場所の一致と部分の編集（Phase 95）。
    # 実在は確かめず、"." や ".." を字面のまま整理してから
    # 比べる・編集する（リンク先や大文字・小文字の同一視は
    # しない）。部分の位置はルートを除く 0 始まりで、差し込む
    # 部分は区切りを含まない 1 つの名前だけを受け付ける。
    # parent_path は整理後の親で、名前だけのパスや "." は
    # "."、ルートはルートそのものを返す。
    def _path_expansion7(
        self, name: str, values: list[object], line: int
    ) -> object:
        target_text = self._require_path(values[0], line, name)
        target = Path(target_text)
        normalized = os.path.normpath(target_text)
        normalized_path = Path(normalized)
        if name in ("has_same_extension", "has_same_folder"):
            other_text = self._require_path(values[1], line, name)
            other = Path(other_text)
            if name == "has_same_extension":
                return target.suffix == other.suffix
            if target.is_absolute() != other.is_absolute():
                return False
            other_normalized = Path(os.path.normpath(other_text))
            return str(normalized_path.parent) == str(
                other_normalized.parent
            )
        if name == "parent_path":
            if normalized == ".":
                return "."
            return str(normalized_path.parent)
        parts = [
            part
            for part in normalized_path.parts
            if part != normalized_path.anchor
        ]
        if normalized == ".":
            parts = []
        position = self._require_integer(
            values[1], line, name, "位置"
        )
        limit = len(parts) if name == "insert_path_part" else len(parts) - 1
        if position < 0 or position > limit:
            if limit < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} のパスには"
                    "取り除ける部分がありません"
                )
            raise AslRuntimeError(
                f"line {line}: {name} の位置が範囲外です"
                f"（0 から {limit} までです）"
            )
        if name == "remove_path_part":
            del parts[position]
        else:
            part = values[2]
            if not isinstance(part, str):
                raise AslRuntimeError(
                    f"line {line}: {name} の部分は"
                    "文字列で書いてください"
                )
            if (
                not part.strip()
                or part in (".", "..")
                or part != part.strip()
                or any(mark in part for mark in '/\\\x00')
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} の部分に"
                    "区切りは入れられません"
                )
            if name == "insert_path_part":
                parts.insert(position, part)
            else:
                parts[position] = part
        if normalized_path.anchor:
            return str(Path(normalized_path.anchor, *parts))
        return str(Path(*parts)) if parts else "."

    # 📁 通常のファイル・フォルダの判定、ファイル同士の比較、
    # 隠しものとリンクの件数、直下の大きさの合計（Phase 95）。
    # is_regular_file / is_regular_folder はリンクを数えず、
    # 無いものや種類の違うものは false にする。比較はリンク先
    # のファイル同士で比べ、無いものやフォルダはエラーにする。
    # total_file_size は直下の通常ファイルだけの合計で、隠し
    # ファイルも含み、リンクと入れ子は数えない。
    def _file_expansion7(
        self,
        name: str,
        values: list[object],
        path: Path,
        path_text: str,
        line: int,
    ) -> object:
        if name == "is_regular_file":
            try:
                return path.is_file() and not path.is_symlink()
            except OSError:
                return False
        if name == "is_regular_folder":
            try:
                return path.is_dir() and not path.is_symlink()
            except OSError:
                return False
        if name in ("is_newer_file", "is_larger_file"):
            other_text = self._require_path(values[1], line, name)
            other = Path(other_text)
            for target, target_text in (
                (path, path_text),
                (other, other_text),
            ):
                if target.is_dir():
                    raise AslRuntimeError(
                        f"line {line}: ファイルではありません"
                        f"（フォルダです）: {target_text}"
                    )
                if not target.is_file():
                    raise AslRuntimeError(
                        f"line {line}: ファイルが見つかりません: "
                        f"{target_text}"
                    )
            try:
                if name == "is_newer_file":
                    return path.stat().st_mtime > other.stat().st_mtime
                return path.stat().st_size > other.stat().st_size
            except OSError as error:
                raise AslRuntimeError(
                    f"line {line}: ファイルの情報を読めません: "
                    f"{path_text} ({error})"
                ) from None
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        try:
            entries = list(path.iterdir())
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: フォルダの一覧を読めません: "
                f"{path_text} ({error})"
            ) from None
        if name == "count_hidden_entries":
            return sum(
                1 for entry in entries if entry.name.startswith(".")
            )
        if name == "count_symlinks":
            return sum(1 for entry in entries if entry.is_symlink())
        total = 0
        try:
            for entry in entries:
                if entry.is_file() and not entry.is_symlink():
                    total += entry.stat().st_size
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: ファイルの情報を読めません: "
                f"{path_text} ({error})"
            ) from None
        return total

    # 📁 名前の一致・祖先関係と部分の取り出し・編集（Phase 106）。
    # 実在は確かめず、"." や ".." を字面のまま整理してから
    # 比べる・編集する（リンク先や大文字・小文字の同一視は
    # しない）。部分の位置はルートを除く 0 始まり。祖先関係は
    # 自分自身を含まず、絶対パスと相対パスは祖先にならない。
    def _path_expansion8(
        self, name: str, values: list[object], line: int
    ) -> object:
        target_text = self._require_path(values[0], line, name)
        normalized = os.path.normpath(target_text)
        normalized_path = Path(normalized)
        parts = [
            part
            for part in normalized_path.parts
            if part != normalized_path.anchor
        ]
        if normalized == ".":
            parts = []

        def rebuild(new_parts: list[str]) -> str:
            if normalized_path.anchor:
                return str(Path(normalized_path.anchor, *new_parts))
            return str(Path(*new_parts)) if new_parts else "."

        if name in ("has_same_name", "is_path_ancestor"):
            other_text = self._require_path(values[1], line, name)
            other_normalized = os.path.normpath(other_text)
            other_path = Path(other_normalized)
            if name == "has_same_name":
                return normalized_path.name == other_path.name
            if normalized_path.is_absolute() != other_path.is_absolute():
                return False
            if normalized_path.anchor != other_path.anchor:
                return False
            other_parts = [
                part
                for part in other_path.parts
                if part != other_path.anchor
            ]
            if other_normalized == ".":
                other_parts = []
            return (
                len(parts) < len(other_parts)
                and other_parts[: len(parts)] == parts
            )
        if name == "reverse_path_parts":
            return rebuild(list(reversed(parts)))
        if name in ("drop_first_path_part", "drop_last_path_part"):
            if not parts:
                raise AslRuntimeError(
                    f"line {line}: {name} のパスには"
                    "取り除ける部分がありません"
                )
            return rebuild(
                parts[1:] if name == "drop_first_path_part" else parts[:-1]
            )
        if name == "path_part":
            position = self._require_integer(
                values[1], line, name, "位置"
            )
            if position < 0 or position >= len(parts):
                if not parts:
                    raise AslRuntimeError(
                        f"line {line}: {name} のパスには"
                        "取り出せる部分がありません"
                    )
                raise AslRuntimeError(
                    f"line {line}: {name} の位置が範囲外です"
                    f"（0 から {len(parts) - 1} までです）"
                )
            return parts[position]
        count = self._require_integer(values[1], line, name, "個数")
        if count < 0 or count > len(parts):
            raise AslRuntimeError(
                f"line {line}: {name} の個数が範囲外です"
                f"（0 から {len(parts)} までです）"
            )
        return rebuild(parts[:count])

    # 📁 古い・小さいファイルかの比較、空ファイルの一覧と件数、
    # 直下の大きさの平均と拡張子別の合計（Phase 106）。比較は
    # リンク先のファイル同士で比べ、無いものやフォルダは
    # エラーにする。集計は直下の通常ファイルだけが対象で、
    # 隠しファイルも含み、リンクと入れ子は数えない。
    def _file_expansion8(
        self,
        name: str,
        values: list[object],
        path: Path,
        path_text: str,
        line: int,
    ) -> object:
        if name in ("is_older_file", "is_smaller_file"):
            other_text = self._require_path(values[1], line, name)
            other = Path(other_text)
            for target, target_text in (
                (path, path_text),
                (other, other_text),
            ):
                if target.is_dir():
                    raise AslRuntimeError(
                        f"line {line}: ファイルではありません"
                        f"（フォルダです）: {target_text}"
                    )
                if not target.is_file():
                    raise AslRuntimeError(
                        f"line {line}: ファイルが見つかりません: "
                        f"{target_text}"
                    )
            try:
                if name == "is_older_file":
                    return path.stat().st_mtime < other.stat().st_mtime
                return path.stat().st_size < other.stat().st_size
            except OSError as error:
                raise AslRuntimeError(
                    f"line {line}: ファイルの情報を読めません: "
                    f"{path_text} ({error})"
                ) from None
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        try:
            entries = list(path.iterdir())
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: フォルダの一覧を読めません: "
                f"{path_text} ({error})"
            ) from None
        try:
            files = [
                (entry, entry.stat().st_size)
                for entry in entries
                if entry.is_file() and not entry.is_symlink()
            ]
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: ファイルの情報を読めません: "
                f"{path_text} ({error})"
            ) from None
        if name == "list_empty_files":
            return sorted(
                entry.name for entry, size in files if size == 0
            )
        if name == "count_empty_files":
            return sum(1 for _entry, size in files if size == 0)
        if name == "average_file_size":
            if not files:
                return 0
            return sum(size for _entry, size in files) / len(files)
        totals: dict[str, int] = {}
        for entry, size in files:
            extension = entry.suffix.removeprefix(".")
            totals[extension] = totals.get(extension, 0) + size
        return {key: totals[key] for key in sorted(totals)}

    # 📁 名前の芯の一致・子孫関係と部分の抽出・編集（Phase 117）。
    # 実在は確かめず、"." や ".." を字面のまま整理してから
    # 比べる・編集する（リンク先や大文字・小文字の同一視は
    # しない）。部分の位置はルートを除く 0 始まり。子孫関係は
    # 自分自身を含まず、絶対パスと相対パスは子孫にならない。
    def _path_expansion9(
        self, name: str, values: list[object], line: int
    ) -> object:
        target_text = self._require_path(values[0], line, name)
        normalized = os.path.normpath(target_text)
        normalized_path = Path(normalized)
        parts = [
            part
            for part in normalized_path.parts
            if part != normalized_path.anchor
        ]
        if normalized == ".":
            parts = []

        def rebuild(new_parts: list[str]) -> str:
            if normalized_path.anchor:
                return str(Path(normalized_path.anchor, *new_parts))
            return str(Path(*new_parts)) if new_parts else "."

        if name in ("has_same_stem", "is_path_descendant"):
            other_text = self._require_path(values[1], line, name)
            other_normalized = os.path.normpath(other_text)
            other_path = Path(other_normalized)
            if name == "has_same_stem":

                def stem_of(path: Path) -> str:
                    if not path.name:
                        return ""
                    if (
                        not path.suffix
                        and path.name.endswith(".")
                        and path.name not in (".", "..")
                    ):
                        return path.name[:-1]
                    return path.stem

                return stem_of(normalized_path) == stem_of(other_path)
            if normalized_path.is_absolute() != other_path.is_absolute():
                return False
            if normalized_path.anchor != other_path.anchor:
                return False
            other_parts = [
                part
                for part in other_path.parts
                if part != other_path.anchor
            ]
            if other_normalized == ".":
                other_parts = []
            return (
                len(other_parts) < len(parts)
                and parts[: len(other_parts)] == other_parts
            )
        if name in (
            "take_last_path_parts",
            "drop_path_parts",
            "drop_last_path_parts",
        ):
            count = self._require_integer(values[1], line, name, "個数")
            if count < 0 or count > len(parts):
                raise AslRuntimeError(
                    f"line {line}: {name} の個数が範囲外です"
                    f"（0 から {len(parts)} までです）"
                )
            if name == "take_last_path_parts":
                return rebuild(parts[len(parts) - count :])
            if name == "drop_path_parts":
                return rebuild(parts[count:])
            return rebuild(parts[: len(parts) - count])
        if name == "slice_path_parts":
            start = self._require_integer(
                values[1], line, name, "開始位置"
            )
            end = self._require_integer(values[2], line, name, "終了位置")
            if start < 0 or end < start or end > len(parts):
                raise AslRuntimeError(
                    f"line {line}: {name} の位置が範囲外です"
                    f"（0 から {len(parts)} までで、開始位置は"
                    "終了位置以下です）"
                )
            return rebuild(parts[start:end])
        positions = [
            self._require_integer(values[1], line, name, "位置"),
            self._require_integer(values[2], line, name, "位置"),
        ]
        for position in positions:
            if position < 0 or position >= len(parts):
                if not parts:
                    raise AslRuntimeError(
                        f"line {line}: {name} のパスには"
                        "取り出せる部分がありません"
                    )
                raise AslRuntimeError(
                    f"line {line}: {name} の位置が範囲外です"
                    f"（0 から {len(parts) - 1} までです）"
                )
        moved = list(parts)
        if name == "move_path_part":
            # 📁 移動先は移した後の位置（move_element と同じ流儀）。
            part = moved.pop(positions[0])
            moved.insert(positions[1], part)
        else:
            moved[positions[0]], moved[positions[1]] = (
                moved[positions[1]],
                moved[positions[0]],
            )
        return rebuild(moved)

    # 📁 大きさと更新日時の一致の比較、空でないファイルの一覧と
    # 件数、直下の大きさの中央値（Phase 117）。比較はリンク先の
    # ファイル同士で比べ、無いものやフォルダはエラーにする。
    # 集計は直下の通常ファイルだけが対象で、隠しファイルも含み、
    # リンクと入れ子は数えない。中央値は偶数個なら真ん中の
    # 2 つの平均で、ファイルが無ければ 0。
    def _file_expansion9(
        self,
        name: str,
        values: list[object],
        path: Path,
        path_text: str,
        line: int,
    ) -> object:
        if name in ("is_same_size_file", "is_same_age_file"):
            other_text = self._require_path(values[1], line, name)
            other = Path(other_text)
            for target, target_text in (
                (path, path_text),
                (other, other_text),
            ):
                if target.is_dir():
                    raise AslRuntimeError(
                        f"line {line}: ファイルではありません"
                        f"（フォルダです）: {target_text}"
                    )
                if not target.is_file():
                    raise AslRuntimeError(
                        f"line {line}: ファイルが見つかりません: "
                        f"{target_text}"
                    )
            try:
                if name == "is_same_size_file":
                    return path.stat().st_size == other.stat().st_size
                return path.stat().st_mtime == other.stat().st_mtime
            except OSError as error:
                raise AslRuntimeError(
                    f"line {line}: ファイルの情報を読めません: "
                    f"{path_text} ({error})"
                ) from None
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        try:
            entries = list(path.iterdir())
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: フォルダの一覧を読めません: "
                f"{path_text} ({error})"
            ) from None
        try:
            files = [
                (entry, entry.stat().st_size)
                for entry in entries
                if entry.is_file() and not entry.is_symlink()
            ]
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: ファイルの情報を読めません: "
                f"{path_text} ({error})"
            ) from None
        if name == "list_nonempty_files":
            return sorted(
                entry.name for entry, size in files if size > 0
            )
        if name == "count_nonempty_files":
            return sum(1 for _entry, size in files if size > 0)
        if not files:
            return 0
        sizes = sorted(size for _entry, size in files)
        middle = len(sizes) // 2
        if len(sizes) % 2:
            return sizes[middle]
        return (sizes[middle - 1] + sizes[middle]) / 2

    # 📁 直下の子・直接の親・深さの一致の判定と、部分の抽出・
    # 複製・回転・並び替え・重複取り除き（Phase 128）。実在は
    # 確かめず、"." や ".." を字面のまま整理してから比べる・
    # 編集する（大文字・小文字は区別する）。部分はルートを
    # 除いたもので、絶対パスと相対パスは子・親にならない。
    def _path_expansion10(
        self, name: str, values: list[object], line: int
    ) -> object:
        def split_parts(text: str) -> tuple[str, list[str]]:
            normalized = os.path.normpath(text)
            normalized_path = Path(normalized)
            parts = [
                part
                for part in normalized_path.parts
                if part != normalized_path.anchor
            ]
            if normalized == ".":
                parts = []
            return normalized_path.anchor, parts

        target_text = self._require_path(values[0], line, name)
        anchor, parts = split_parts(target_text)

        def rebuild(new_parts: list[str]) -> str:
            if anchor:
                return str(Path(anchor, *new_parts))
            return str(Path(*new_parts)) if new_parts else "."

        if name in (
            "is_path_child",
            "is_path_parent",
            "is_same_path_depth",
        ):
            other_text = self._require_path(values[1], line, name)
            other_anchor, other_parts = split_parts(other_text)
            if name == "is_same_path_depth":
                return len(parts) == len(other_parts)
            if bool(anchor) != bool(other_anchor):
                return False
            if anchor != other_anchor:
                return False
            if name == "is_path_child":
                return (
                    len(parts) == len(other_parts) + 1
                    and parts[:-1] == other_parts
                )
            return (
                len(other_parts) == len(parts) + 1
                and other_parts[:-1] == parts
            )
        if name in (
            "first_path_part",
            "last_path_part",
            "center_path_parts",
        ):
            if not parts:
                raise AslRuntimeError(
                    f"line {line}: {name} のパスには"
                    "取り出せる部分がありません"
                )
            if name == "first_path_part":
                return parts[0]
            if name == "last_path_part":
                return parts[-1]
            middle = len(parts) // 2
            if len(parts) % 2:
                return [parts[middle]]
            return [parts[middle - 1], parts[middle]]
        if name == "duplicate_path_part":
            position = self._require_integer(
                values[1], line, name, "位置"
            )
            if position < 0 or position >= len(parts):
                if not parts:
                    raise AslRuntimeError(
                        f"line {line}: {name} のパスには"
                        "取り出せる部分がありません"
                    )
                raise AslRuntimeError(
                    f"line {line}: {name} の位置が範囲外です"
                    f"（0 から {len(parts) - 1} までです）"
                )
            duplicated = list(parts)
            duplicated.insert(position + 1, parts[position])
            return rebuild(duplicated)
        if name == "rotate_path_parts":
            shift = self._require_integer(
                values[1], line, name, "ずらす数"
            )
            if not parts:
                return rebuild(parts)
            offset = shift % len(parts)
            return rebuild(parts[offset:] + parts[:offset])
        if name == "sort_path_parts":
            return rebuild(sorted(parts))
        seen: set[str] = set()
        unique: list[str] = []
        for part in parts:
            if part not in seen:
                seen.add(part)
                unique.append(part)
        return rebuild(unique)

    # 📁 指定より大きいファイルの一覧と件数、拡張子別の平均の
    # 大きさ（Phase 128）。直下の通常ファイルだけが対象で、
    # 隠しファイルも含み、リンクと入れ子は数えない。同じ
    # 大きさのファイルは「より大きい」に含めない。拡張子が
    # 無いファイルは空の文字列のキーにまとめる。
    def _file_expansion10(
        self,
        name: str,
        values: list[object],
        path: Path,
        path_text: str,
        line: int,
    ) -> object:
        threshold = 0
        if name in ("list_larger_files", "count_larger_files"):
            threshold = self._require_integer(
                values[1], line, name, "大きさ"
            )
            if threshold < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の大きさが範囲外です"
                    "（0 以上です）"
                )
        if not path.is_dir():
            if path.is_symlink() or path.exists():
                raise AslRuntimeError(
                    f"line {line}: フォルダではありません: {path_text}"
                )
            raise AslRuntimeError(
                f"line {line}: フォルダが見つかりません: {path_text}"
            )
        try:
            entries = list(path.iterdir())
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: フォルダの一覧を読めません: "
                f"{path_text} ({error})"
            ) from None
        try:
            files = [
                (entry, entry.stat().st_size)
                for entry in entries
                if entry.is_file() and not entry.is_symlink()
            ]
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: ファイルの情報を読めません: "
                f"{path_text} ({error})"
            ) from None
        if name == "list_larger_files":
            return sorted(
                entry.name for entry, size in files if size > threshold
            )
        if name == "count_larger_files":
            return sum(1 for _entry, size in files if size > threshold)
        totals: dict[str, int] = {}
        counts: dict[str, int] = {}
        for entry, size in files:
            extension = entry.suffix.removeprefix(".")
            totals[extension] = totals.get(extension, 0) + size
            counts[extension] = counts.get(extension, 0) + 1
        return {
            key: totals[key] / counts[key] for key in sorted(totals)
        }

    # 📁 名前変更と複写（Phase 25）。移動先・複写先にすでに
    # 何かあれば上書きせずエラーで止める（取り返しがつかない
    # ため）。フォルダは対象にしない。
    def _move_or_copy(
        self,
        name: str,
        values: list[object],
        path: Path,
        path_text: str,
        line: int,
    ) -> str:
        action = "名前を変更できません" if name == "rename_file" else "複写できません"
        dest_text = self._require_path(values[1], line, name)
        dest = Path(dest_text)
        self._require_file(path, path_text, line, action)
        if dest.is_symlink() or dest.exists():
            raise AslRuntimeError(
                f"line {line}: ファイル{action}"
                f"（移動先にすでにあります）: {dest_text}"
            )
        try:
            if name == "rename_file":
                path.rename(dest)
            else:
                # 📁 "xb" で開くので、確認の後で作られたファイルも
                # 上書きしない。内容はバイト列のまま写す。
                data = path.read_bytes()
                with dest.open("xb") as file:
                    file.write(data)
        except OSError as error:
            raise AslRuntimeError(
                f"line {line}: {self._file_error(action, dest_text, error)}"
            ) from None
        return dest_text

    # 📁 削除・名前変更・複写・大きさの対象がファイルか確かめる
    # （Phase 25）。無い対象とフォルダはエラーで止める。
    # リンクはリンク自体を対象にする（削除・名前変更では
    # リンク先を消したり動かしたりしない）。
    @staticmethod
    def _require_file(
        path: Path, path_text: str, line: int, action: str
    ) -> None:
        if path.is_symlink() or path.is_file():
            return
        if path.is_dir():
            raise AslRuntimeError(
                f"line {line}: ファイル{action}"
                f"（フォルダです）: {path_text}"
            )
        if path.exists():
            raise AslRuntimeError(
                f"line {line}: ファイル{action}"
                f"（ファイルではありません）: {path_text}"
            )
        raise AslRuntimeError(
            f"line {line}: ファイルが見つかりません: {path_text}"
        )

    @staticmethod
    def _folder_error(path_text: str, error: OSError) -> str:
        # 📁 フォルダ作成の失敗を理由が分かる日本語にする。
        if isinstance(error, FileNotFoundError):
            return f"フォルダを作れません（親フォルダがありません）: {path_text}"
        if isinstance(error, NotADirectoryError):
            return f"フォルダを作れません（途中のフォルダがありません）: {path_text}"
        if isinstance(error, PermissionError):
            return f"フォルダを作れません（権限がありません）: {path_text}"
        if isinstance(error, FileExistsError):
            return f"フォルダを作れません（すでにあります）: {path_text}"
        return f"フォルダを作れません: {path_text} ({error})"

    @staticmethod
    def _require_path(value: object, line: int, name: str) -> str:
        if not isinstance(value, str):
            raise AslRuntimeError(
                f"line {line}: {name} のパスは文字列で書いてください"
            )
        if not value.strip():
            raise AslRuntimeError(
                f"line {line}: {name} のパスは空にできません"
            )
        if "\x00" in value:
            raise AslRuntimeError(
                f"line {line}: {name} のパスに使えない文字が"
                "含まれています"
            )
        return value

    @staticmethod
    def _file_error(action: str, path_text: str, error: OSError) -> str:
        # 📁 よくある失敗は理由が分かる日本語にし、それ以外は
        # OS の説明を添える。パスは書かれた形のまま示す。
        if isinstance(error, FileNotFoundError):
            return f"ファイルが見つかりません: {path_text}"
        if isinstance(error, IsADirectoryError):
            return f"ファイル{action}（ディレクトリです）: {path_text}"
        if isinstance(error, NotADirectoryError):
            return (
                f"ファイル{action}"
                f"（途中のフォルダがありません）: {path_text}"
            )
        if isinstance(error, PermissionError):
            return f"ファイル{action}（権限がありません）: {path_text}"
        if isinstance(error, FileExistsError):
            return f"ファイル{action}（移動先にすでにあります）: {path_text}"
        return f"ファイル{action}: {path_text} ({error})"

    def _date_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 📅 日付・時刻は文字列で表す。日付は "2026-12-23"、日時は
        # "2026-12-23 13:05:09"。today / now はローカル時刻を返し、
        # 取得先（clock）は評価器へ差し込めるのでテストで固定できる。
        if name == "today":
            return self._current_moment().date().isoformat()
        if name == "now":
            return self._format_moment(self._current_moment())
        if name in ("date", "datetime"):
            labels = ("年", "月", "日", "時", "分", "秒")
            parts = [
                self._require_integer(value, line, name, label)
                for value, label in zip(values, labels, strict=False)
            ]
            moment = self._make_moment(parts, line, name)
            if name == "date":
                return moment.date().isoformat()
            return self._format_moment(moment)
        if name in (
            "year",
            "month",
            "day",
            "hour",
            "minute",
            "second",
            "weekday",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            if name == "weekday":
                return _WEEKDAY_NAMES[moment.weekday()]
            return getattr(moment, name)
        if name in ("add_months", "add_years"):
            moment, has_time = self._parse_moment(values[0], line, name)
            amount = self._require_integer(
                values[1], line, name, "足す数"
            )
            months = amount if name == "add_months" else amount * 12
            shifted = self._shift_months(moment, months)
            if shifted is None:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                )
            # 📅 日付だけの入力は日付のまま、日時入力は日時で返す。
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name in (
            "add_days",
            "add_weeks",
            "add_hours",
            "add_minutes",
            "add_seconds",
        ):
            moment, has_time = self._parse_moment(values[0], line, name)
            amount = self._require_integer(
                values[1], line, name, "足す数"
            )
            unit = name.removeprefix("add_")
            try:
                shifted = moment + datetime.timedelta(**{unit: amount})
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                ) from None
            # 📅 日付だけの入力へ日を足したら日付のまま返し、時刻を
            # 足したときや日時入力のときは日時で返す。
            if has_time or unit not in ("days", "weeks"):
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name in ("months_between", "years_between"):
            start, _ = self._parse_moment(values[0], line, name)
            end, _ = self._parse_moment(values[1], line, name)
            # 📅 日付部分だけを見て、まるごとの月・年の数を数える
            # （時刻は見ない。days_between と同じ流儀）。
            months = self._complete_months(
                start.date(), end.date()
            )
            if name == "months_between":
                return months
            # 📅 年は月を 12 で割って切り捨てる（負の向きも同じ）。
            return months // 12 if months >= 0 else -(-months // 12)
        if name in (
            "weekday_number",
            "is_weekend",
            "is_leap_year",
            "days_in_month",
            "start_of_month",
            "end_of_month",
        ):
            moment, has_time = self._parse_moment(values[0], line, name)
            if name == "weekday_number":
                # 📅 月曜を 1、日曜を 7 とする（ISO の曜日番号）。
                return moment.isoweekday()
            if name == "is_weekend":
                return moment.weekday() >= 5
            if name == "is_leap_year":
                return self._is_leap_year(moment.year)
            if name == "days_in_month":
                return self._days_in_month(moment.year, moment.month)
            if name == "start_of_month":
                shifted = moment.replace(day=1)
            else:
                shifted = moment.replace(
                    day=self._days_in_month(moment.year, moment.month)
                )
            # 📅 日付だけの入力は日付のまま、日時入力は時刻を
            # 保ったまま日時で返す。
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name in (
            "weekday_short",
            "is_weekday",
            "day_of_year",
            "week_of_year",
            "quarter",
            "date_text",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            if name == "weekday_short":
                # 📅 曜日を 1 文字で返す（月・火・…・日）。
                return _WEEKDAY_NAMES[moment.weekday()][0]
            if name == "is_weekday":
                # 📅 平日は月曜から金曜（is_weekend の反対）。
                return moment.weekday() < 5
            if name == "day_of_year":
                # 📅 年の初めから数えた通日（1 月 1 日が 1）。
                return moment.timetuple().tm_yday
            if name == "week_of_year":
                # 📅 ISO 週番号（月曜始まり）。年初・年末は
                # 前年・翌年の週に属することがある。
                return moment.isocalendar()[1]
            if name == "quarter":
                # 📅 四半期（1〜3 月が 1、10〜12 月が 4）。
                return (moment.month - 1) // 3 + 1
            # 📅 date_text は日本語の日付表記（時刻は見ない）。
            return (
                f"{moment.year}年{moment.month}月{moment.day}日"
                f"（{_WEEKDAY_NAMES[moment.weekday()]}）"
            )
        if name in (
            "start_of_week",
            "end_of_week",
            "start_of_year",
            "end_of_year",
        ):
            moment, has_time = self._parse_moment(values[0], line, name)
            if name in ("start_of_week", "end_of_week"):
                # 📅 週は月曜始まり・日曜終わり
                # （weekday_number と同じ流儀）。
                offset = moment.weekday()
                if name == "end_of_week":
                    offset -= 6
                try:
                    shifted = moment - datetime.timedelta(days=offset)
                except OverflowError:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果が日付の範囲を"
                        "超えました"
                    ) from None
            elif name == "start_of_year":
                shifted = moment.replace(month=1, day=1)
            else:
                shifted = moment.replace(month=12, day=31)
            # 📅 日付だけの入力は日付のまま、日時入力は時刻を
            # 保ったまま日時で返す。
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name in (
            "minutes_between",
            "hours_between",
            "weeks_between",
            "business_days_between",
        ):
            start, _ = self._parse_moment(values[0], line, name)
            end, _ = self._parse_moment(values[1], line, name)
            if name == "weeks_between":
                # 📅 日付部分だけの差を週に直す（時刻は見ない。
                # まるごとでない週は 0 の側へ切り捨てる）。
                days = (end.date() - start.date()).days
                weeks = abs(days) // 7
                return -weeks if days < 0 else weeks
            if name == "business_days_between":
                return self._business_days_between(
                    start.date(), end.date()
                )
            # 📅 分・時間は秒の差からまるごとの数を数える
            # （0 の側へ切り捨てる。日付だけの入力は 0 時）。
            difference = end - start
            seconds = difference.days * 86400 + difference.seconds
            unit = 60 if name == "minutes_between" else 3600
            whole = abs(seconds) // unit
            return -whole if seconds < 0 else whole
        if name == "add_business_days":
            moment, has_time = self._parse_moment(values[0], line, name)
            amount = self._require_integer(
                values[1], line, name, "足す数"
            )
            shifted = self._shift_business_days(moment, amount)
            if shifted is None:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                )
            # 📅 日付だけの入力は日付のまま、日時入力は時刻を
            # 保ったまま日時で返す。
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name == "duration_text":
            seconds = self._require_integer(
                values[0], line, name, "秒数"
            )
            return self._duration_text(seconds)
        if name in ("is_valid_date", "is_valid_datetime"):
            # 📅 形として読めるかだけを返す（is_valid_json と同じ
            # 流儀で、文字列でない引数はエラー）。日付だけの形と
            # 時刻つきの形は区別する。前後の空白は許す。
            text = self._require_string(values[0], line, name)
            matched = _DATE_TEXT.fullmatch(text.strip())
            if matched is None:
                return False
            if (matched.groups()[3] is not None) != (
                name == "is_valid_datetime"
            ):
                return False
            try:
                self._parse_moment(text, line, name)
            except AslRuntimeError:
                return False
            return True
        if name in ("is_before", "is_after", "is_same_day"):
            first, _ = self._parse_moment(values[0], line, name)
            second, _ = self._parse_moment(values[1], line, name)
            if name == "is_same_day":
                # 📅 同じ日かどうかは日付部分だけを見る。
                return first.date() == second.date()
            # 📅 前後は時刻まで比べる（日付だけの入力は 0 時。
            # 同じ時刻は前でも後でもない）。
            if name == "is_before":
                return first < second
            return first > second
        if name in ("is_between_dates", "clamp_date"):
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            lower, lower_has_time = self._parse_moment(
                values[1], line, name
            )
            upper, upper_has_time = self._parse_moment(
                values[2], line, name
            )
            if lower > upper:
                raise AslRuntimeError(
                    f"line {line}: {name} の下限は上限以下で"
                    "書いてください"
                )
            if name == "is_between_dates":
                # 📅 両端を含む（数値の between と同じ流儀）。
                return lower <= moment <= upper
            # 📅 範囲への寄せは、選ばれた側の形のまま返す
            # （数値の clamp が下限・上限そのものを返すのと
            # 同じ流儀。時刻つきの下限へ寄せたら時刻も残る）。
            if moment < lower:
                chosen, chosen_has_time = lower, lower_has_time
            elif moment > upper:
                chosen, chosen_has_time = upper, upper_has_time
            else:
                chosen, chosen_has_time = moment, has_time
            if chosen_has_time:
                return self._format_moment(chosen)
            return chosen.date().isoformat()
        if name == "date_range":
            start, _ = self._parse_moment(values[0], line, name)
            end, _ = self._parse_moment(values[1], line, name)
            # 📅 日付部分だけを見て、両端を含む日付の並びを返す
            # （時刻は見ない）。開始が終了より後なら空のリスト。
            count = (end.date() - start.date()).days + 1
            if count <= 0:
                return []
            if count > _LIST_RESULT_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: date_range の結果は "
                    f"{_LIST_RESULT_LIMIT} 個までです"
                )
            first_day = start.date()
            return [
                (
                    first_day + datetime.timedelta(days=offset)
                ).isoformat()
                for offset in range(count)
            ]
        if name == "nth_weekday_of_month":
            year = self._require_integer(values[0], line, name, "年")
            month = self._require_integer(
                values[1], line, name, "月"
            )
            weekday = self._require_integer(
                values[2], line, name, "曜日番号"
            )
            nth = self._require_integer(
                values[3], line, name, "何番目か"
            )
            if not 1 <= weekday <= 7:
                raise AslRuntimeError(
                    f"line {line}: nth_weekday_of_month の曜日番号は"
                    "月曜が 1、日曜が 7 の範囲で書いてください"
                )
            if nth == 0 or not -5 <= nth <= 5:
                raise AslRuntimeError(
                    f"line {line}: nth_weekday_of_month の何番目かは"
                    "1 から 5、または末尾から数える -1 から -5 で"
                    "書いてください"
                )
            # 📅 年・月の範囲は date と同じ決まりで確かめる。
            first = self._make_moment(
                [year, month, 1], line, name
            ).date()
            month_days = self._days_in_month(year, month)
            matches = [
                day
                for day in range(1, month_days + 1)
                if first.replace(day=day).isoweekday() == weekday
            ]
            index = nth - 1 if nth > 0 else len(matches) + nth
            if not 0 <= index < len(matches):
                raise AslRuntimeError(
                    f"line {line}: nth_weekday_of_month のその曜日は"
                    "その月にありません"
                )
            return first.replace(day=matches[index]).isoformat()
        if name in ("start_of_quarter", "end_of_quarter"):
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            # 📅 四半期は 1〜3 月・4〜6 月・7〜9 月・10〜12 月
            # （quarter と同じ流儀）。
            first_month = (moment.month - 1) // 3 * 3 + 1
            if name == "start_of_quarter":
                shifted = moment.replace(month=first_month, day=1)
            else:
                last_month = first_month + 2
                shifted = moment.replace(
                    month=last_month,
                    day=self._days_in_month(moment.year, last_month),
                )
            # 📅 日付だけの入力は日付のまま、日時入力は時刻を
            # 保ったまま日時で返す。
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name == "age_on":
            birth, _ = self._parse_moment(values[0], line, name)
            on, _ = self._parse_moment(values[1], line, name)
            # 📅 満年齢は日付部分だけを見る（時刻は見ない）。
            # 2 月 29 日生まれは、うるう年でない年は 3 月 1 日に
            # 年を取るものとして数える。
            if on.date() < birth.date():
                raise AslRuntimeError(
                    f"line {line}: age_on の対象日は誕生日以降で"
                    "書いてください"
                )
            age = on.year - birth.year
            if (on.month, on.day) < (birth.month, birth.day):
                age -= 1
            return age
        if name == "month_calendar":
            year = self._require_integer(values[0], line, name, "年")
            month = self._require_integer(
                values[1], line, name, "月"
            )
            # 📅 年・月の範囲は date と同じ決まりで確かめる。
            first = self._make_moment(
                [year, month, 1], line, name
            ).date()
            # 📅 週は月曜始まり・日曜終わり（weekday_number と
            # 同じ流儀）。月の外の日は 0 で埋める。
            cells = [0] * first.weekday() + list(
                range(1, self._days_in_month(year, month) + 1)
            )
            while len(cells) % 7:
                cells.append(0)
            return [
                cells[index : index + 7]
                for index in range(0, len(cells), 7)
            ]
        if name == "days_in_year":
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 うるう年は 366 日、それ以外は 365 日。
            return 366 if self._is_leap_year(moment.year) else 365
        if name in ("next_weekday", "prev_weekday"):
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            weekday = self._require_integer(
                values[1], line, name, "曜日番号"
            )
            if not 1 <= weekday <= 7:
                raise AslRuntimeError(
                    f"line {line}: {name} の曜日番号は"
                    "月曜が 1、日曜が 7 の範囲で書いてください"
                )
            # 📅 その日自身は含めない（同じ曜日なら 7 日先・
            # 7 日前）。日付だけの入力は日付のまま、日時入力は
            # 時刻を保ったまま日時で返す。
            if name == "next_weekday":
                offset = (weekday - moment.isoweekday()) % 7 or 7
            else:
                offset = -((moment.isoweekday() - weekday) % 7 or 7)
            try:
                shifted = moment + datetime.timedelta(days=offset)
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                ) from None
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name in ("fiscal_year", "fiscal_quarter"):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 年度は 4 月始まり・翌年 3 月終わり。年度の
            # 四半期は 4〜6 月が 1、1〜3 月が 4。
            if name == "fiscal_year":
                return (
                    moment.year
                    if moment.month >= 4
                    else moment.year - 1
                )
            return (moment.month - 4) % 12 // 3 + 1
        if name == "japanese_era":
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 元号は改元の日から切り替える。1 年目は元年と
            # 書く。明治より前は知らせて止める。
            day = moment.date()
            for era, start in (
                ("令和", datetime.date(2019, 5, 1)),
                ("平成", datetime.date(1989, 1, 8)),
                ("昭和", datetime.date(1926, 12, 25)),
                ("大正", datetime.date(1912, 7, 30)),
                ("明治", datetime.date(1868, 9, 8)),
            ):
                if day >= start:
                    era_year = day.year - start.year + 1
                    label = "元" if era_year == 1 else str(era_year)
                    return f"{era}{label}年"
            raise AslRuntimeError(
                f"line {line}: japanese_era は明治"
                "（1868-09-08）以降の日付で書いてください"
            )
        if name == "eto":
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 干支は年の初めで切り替える（立春は見ない）。
            index = (moment.year - 4) % 60
            return (
                "甲乙丙丁戊己庚辛壬癸"[index % 10]
                + "子丑寅卯辰巳午未申酉戌亥"[index % 12]
            )
        if name == "zodiac_sign":
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 星座は月日の境目で切り替える（一般的な区切り）。
            bounds = (
                (1, 20, "水瓶座"),
                (2, 19, "魚座"),
                (3, 21, "牡羊座"),
                (4, 20, "牡牛座"),
                (5, 21, "双子座"),
                (6, 22, "蟹座"),
                (7, 23, "獅子座"),
                (8, 23, "乙女座"),
                (9, 23, "天秤座"),
                (10, 24, "蠍座"),
                (11, 23, "射手座"),
                (12, 22, "山羊座"),
            )
            sign = "山羊座"
            for month, day, label in bounds:
                if (moment.month, moment.day) >= (month, day):
                    sign = label
            return sign
        if name == "season":
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 季節は月で分ける（3〜5 月が春、12〜2 月が冬）。
            return ("冬", "春", "夏", "秋")[
                moment.month % 12 // 3
            ]
        if name == "relative_day_text":
            moment, _ = self._parse_moment(values[0], line, name)
            base, _ = self._parse_moment(values[1], line, name)
            # 📅 基準日からの日付部分の差で言い分ける
            # （時刻は見ない）。
            difference = (moment.date() - base.date()).days
            labels = {
                -2: "一昨日",
                -1: "昨日",
                0: "今日",
                1: "明日",
                2: "明後日",
            }
            if difference in labels:
                return labels[difference]
            if difference > 0:
                return f"{difference}日後"
            return f"{-difference}日前"
        if name == "overlap_days":
            moments = [
                self._parse_moment(value, line, name)[0].date()
                for value in values
            ]
            first_start, first_end, second_start, second_end = (
                moments
            )
            if first_start > first_end or second_start > second_end:
                raise AslRuntimeError(
                    f"line {line}: overlap_days の開始は終了以下で"
                    "書いてください"
                )
            # 📅 両端を含む期間同士の重なりを日数で返す
            # （時刻は見ない。重ならなければ 0）。
            overlap_start = max(first_start, second_start)
            overlap_end = min(first_end, second_end)
            if overlap_start > overlap_end:
                return 0
            return (overlap_end - overlap_start).days + 1
        if name == "month_range":
            start, _ = self._parse_moment(values[0], line, name)
            end, _ = self._parse_moment(values[1], line, name)
            # 📅 両端の月を含む「年-月」の並びを返す
            # （日と時刻は見ない）。開始の月が終了の月より
            # 後なら空のリスト。
            first_index = start.year * 12 + start.month - 1
            last_index = end.year * 12 + end.month - 1
            return [
                f"{index // 12:04d}-{index % 12 + 1:02d}"
                for index in range(first_index, last_index + 1)
            ]
        if name == "is_valid_time":
            # 📅 時刻だけの形（時:分、または時:分:秒）かを見る。
            # 文字列でない引数はエラー、形が違えば false。
            value = self._require_string(values[0], line, name)
            matched = _TIME_TEXT.fullmatch(value.strip())
            if matched is None:
                return False
            hour, minute, second = (
                int(group) if group is not None else 0
                for group in matched.groups()
            )
            return hour <= 23 and minute <= 59 and second <= 59
        if name in ("time_of_day", "seconds_since_midnight"):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 日付だけの入力はその日の 0 時として扱う。
            if name == "time_of_day":
                return moment.strftime("%H:%M:%S")
            return (
                moment.hour * 3600
                + moment.minute * 60
                + moment.second
            )
        if name in ("is_same_month", "is_same_year"):
            first, _ = self._parse_moment(values[0], line, name)
            second, _ = self._parse_moment(values[1], line, name)
            # 📅 時刻は見ず、日付部分の年（と月）だけを比べる。
            if name == "is_same_year":
                return first.year == second.year
            return (first.year, first.month) == (
                second.year,
                second.month,
            )
        if name == "half_year":
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 1〜6 月が上半期（1）、7〜12 月が下半期（2）。
            return 1 if moment.month <= 6 else 2
        if name in ("start_of_fiscal_year", "end_of_fiscal_year"):
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            # 📅 年度は 4 月始まり・翌年 3 月終わり
            # （fiscal_year と同じ流儀）。日付だけの入力は
            # 日付のまま、日時入力は時刻を保つ。
            fiscal = (
                moment.year
                if moment.month >= 4
                else moment.year - 1
            )
            if name == "start_of_fiscal_year":
                if fiscal < 1:
                    raise AslRuntimeError(
                        f"line {line}: start_of_fiscal_year の"
                        "結果が日付の範囲を超えました"
                    )
                shifted = moment.replace(
                    year=fiscal, month=4, day=1
                )
            else:
                if fiscal + 1 > 9999:
                    raise AslRuntimeError(
                        f"line {line}: end_of_fiscal_year の"
                        "結果が日付の範囲を超えました"
                    )
                shifted = moment.replace(
                    year=fiscal + 1, month=3, day=31
                )
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name in (
            "weekday_count_in_month",
            "business_days_in_month",
        ):
            year = self._require_integer(values[0], line, name, "年")
            month = self._require_integer(
                values[1], line, name, "月"
            )
            # 📅 年・月の範囲は date と同じ決まりで確かめる。
            first = self._make_moment(
                [year, month, 1], line, name
            ).date()
            month_days = self._days_in_month(year, month)
            if name == "business_days_in_month":
                # 📅 土日を除く日数（祝日は見ない）。
                return sum(
                    1
                    for day in range(1, month_days + 1)
                    if first.replace(day=day).weekday() < 5
                )
            weekday = self._require_integer(
                values[2], line, name, "曜日番号"
            )
            if not 1 <= weekday <= 7:
                raise AslRuntimeError(
                    f"line {line}: weekday_count_in_month の"
                    "曜日番号は月曜が 1、日曜が 7 の範囲で"
                    "書いてください"
                )
            return sum(
                1
                for day in range(1, month_days + 1)
                if first.replace(day=day).isoweekday() == weekday
            )
        if name in (
            "days_remaining_in_month",
            "days_remaining_in_year",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 その日自身は数えず、月末・年末までの日数を
            # 返す（月末・年末その日は 0。時刻は見ない）。
            if name == "days_remaining_in_month":
                return (
                    self._days_in_month(moment.year, moment.month)
                    - moment.day
                )
            return (
                366 if self._is_leap_year(moment.year) else 365
            ) - moment.timetuple().tm_yday
        if name == "iso_week_text":
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 ISO 週表記（年-W週-曜日番号）。年の境目では
            # ISO の年が暦の年とずれることがある。
            iso = moment.date().isocalendar()
            return f"{iso[0]:04d}-W{iso[1]:02d}-{iso[2]}"
        if name in (
            "is_same_week",
            "is_same_quarter",
            "is_same_fiscal_year",
        ):
            first, _ = self._parse_moment(values[0], line, name)
            second, _ = self._parse_moment(values[1], line, name)
            # 📅 時刻は見ない。週は月曜始まり・日曜終わり
            # （start_of_week と同じ流儀）、四半期は暦の
            # 3 か月、年度は 4 月始まりで比べる。
            if name == "is_same_week":
                return (
                    first.date()
                    - datetime.timedelta(days=first.weekday())
                ) == (
                    second.date()
                    - datetime.timedelta(days=second.weekday())
                )
            if name == "is_same_quarter":
                return (first.year, (first.month - 1) // 3) == (
                    second.year,
                    (second.month - 1) // 3,
                )
            return (
                first.year if first.month >= 4 else first.year - 1
            ) == (
                second.year if second.month >= 4 else second.year - 1
            )
        if name in ("start_of_half_year", "end_of_half_year"):
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            # 📅 半期は 1〜6 月と 7〜12 月（half_year と同じ
            # 流儀）。日付だけの入力は日付のまま、日時入力は
            # 時刻を保ったまま日時で返す。
            if name == "start_of_half_year":
                shifted = moment.replace(
                    month=1 if moment.month <= 6 else 7, day=1
                )
            elif moment.month <= 6:
                shifted = moment.replace(month=6, day=30)
            else:
                shifted = moment.replace(month=12, day=31)
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name in (
            "days_in_quarter",
            "days_remaining_in_quarter",
            "days_remaining_in_fiscal_year",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 四半期の日数はその 3 か月の合計。残り日数は
            # その日自身を数えず、終わりの日は 0（時刻は
            # 見ない。年度は 4 月始まり・翌年 3 月終わり）。
            if name == "days_remaining_in_fiscal_year":
                fiscal = (
                    moment.year
                    if moment.month >= 4
                    else moment.year - 1
                )
                if fiscal + 1 > 9999:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果が日付の範囲を"
                        "超えました"
                    )
                end = datetime.date(fiscal + 1, 3, 31)
                return (end - moment.date()).days
            first_month = (moment.month - 1) // 3 * 3 + 1
            if name == "days_in_quarter":
                return sum(
                    self._days_in_month(moment.year, month)
                    for month in range(
                        first_month, first_month + 3
                    )
                )
            last_month = first_month + 2
            end = datetime.date(
                moment.year,
                last_month,
                self._days_in_month(moment.year, last_month),
            )
            return (end - moment.date()).days
        if name in (
            "business_days_in_year",
            "weekend_days_in_month",
            "weekend_days_in_year",
        ):
            year = self._require_integer(values[0], line, name, "年")
            if name == "weekend_days_in_month":
                month = self._require_integer(
                    values[1], line, name, "月"
                )
                # 📅 年・月の範囲は date と同じ決まりで確かめる。
                first = self._make_moment(
                    [year, month, 1], line, name
                ).date()
                return sum(
                    1
                    for day in range(
                        1, self._days_in_month(year, month) + 1
                    )
                    if first.replace(day=day).weekday() >= 5
                )
            # 📅 年の範囲は date と同じ決まりで確かめる。
            # 営業日は土日を除く日数、週末は土日の日数
            # （祝日は見ない）。
            first = self._make_moment([year, 1, 1], line, name).date()
            year_days = 366 if self._is_leap_year(year) else 365
            weekend = sum(
                1
                for offset in range(year_days)
                if (
                    first + datetime.timedelta(days=offset)
                ).weekday()
                >= 5
            )
            if name == "weekend_days_in_year":
                return weekend
            return year_days - weekend
        if name == "date_from_day_of_year":
            year = self._require_integer(values[0], line, name, "年")
            ordinal = self._require_integer(
                values[1], line, name, "年内の通日"
            )
            # 📅 年の範囲は date と同じ決まりで確かめる。
            # 通日は 1 月 1 日が 1（day_of_year の逆向き）。
            first = self._make_moment([year, 1, 1], line, name).date()
            year_days = 366 if self._is_leap_year(year) else 365
            if not 1 <= ordinal <= year_days:
                raise AslRuntimeError(
                    f"line {line}: date_from_day_of_year の"
                    f"年内の通日は 1 から {year_days} の範囲で"
                    "書いてください"
                )
            return (
                first + datetime.timedelta(days=ordinal - 1)
            ).isoformat()
        if name == "time_from_seconds":
            seconds = self._require_integer(
                values[0], line, name, "秒数"
            )
            # 📅 その日の 0 時からの秒数を「時:分:秒」に直す
            # （seconds_since_midnight の逆向き）。
            if not 0 <= seconds <= 86399:
                raise AslRuntimeError(
                    f"line {line}: time_from_seconds の秒数は"
                    "0 から 86399 の範囲で書いてください"
                )
            hour, rest = divmod(seconds, 3600)
            minute, second = divmod(rest, 60)
            return f"{hour:02d}:{minute:02d}:{second:02d}"
        if name in (
            "is_same_half_year",
            "is_same_fiscal_quarter",
        ):
            first, _ = self._parse_moment(values[0], line, name)
            second, _ = self._parse_moment(values[1], line, name)
            # 📅 時刻は見ない。半期は 1〜6 月と 7〜12 月
            # （half_year と同じ流儀）、年度の四半期は
            # 4 月始まり（fiscal_quarter と同じ流儀）で比べる。
            if name == "is_same_half_year":
                return (
                    first.year,
                    1 if first.month <= 6 else 2,
                ) == (
                    second.year,
                    1 if second.month <= 6 else 2,
                )
            return (
                first.year if first.month >= 4 else first.year - 1,
                (first.month - 4) % 12 // 3,
            ) == (
                second.year if second.month >= 4 else second.year - 1,
                (second.month - 4) % 12 // 3,
            )
        if name in (
            "is_first_day_of_month",
            "is_last_day_of_month",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 時刻は見ず、日付部分が月の初めか終わりかを見る。
            if name == "is_first_day_of_month":
                return moment.day == 1
            return moment.day == self._days_in_month(
                moment.year, moment.month
            )
        if name == "add_quarters":
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            amount = self._require_integer(
                values[1], line, name, "足す数"
            )
            # 📅 四半期は 3 か月として足し、足した先にその日が
            # 無ければ月末へ寄せる（add_months と同じ流儀）。
            shifted = self._shift_months(moment, amount * 3)
            if shifted is None:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                )
            # 📅 日付だけの入力は日付のまま、日時入力は日時で返す。
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name == "quarters_between":
            start, _ = self._parse_moment(values[0], line, name)
            end, _ = self._parse_moment(values[1], line, name)
            # 📅 日付部分だけを見て、まるごとの月数を 3 で割る
            # （時刻は見ない。まるごとでない四半期は 0 の側へ
            # 切り捨てる。years_between と同じ流儀）。
            months = self._complete_months(
                start.date(), end.date()
            )
            return months // 3 if months >= 0 else -(-months // 3)
        if name in (
            "days_in_half_year",
            "days_remaining_in_half_year",
            "days_in_fiscal_year",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 半期は 1〜6 月と 7〜12 月（half_year と同じ
            # 流儀）。残り日数はその日自身を数えず、終わりの
            # 日は 0（時刻は見ない）。
            if name == "days_in_fiscal_year":
                # 📅 年度は 4 月始まり・翌年 3 月終わりで、含む
                # 2 月は翌年のもの。日付の範囲の端でも日数だけは
                # 数えられるので、そのまま返す。
                fiscal = (
                    moment.year
                    if moment.month >= 4
                    else moment.year - 1
                )
                return (
                    366 if self._is_leap_year(fiscal + 1) else 365
                )
            first_month = 1 if moment.month <= 6 else 7
            if name == "days_in_half_year":
                return sum(
                    self._days_in_month(moment.year, month)
                    for month in range(
                        first_month, first_month + 6
                    )
                )
            end = (
                datetime.date(moment.year, 6, 30)
                if moment.month <= 6
                else datetime.date(moment.year, 12, 31)
            )
            return (end - moment.date()).days
        if name in (
            "business_days_in_quarter",
            "weekend_days_in_quarter",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 四半期は暦の 3 か月（quarter と同じ流儀）。
            # 営業日は土日を除く日数、週末は土日の日数
            # （祝日は見ない。時刻は見ない）。
            first_month = (moment.month - 1) // 3 * 3 + 1
            first = datetime.date(moment.year, first_month, 1)
            quarter_days = sum(
                self._days_in_month(moment.year, month)
                for month in range(first_month, first_month + 3)
            )
            weekend = sum(
                1
                for offset in range(quarter_days)
                if (
                    first + datetime.timedelta(days=offset)
                ).weekday()
                >= 5
            )
            if name == "weekend_days_in_quarter":
                return weekend
            return quarter_days - weekend
        if name == "weekday_count_in_year":
            year = self._require_integer(values[0], line, name, "年")
            weekday = self._require_integer(
                values[1], line, name, "曜日番号"
            )
            # 📅 年の範囲は date と同じ決まりで確かめる。
            first = self._make_moment([year, 1, 1], line, name).date()
            if not 1 <= weekday <= 7:
                raise AslRuntimeError(
                    f"line {line}: weekday_count_in_year の"
                    "曜日番号は月曜が 1、日曜が 7 の範囲で"
                    "書いてください"
                )
            # 📅 1 年に同じ曜日は 52 回か 53 回。最初のその曜日
            # から数える（weekday_count_in_month と同じ流儀）。
            offset = (weekday - first.isoweekday()) % 7
            year_days = 366 if self._is_leap_year(year) else 365
            return (year_days - 1 - offset) // 7 + 1
        if name == "date_from_iso_week":
            year = self._require_integer(
                values[0], line, name, "ISO の年"
            )
            week = self._require_integer(
                values[1], line, name, "ISO 週"
            )
            weekday = self._require_integer(
                values[2], line, name, "曜日番号"
            )
            # 📅 年の範囲は date と同じ決まりで確かめる。
            # iso_week_text の逆向きで、年の境目では暦の年が
            # 前後することがある。
            self._make_moment([year, 1, 1], line, name)
            if not 1 <= weekday <= 7:
                raise AslRuntimeError(
                    f"line {line}: date_from_iso_week の"
                    "曜日番号は月曜が 1、日曜が 7 の範囲で"
                    "書いてください"
                )
            # 📅 12 月 28 日は必ずその ISO 年の最後の週にある。
            last_week = datetime.date(year, 12, 28).isocalendar()[1]
            if not 1 <= week <= last_week:
                raise AslRuntimeError(
                    f"line {line}: date_from_iso_week の ISO 週は"
                    f"1 から {last_week} の範囲で書いてください"
                )
            try:
                return datetime.date.fromisocalendar(
                    year, week, weekday
                ).isoformat()
            except ValueError:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                ) from None
        if name in (
            "is_first_day_of_year",
            "is_last_day_of_year",
            "days_remaining_in_week",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 時刻は見ない。週は月曜始まり・日曜終わりで、
            # 残り日数はその日自身を数えず、日曜は 0。
            if name == "is_first_day_of_year":
                return (moment.month, moment.day) == (1, 1)
            if name == "is_last_day_of_year":
                return (moment.month, moment.day) == (12, 31)
            return 6 - moment.weekday()
        if name == "is_same_time":
            first, _ = self._parse_moment(values[0], line, name)
            second, _ = self._parse_moment(values[1], line, name)
            # 📅 日付は見ず、時刻部分だけを比べる（日付だけの
            # 入力はその日の 0 時として扱う）。
            return (
                first.hour,
                first.minute,
                first.second,
            ) == (second.hour, second.minute, second.second)
        if name == "add_half_years":
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            amount = self._require_integer(
                values[1], line, name, "足す数"
            )
            # 📅 半期は 6 か月として足し、足した先にその日が
            # 無ければ月末へ寄せる（add_quarters と同じ流儀）。
            shifted = self._shift_months(moment, amount * 6)
            if shifted is None:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                )
            # 📅 日付だけの入力は日付のまま、日時入力は日時で返す。
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name == "half_years_between":
            start, _ = self._parse_moment(values[0], line, name)
            end, _ = self._parse_moment(values[1], line, name)
            # 📅 日付部分だけを見て、まるごとの月数を 6 で割る
            # （時刻は見ない。まるごとでない半期は 0 の側へ
            # 切り捨てる。quarters_between と同じ流儀）。
            months = self._complete_months(
                start.date(), end.date()
            )
            return months // 6 if months >= 0 else -(-months // 6)
        if name in (
            "business_days_in_half_year",
            "weekend_days_in_half_year",
            "business_days_in_fiscal_year",
            "weekend_days_in_fiscal_year",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 半期は 1〜6 月と 7〜12 月、年度は 4 月始まり・
            # 翌年 3 月終わり。営業日は土日を除く日数、週末は
            # 土日の日数（祝日は見ない。時刻は見ない）。
            if name.endswith("_half_year"):
                first_month = 1 if moment.month <= 6 else 7
                first = datetime.date(
                    moment.year, first_month, 1
                )
                period_days = sum(
                    self._days_in_month(moment.year, month)
                    for month in range(
                        first_month, first_month + 6
                    )
                )
            else:
                fiscal = (
                    moment.year
                    if moment.month >= 4
                    else moment.year - 1
                )
                if fiscal < 1:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果が日付の範囲を"
                        "超えました"
                    )
                first = datetime.date(fiscal, 4, 1)
                period_days = (
                    366 if self._is_leap_year(fiscal + 1) else 365
                )
            weekend = sum(
                1
                for offset in range(period_days)
                if (first.weekday() + offset) % 7 >= 5
            )
            if name.startswith("weekend_"):
                return weekend
            return period_days - weekend
        if name == "weekday_count_in_quarter":
            moment, _ = self._parse_moment(values[0], line, name)
            weekday = self._require_integer(
                values[1], line, name, "曜日番号"
            )
            if not 1 <= weekday <= 7:
                raise AslRuntimeError(
                    f"line {line}: weekday_count_in_quarter の"
                    "曜日番号は月曜が 1、日曜が 7 の範囲で"
                    "書いてください"
                )
            # 📅 四半期は暦の 3 か月（quarter と同じ流儀）。
            # 最初のその曜日から数える（時刻は見ない）。
            first_month = (moment.month - 1) // 3 * 3 + 1
            first = datetime.date(moment.year, first_month, 1)
            quarter_days = sum(
                self._days_in_month(moment.year, month)
                for month in range(first_month, first_month + 3)
            )
            offset = (weekday - first.isoweekday()) % 7
            return (quarter_days - 1 - offset) // 7 + 1
        if name in (
            "start_of_fiscal_quarter",
            "end_of_fiscal_quarter",
        ):
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            # 📅 年度の四半期は 4〜6 月・7〜9 月・10〜12 月・
            # 翌年 1〜3 月（fiscal_quarter と同じ流儀）。
            # 日付だけの入力は日付のまま、日時入力は時刻を保つ。
            fiscal = (
                moment.year
                if moment.month >= 4
                else moment.year - 1
            )
            quarter_index = (moment.month - 4) % 12 // 3
            start_index = fiscal * 12 + 3 + quarter_index * 3
            if name == "end_of_fiscal_quarter":
                start_index += 2
            year, month = divmod(start_index, 12)
            month += 1
            if year < 1:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                )
            day = (
                1
                if name == "start_of_fiscal_quarter"
                else self._days_in_month(year, month)
            )
            shifted = moment.replace(year=year, month=month, day=day)
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name in (
            "is_first_day_of_quarter",
            "is_last_day_of_quarter",
            "is_leap_day",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 時刻は見ない。四半期は暦の 3 か月で、うるう日は
            # 2 月 29 日（quarter / is_leap_year と同じ流儀）。
            if name == "is_first_day_of_quarter":
                return moment.month % 3 == 1 and moment.day == 1
            if name == "is_last_day_of_quarter":
                return moment.month % 3 == 0 and moment.day == (
                    self._days_in_month(moment.year, moment.month)
                )
            return (moment.month, moment.day) == (2, 29)
        if name == "add_decades":
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            amount = self._require_integer(
                values[1], line, name, "足す数"
            )
            # 📅 年代は 10 年（120 か月）として足し、足した先に
            # その日が無ければ月末へ寄せる（add_years と同じ
            # 流儀。うるう日はうるう年でない年では 2 月末日）。
            shifted = self._shift_months(moment, amount * 120)
            if shifted is None:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                )
            # 📅 日付だけの入力は日付のまま、日時入力は日時で返す。
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name == "decades_between":
            start, _ = self._parse_moment(values[0], line, name)
            end, _ = self._parse_moment(values[1], line, name)
            # 📅 日付部分だけを見て、まるごとの月数を 120 で割る
            # （時刻は見ない。まるごとでない年代は 0 の側へ
            # 切り捨てる。years_between と同じ流儀）。
            months = self._complete_months(
                start.date(), end.date()
            )
            return months // 120 if months >= 0 else -(-months // 120)
        if name in (
            "days_in_fiscal_quarter",
            "days_remaining_in_fiscal_quarter",
            "business_days_in_fiscal_quarter",
            "weekend_days_in_fiscal_quarter",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 年度の四半期は 4〜6 月・7〜9 月・10〜12 月・
            # 翌年 1〜3 月（fiscal_quarter と同じ流儀）。
            # 営業日は土日を除く日数、週末は土日の日数
            # （祝日は見ない。時刻は見ない）。残り日数はその日
            # 自身を数えず、終わりの日は 0。
            fiscal = (
                moment.year
                if moment.month >= 4
                else moment.year - 1
            )
            quarter_index = (moment.month - 4) % 12 // 3
            start_index = fiscal * 12 + 3 + quarter_index * 3
            year, month = divmod(start_index, 12)
            month += 1
            if year < 1:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                )
            first = datetime.date(year, month, 1)
            period_days = sum(
                self._days_in_month(
                    (start_index + offset) // 12,
                    (start_index + offset) % 12 + 1,
                )
                for offset in range(3)
            )
            if name == "days_in_fiscal_quarter":
                return period_days
            if name == "days_remaining_in_fiscal_quarter":
                end = first + datetime.timedelta(
                    days=period_days - 1
                )
                return (end - moment.date()).days
            weekend = sum(
                1
                for offset in range(period_days)
                if (first.weekday() + offset) % 7 >= 5
            )
            if name == "weekend_days_in_fiscal_quarter":
                return weekend
            return period_days - weekend
        if name in (
            "weekday_count_in_half_year",
            "weekday_count_in_fiscal_year",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            weekday = self._require_integer(
                values[1], line, name, "曜日番号"
            )
            if not 1 <= weekday <= 7:
                raise AslRuntimeError(
                    f"line {line}: {name} の曜日番号は月曜が 1、"
                    "日曜が 7 の範囲で書いてください"
                )
            # 📅 半期は 1〜6 月と 7〜12 月、年度は 4 月始まり・
            # 翌年 3 月終わり。最初のその曜日から数える
            # （時刻は見ない）。
            if name == "weekday_count_in_half_year":
                first_month = 1 if moment.month <= 6 else 7
                first = datetime.date(
                    moment.year, first_month, 1
                )
                period_days = sum(
                    self._days_in_month(moment.year, month)
                    for month in range(
                        first_month, first_month + 6
                    )
                )
            else:
                fiscal = (
                    moment.year
                    if moment.month >= 4
                    else moment.year - 1
                )
                if fiscal < 1:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果が日付の範囲を"
                        "超えました"
                    )
                first = datetime.date(fiscal, 4, 1)
                period_days = (
                    366 if self._is_leap_year(fiscal + 1) else 365
                )
            offset = (weekday - first.isoweekday()) % 7
            return (period_days - 1 - offset) // 7 + 1
        if name in (
            "start_of_fiscal_half_year",
            "end_of_fiscal_half_year",
        ):
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            # 📅 年度の半期は 4〜9 月と 10〜翌年 3 月。
            # 日付だけの入力は日付のまま、日時入力は時刻を保つ。
            fiscal = (
                moment.year
                if moment.month >= 4
                else moment.year - 1
            )
            half_index = (moment.month - 4) % 12 // 6
            start_index = fiscal * 12 + 3 + half_index * 6
            if name == "end_of_fiscal_half_year":
                start_index += 5
            year, month = divmod(start_index, 12)
            month += 1
            if not 1 <= year <= 9999:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                )
            day = (
                1
                if name == "start_of_fiscal_half_year"
                else self._days_in_month(year, month)
            )
            shifted = moment.replace(year=year, month=month, day=day)
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name in (
            "is_first_day_of_fiscal_year",
            "is_last_day_of_fiscal_year",
            "is_first_day_of_fiscal_half_year",
            "is_last_day_of_fiscal_half_year",
            "fiscal_half_year",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            # 📅 年度は 4 月始まり・翌年 3 月終わり、年度の半期は
            # 4〜9 月が 1、10〜翌年 3 月が 2（時刻は見ない）。
            if name == "is_first_day_of_fiscal_year":
                return (moment.month, moment.day) == (4, 1)
            if name == "is_last_day_of_fiscal_year":
                return (moment.month, moment.day) == (3, 31)
            if name == "is_first_day_of_fiscal_half_year":
                return moment.month in (4, 10) and moment.day == 1
            if name == "is_last_day_of_fiscal_half_year":
                return (moment.month, moment.day) in (
                    (9, 30),
                    (3, 31),
                )
            return 1 if 4 <= moment.month <= 9 else 2
        if name == "add_centuries":
            moment, has_time = self._parse_moment(
                values[0], line, name
            )
            amount = self._require_integer(
                values[1], line, name, "足す数"
            )
            # 📅 世紀は 100 年（1200 か月）として足し、足した先に
            # その日が無ければ月末へ寄せる（add_years と同じ流儀）。
            shifted = self._shift_months(moment, amount * 1200)
            if shifted is None:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                )
            if has_time:
                return self._format_moment(shifted)
            return shifted.date().isoformat()
        if name == "centuries_between":
            start, _ = self._parse_moment(values[0], line, name)
            end, _ = self._parse_moment(values[1], line, name)
            # 📅 まるごとの月数を 1200 で割り、まるごとでない分は
            # 0 の側へ切り捨てる（years_between と同じ流儀）。
            months = self._complete_months(
                start.date(), end.date()
            )
            return months // 1200 if months >= 0 else -(
                -months // 1200
            )
        if name in (
            "days_in_fiscal_half_year",
            "days_remaining_in_fiscal_half_year",
            "business_days_in_fiscal_half_year",
            "weekend_days_in_fiscal_half_year",
            "weekday_count_in_fiscal_quarter",
            "weekday_count_in_fiscal_half_year",
        ):
            moment, _ = self._parse_moment(values[0], line, name)
            weekday = None
            if name.startswith("weekday_count"):
                weekday = self._require_integer(
                    values[1], line, name, "曜日番号"
                )
                if not 1 <= weekday <= 7:
                    raise AslRuntimeError(
                        f"line {line}: {name} の曜日番号は月曜が 1、"
                        "日曜が 7 の範囲で書いてください"
                    )
            # 📅 年度の四半期は 3 か月、年度の半期は 6 か月で、
            # どちらも 4 月から数える。営業日は土日を除く日数、
            # 週末は土日の日数（祝日と時刻は見ない）。残り日数は
            # その日自身を数えず、終わりの日は 0。
            fiscal = (
                moment.year
                if moment.month >= 4
                else moment.year - 1
            )
            period_months = (
                3
                if name == "weekday_count_in_fiscal_quarter"
                else 6
            )
            period_index = (
                (moment.month - 4) % 12 // period_months
            )
            start_index = (
                fiscal * 12 + 3 + period_index * period_months
            )
            year, month = divmod(start_index, 12)
            month += 1
            if year < 1:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が日付の範囲を"
                    "超えました"
                )
            first = datetime.date(year, month, 1)
            period_days = sum(
                self._days_in_month(
                    (start_index + offset) // 12,
                    (start_index + offset) % 12 + 1,
                )
                for offset in range(period_months)
            )
            if name == "days_in_fiscal_half_year":
                return period_days
            if name == "days_remaining_in_fiscal_half_year":
                elapsed = (moment.date() - first).days
                return period_days - 1 - elapsed
            if weekday is not None:
                offset = (weekday - first.isoweekday()) % 7
                return (period_days - 1 - offset) // 7 + 1
            weekend = sum(
                1
                for offset in range(period_days)
                if (first.weekday() + offset) % 7 >= 5
            )
            if name == "weekend_days_in_fiscal_half_year":
                return weekend
            return period_days - weekend
        if name in ("days_between", "seconds_between"):
            start, _ = self._parse_moment(values[0], line, name)
            end, _ = self._parse_moment(values[1], line, name)
            difference = end - start
            if name == "days_between":
                # 📅 日付部分だけの差（時刻は見ない）。
                return (end.date() - start.date()).days
            # 📅 秒の差。日付だけの入力はその日の 0 時として数える。
            return difference.days * 86400 + difference.seconds
        # 📅 format_date は見本の文字列で整形する。
        moment, _ = self._parse_moment(values[0], line, name)
        pattern = self._require_string(values[1], line, name)
        return self._format_with_pattern(moment, pattern)

    def _current_moment(self) -> datetime.datetime:
        moment = self._clock()
        if isinstance(moment, datetime.datetime):
            if moment.tzinfo is not None:
                # 📅 時差付きの時刻はローカル時刻に直してから使う。
                moment = moment.astimezone().replace(tzinfo=None)
            return moment.replace(microsecond=0)
        if isinstance(moment, datetime.date):
            return datetime.datetime(
                moment.year, moment.month, moment.day
            )
        raise TypeError("clock は datetime を返してください")

    @staticmethod
    def _format_moment(moment: datetime.datetime) -> str:
        return moment.strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def _make_moment(
        parts: list[int], line: int, name: str
    ) -> datetime.datetime:
        padded = parts + [0] * (6 - len(parts))
        try:
            return datetime.datetime(*padded)
        except ValueError:
            raise AslRuntimeError(
                f"line {line}: {name} の日付・時刻は"
                "存在しません（月・日・時・分・秒の範囲を"
                "確認してください）"
            ) from None

    @staticmethod
    def _parse_moment(
        value: object, line: int, name: str
    ) -> tuple[datetime.datetime, bool]:
        if not isinstance(value, str):
            raise AslRuntimeError(
                f"line {line}: {name} に渡せるのは日付・日時の"
                "文字列だけです"
            )
        matched = _DATE_TEXT.fullmatch(value.strip())
        if matched is None:
            raise AslRuntimeError(
                f"line {line}: '{value}' は日付・日時の形では"
                "ありません（例: \"2026-12-23\"、"
                "\"2026-12-23 13:05:09\"）"
            )
        groups = matched.groups()
        has_time = groups[3] is not None
        parts = [int(group) for group in groups if group is not None]
        moment = Evaluator._make_moment(parts, line, name)
        return moment, has_time

    @staticmethod
    def _format_with_pattern(
        moment: datetime.datetime, pattern: str
    ) -> str:
        # 📅 見本の文字列の目印を置き換える。YYYY（年）/ MM（月）/
        # DD（日）/ HH（時）/ mm（分）/ ss（秒）は 0 埋め、W は
        # 曜日の 1 文字（月・火・…）。目印でない文字はそのまま残る。
        replacements = {
            "YYYY": f"{moment.year:04d}",
            "MM": f"{moment.month:02d}",
            "DD": f"{moment.day:02d}",
            "HH": f"{moment.hour:02d}",
            "mm": f"{moment.minute:02d}",
            "ss": f"{moment.second:02d}",
            "W": _WEEKDAY_NAMES[moment.weekday()][0],
        }
        result = pattern
        for token in ("YYYY", "MM", "DD", "HH", "mm", "ss", "W"):
            result = result.replace(token, replacements[token])
        return result

    @staticmethod
    def _is_leap_year(year: int) -> bool:
        # 📅 うるう年は 4 で割り切れ、100 で割り切れる年は
        # 400 でも割り切れるときだけ。
        return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)

    @staticmethod
    def _days_in_month(year: int, month: int) -> int:
        # 📅 月の日数。2 月はうるう年かどうかで変わる。
        if month == 2:
            return 29 if Evaluator._is_leap_year(year) else 28
        return 30 if month in (4, 6, 9, 11) else 31

    @staticmethod
    def _shift_months(
        moment: datetime.datetime, months: int
    ) -> datetime.datetime | None:
        # 📅 月を足す。足した先にその日が無ければ、その月の
        # 最後の日に寄せる（1 月 31 日の 1 か月後は 2 月末日）。
        # 日付の範囲（1 年から 9999 年）を超えたら None。
        index = moment.year * 12 + (moment.month - 1) + months
        year, month_zero = divmod(index, 12)
        if not 1 <= year <= 9999:
            return None
        month = month_zero + 1
        day = min(
            moment.day, Evaluator._days_in_month(year, month)
        )
        return moment.replace(year=year, month=month, day=day)

    @staticmethod
    def _complete_months(
        start: datetime.date, end: datetime.date
    ) -> int:
        # 📅 開始から終了までにまるごと過ぎた月数（符号付き）。
        # 月末への寄せは add_months とそろえるので、1 月 31 日
        # から 2 月 28 日までは 1 か月と数える。逆向きは符号を
        # 変えた同じ数にする。
        if end < start:
            return -Evaluator._complete_months(end, start)
        months = (end.year - start.year) * 12 + (
            end.month - start.month
        )
        anchor = Evaluator._shift_months(
            datetime.datetime(start.year, start.month, start.day),
            months,
        )
        if anchor is None or anchor.date() > end:
            months -= 1
        return months

    @staticmethod
    def _duration_text(seconds: int) -> str:
        # 📅 秒数を「1日2時間3分4秒」の形にする。0 の単位は
        # 省き、0 秒だけは「0秒」。負の数は先頭に - を付ける。
        if seconds == 0:
            return "0秒"
        sign = "-" if seconds < 0 else ""
        rest = abs(seconds)
        parts = []
        for unit, label in (
            (86400, "日"),
            (3600, "時間"),
            (60, "分"),
            (1, "秒"),
        ):
            amount, rest = divmod(rest, unit)
            if amount:
                parts.append(f"{amount}{label}")
        return sign + "".join(parts)

    @staticmethod
    def _shift_business_days(
        moment: datetime.datetime, amount: int
    ) -> datetime.datetime | None:
        # 📅 土日を飛ばして営業日を足す・引く。着いた日が平日
        # のときだけ数え、0 は週末でもそのまま返す。日付の
        # 範囲（1 年から 9999 年）を超えたら None。
        if amount == 0:
            return moment
        step = 1 if amount > 0 else -1
        remaining = abs(amount)
        current = moment
        try:
            # 📅 7 日進む間に平日は必ず 5 日あるので、残りが
            # 5 より多い間は週単位で跳ばす（最後の 5 日以内は
            # 1 日ずつ数えて、週末に着かないようにする）。
            while remaining > 5:
                current += datetime.timedelta(days=7 * step)
                remaining -= 5
            while remaining:
                current += datetime.timedelta(days=step)
                if current.weekday() < 5:
                    remaining -= 1
        except OverflowError:
            return None
        return current

    @staticmethod
    def _business_days_between(
        start: datetime.date, end: datetime.date
    ) -> int:
        # 📅 開始の日を含まず、終了の日を含む営業日（平日）の
        # 数。逆向きは符号を変えた同じ数にするので、
        # add_business_days と往復できる。
        if end < start:
            return -Evaluator._business_days_between(end, start)
        days = (end - start).days
        weeks, rest = divmod(days, 7)
        # 📅 まるごとの週は 1 週に平日が 5 日。残りは終了の
        # 日から遡って平日を数える。
        count = weeks * 5
        for offset in range(rest):
            if (end - datetime.timedelta(days=offset)).weekday() < 5:
                count += 1
        return count

    @staticmethod
    def _to_number(value: object, line: int) -> int | float:
        # 🔢 数値はそのまま、文字列は数値リテラルと同じ見た目だけを
        # 変換する。ask の入力を計算に使うための入口。
        if _is_number(value):
            return value
        if not isinstance(value, str):
            raise AslRuntimeError(
                f"line {line}: number に渡せるのは文字列か数値だけです"
            )
        text = value.strip()
        if not _NUMBER_TEXT.fullmatch(text):
            raise AslRuntimeError(
                f"line {line}: '{value}' を数値に変換できません"
            )
        try:
            result: int | float = (
                float(text) if "." in text else int(text)
            )
        except ValueError:
            # 🔢 Python の変換上限を超える桁数など。
            raise AslRuntimeError(
                f"line {line}: 数値が大きすぎます"
            ) from None
        if isinstance(result, float) and not math.isfinite(result):
            raise AslRuntimeError(f"line {line}: 数値が大きすぎます")
        return result

    def _random_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🎲 乱数の組み込み。整数・小数・リストからの選択は
        # すべて同じ生成器の並びを使うので、seed で種を固定
        # すれば呼び出しの順番どおりに再現できる。
        if name == "seed":
            value = values[0]
            if isinstance(value, str):
                # 🎲 文字列の種は UTF-8 の SHA-256 の先頭 8 バイト
                # を状態にする。同じ文字列からは常に同じ並びに
                # なり、Python のバージョンにもよらない。
                digest = hashlib.sha256(value.encode("utf-8")).digest()
                self._random_state = int.from_bytes(
                    digest[:8], "big"
                )
                return value
            if not _is_number(value):
                raise AslRuntimeError(
                    f"line {line}: seed の種は整数か文字列で"
                    "書いてください"
                )
            seed = self._require_integer(value, line, name, "種")
            self._random_state = seed & _MASK64
            # 🎲 渡した種をそのまま返す（文としても式としても使える）。
            return seed
        if name == "random":
            low = self._require_integer(values[0], line, name, "下限")
            high = self._require_integer(values[1], line, name, "上限")
            if low > high:
                raise AslRuntimeError(
                    f"line {line}: random の下限は上限以下で"
                    "書いてください"
                )
            if high - low >= 1 << 64:
                raise AslRuntimeError(
                    f"line {line}: random の範囲が大きすぎます"
                )
            return low + self._random_below(high - low + 1)
        if name == "random_decimal":
            return self._random_unit()
        if name == "random_decimal_between":
            low = self._finite_bound(values[0], line, name, "下限")
            high = self._finite_bound(values[1], line, name, "上限")
            if low > high:
                raise AslRuntimeError(
                    f"line {line}: {name} の下限は上限以下で"
                    "書いてください"
                )
            width = high - low
            if not math.isfinite(width):
                raise AslRuntimeError(
                    f"line {line}: {name} の範囲が大きすぎます"
                )
            # 🎲 下限と上限が同じでも生成器は 1 手進める
            # （random(5, 5) と同じ流儀）。
            unit = self._random_unit()
            if width == 0:
                return low
            result = low + width * unit
            # 🎲 丸めで上限そのものになったら、上限未満の
            # 一番近い小数へ戻す（上限は含めない約束を守る）。
            if result >= high:
                result = math.nextafter(high, low)
            if result < low:
                result = low
            return result
        if name in (
            "random_chance",
            "random_normal",
            "random_triangular",
            "random_exponential",
            "random_poisson",
            "random_binomial",
            "random_geometric",
            "roll_dice",
            "random_lottery",
            "random_walk",
            "random_lognormal",
            "random_beta",
            "random_gamma",
            "random_weibull",
            "random_cauchy",
            "random_laplace",
            "random_negative_binomial",
            "random_hypergeometric",
            "random_student_t",
            "random_chi_squared",
            "random_f_distribution",
            "random_pareto",
            "random_rayleigh",
            "random_gumbel",
            "random_logistic",
            "random_multinomial",
            "random_dirichlet",
            "random_beta_prime",
            "random_burr",
            "random_frechet",
            "random_gompertz",
            "random_power",
            "random_von_mises",
            "random_inverse_gaussian",
            "random_bernoulli",
            "random_rademacher",
            "random_half_normal",
            "random_half_cauchy",
            "random_maxwell",
            "random_nakagami",
            "random_rice",
            "random_levy",
            "random_log_series",
            "random_zipf",
            "random_kumaraswamy",
            "random_arcsine",
            "random_wigner_semicircle",
            "random_yule_simon",
            "random_borel",
            "random_beta_binomial",
            "random_zero_inflated_poisson",
            "random_truncated_normal",
            "random_erlang",
            "random_inverse_gamma",
            "random_lomax",
            "random_hypsecant",
            "random_half_logistic",
            "random_reciprocal",
            "random_skellam",
            "random_sibuya",
            "random_chi",
            "random_log_logistic",
            "random_birnbaum_saunders",
            "random_raised_cosine",
            "random_continuous_bernoulli",
            "random_irwin_hall",
            "random_bates",
            "random_poisson_binomial",
            "random_exponential_power",
            "random_moyal",
            "random_asymmetric_laplace",
            "random_hermite",
            "random_polya_aeppli",
            "random_neyman_type_a",
            "random_discrete_uniform",
            "random_truncated_exponential",
        ):
            return self._random_distribution_builtin(name, values, line)
        if name == "random_order":
            count = self._require_integer(
                values[0], line, name, "個数"
            )
            if count < 0 or count > 1000000:
                raise AslRuntimeError(
                    f"line {line}: random_order の個数は 0 から "
                    "1000000 までで書いてください"
                )
            # 🎲 0 から個数-1 までの位置を並び替えた順列。
            order = list(range(count))
            for index in range(len(order) - 1, 0, -1):
                chosen = self._random_below(index + 1)
                order[index], order[chosen] = (
                    order[chosen],
                    order[index],
                )
            return order
        items = self._require_list(values[0], line, name)
        if name in (
            "weighted_choice",
            "weighted_choices",
            "weighted_sample",
            "weighted_order",
        ):
            weights = self._require_list(values[1], line, name)
            checked, total = self._checked_weights(
                items, weights, line, name
            )
            if name == "weighted_choices":
                count = self._require_integer(
                    values[2], line, name, "個数"
                )
                if count < 0 or count > 1000000:
                    raise AslRuntimeError(
                        f"line {line}: weighted_choices の個数は "
                        "0 から 1000000 までで書いてください"
                    )
                # 🎲 重み付きの復元抽出。同じ候補が何度でも出る。
                return [
                    self._weighted_pick(items, checked, total)
                    for _ in range(count)
                ]
            if name == "weighted_sample":
                count = self._require_integer(
                    values[2], line, name, "個数"
                )
                positive = sum(1 for weight in checked if weight > 0)
                if count < 0 or count > positive:
                    raise AslRuntimeError(
                        f"line {line}: weighted_sample の個数は "
                        f"0 から {positive} までで書いてください"
                    )
                # 🎲 重み付きの重複なし抽出。候補ごとに
                # log(乱数) / 重み の鍵を作り、大きい順に取る
                # （重み 0 の候補は対象外）。引いた順に返す。
                keyed = [
                    (
                        math.log(1.0 - self._random_unit()) / weight,
                        index,
                        item,
                    )
                    for index, (item, weight) in enumerate(
                        zip(items, checked, strict=True)
                    )
                    if weight > 0
                ]
                keyed.sort(key=lambda entry: (-entry[0], entry[1]))
                return [item for _, _, item in keyed[:count]]
            if name == "weighted_order":
                # 🎲 全候補の重み付き順列。重みのある候補は
                # log(乱数) / 重み の鍵の大きい順、重み 0 の
                # 候補は元の順のまま最後に置く。
                keyed_order = [
                    (
                        math.log(1.0 - self._random_unit()) / weight
                        if weight > 0
                        else -math.inf,
                        index,
                        item,
                    )
                    for index, (item, weight) in enumerate(
                        zip(items, checked, strict=True)
                    )
                ]
                keyed_order.sort(
                    key=lambda entry: (-entry[0], entry[1])
                )
                return [item for _, _, item in keyed_order]
            return self._weighted_pick(items, checked, total)
        if name == "random_pairs":
            # 🎲 並び替えてから 2 つずつの組にする。奇数個なら
            # 最後の組だけ 1 つになる。元のリストは変えない。
            shuffled_pairs = list(items)
            for index in range(len(shuffled_pairs) - 1, 0, -1):
                chosen = self._random_below(index + 1)
                shuffled_pairs[index], shuffled_pairs[chosen] = (
                    shuffled_pairs[chosen],
                    shuffled_pairs[index],
                )
            return [
                shuffled_pairs[index : index + 2]
                for index in range(0, len(shuffled_pairs), 2)
            ]
        if name == "random_rotation":
            # 🎲 開始位置だけをランダムにずらす回転。並びの
            # 順序そのものは保ち、元のリストは変えない。
            if not items:
                return []
            offset = self._random_below(len(items))
            return items[offset:] + items[:offset]
        if name == "random_interleave":
            # 🎲 2 つのリストそれぞれの順序を保ちながら、
            # 残りの個数に比例した確率で次を取り出して混ぜる。
            others = self._require_list(values[1], line, name)
            merged: list[object] = []
            first_index = 0
            second_index = 0
            while first_index < len(items) and second_index < len(
                others
            ):
                remaining_first = len(items) - first_index
                remaining_second = len(others) - second_index
                if (
                    self._random_unit()
                    * (remaining_first + remaining_second)
                    < remaining_first
                ):
                    merged.append(items[first_index])
                    first_index += 1
                else:
                    merged.append(others[second_index])
                    second_index += 1
            merged.extend(items[first_index:])
            merged.extend(others[second_index:])
            return merged
        if name == "random_subset":
            # 🎲 各要素を独立に確率で残す部分集合。確率は
            # 省略時 0.5 で、元の順序とリストは変えない。
            probability = (
                self._probability(values[1], line, name)
                if len(values) == 2
                else 0.5
            )
            return [
                item
                for item in items
                if self._random_unit() < probability
            ]
        if name == "random_cut":
            # 🎲 切る位置を 0 から要素数までで選び、前半と
            # 後半の 2 つのリストにする（どちらかが空でもよい）。
            offset = self._random_below(len(items) + 1)
            return [items[:offset], items[offset:]]
        if name == "random_adjacent_swap":
            # 🎲 隣り合う 1 組だけを入れ替える。要素が
            # 2 個未満なら写しをそのまま返す。
            swapped = list(items)
            if len(swapped) >= 2:
                index = self._random_below(len(swapped) - 1)
                swapped[index], swapped[index + 1] = (
                    swapped[index + 1],
                    swapped[index],
                )
            return swapped
        if name == "random_reverse_segment":
            # 🎲 連続した部分を 1 か所選び、その中だけを
            # 逆順にする。要素が 2 個未満なら写しを返す。
            reversed_items = list(items)
            if len(reversed_items) >= 2:
                start = self._random_below(len(reversed_items))
                end = start + self._random_below(
                    len(reversed_items) - start
                )
                reversed_items[start : end + 1] = reversed(
                    reversed_items[start : end + 1]
                )
            return reversed_items
        if name == "random_swap":
            # 🎲 離れた位置同士でもよい 2 か所を入れ替える。
            # 要素が 2 個未満なら写しをそのまま返す。
            swapped = list(items)
            if len(swapped) >= 2:
                first = self._random_below(len(swapped))
                second = self._random_below(len(swapped) - 1)
                if second >= first:
                    second += 1
                swapped[first], swapped[second] = (
                    swapped[second],
                    swapped[first],
                )
            return swapped
        if name == "random_move":
            # 🎲 1 つの要素を抜き取り、別の位置へ差し込む。
            # 残りの要素同士の順序は保たれる。要素が 2 個
            # 未満なら写しをそのまま返す。
            moved = list(items)
            if len(moved) >= 2:
                source = self._random_below(len(moved))
                item = moved.pop(source)
                target = self._random_below(len(moved))
                if target >= source:
                    target += 1
                moved.insert(target, item)
            return moved
        if name == "random_insert":
            # 🎲 先頭から末尾までのどこかへ値を差し込む。
            # 空のリストならその値だけのリストになる。
            inserted = list(items)
            inserted.insert(
                self._random_below(len(inserted) + 1), values[1]
            )
            return inserted
        if name == "random_remove":
            # 🎲 1 つの要素を取り除いた写しを返す。空の
            # リストからは取り除けない。
            if not items:
                raise AslRuntimeError(
                    f"line {line}: random_remove の空のリストからは"
                    "取り除けません"
                )
            removed = list(items)
            removed.pop(self._random_below(len(removed)))
            return removed
        if name == "random_groups":
            groups = self._require_integer(
                values[1], line, name, "グループ数"
            )
            if groups < 1 or groups > 10000:
                raise AslRuntimeError(
                    f"line {line}: random_groups のグループ数は "
                    "1 から 10000 までで書いてください"
                )
            # 🎲 要素ごとに行き先を独立に選ぶので、グループの
            # 個数はそろわない（空のグループもあり得る）。
            # グループの中では元の順序を保つ。
            result: list[list[object]] = [
                [] for _ in range(groups)
            ]
            for item in items:
                result[self._random_below(groups)].append(item)
            return result
        if name == "random_window":
            size = self._require_integer(
                values[1], line, name, "大きさ"
            )
            if size < 0 or size > len(items):
                raise AslRuntimeError(
                    f"line {line}: random_window の大きさは 0 から "
                    f"{len(items)} までで書いてください"
                )
            # 🎲 連続した部分を 1 か所選び、その写しを返す。
            # 大きさ 0 でも開始位置の抽選で生成器は進める。
            start = self._random_below(len(items) - size + 1)
            return items[start : start + size]
        if name == "random_chunks":
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 1 or count > 10000:
                raise AslRuntimeError(
                    f"line {line}: random_chunks の個数は "
                    "1 から 10000 までで書いてください"
                )
            # 🎲 切る位置を重複ありで選び、並び替えてから
            # 順序を保ったまま切り分ける。同じ位置が重なれば
            # 空のかたまりもできる。元のリストは変えない。
            cuts = sorted(
                self._random_below(len(items) + 1)
                for _ in range(count - 1)
            )
            chunks: list[list[object]] = []
            start = 0
            for cut in cuts:
                chunks.append(items[start:cut])
                start = cut
            chunks.append(items[start:])
            return chunks
        if name == "random_replace":
            # 🎲 1 つの要素を渡した値へ置き換えた写しを返す。
            # 空のリストでは置き換えられない。
            if not items:
                raise AslRuntimeError(
                    f"line {line}: random_replace の空のリストでは"
                    "置き換えられません"
                )
            replaced = list(items)
            replaced[self._random_below(len(replaced))] = values[1]
            return replaced
        if name == "random_duplicate":
            # 🎲 1 つの要素の写しを、そのすぐ後ろへ差し込む。
            # 空のリストからは複製できない。
            if not items:
                raise AslRuntimeError(
                    f"line {line}: random_duplicate の空のリスト"
                    "からは複製できません"
                )
            duplicated = list(items)
            index = self._random_below(len(duplicated))
            duplicated.insert(index + 1, duplicated[index])
            return duplicated
        if name == "random_shuffle_segment":
            # 🎲 連続した部分を 1 か所選び、その中だけを
            # 並び替える。要素が 2 個未満なら写しを返す。
            shuffled_segment = list(items)
            if len(shuffled_segment) >= 2:
                start = self._random_below(len(shuffled_segment))
                end = start + self._random_below(
                    len(shuffled_segment) - start
                )
                segment = shuffled_segment[start : end + 1]
                for index in range(len(segment) - 1, 0, -1):
                    chosen = self._random_below(index + 1)
                    segment[index], segment[chosen] = (
                        segment[chosen],
                        segment[index],
                    )
                shuffled_segment[start : end + 1] = segment
            return shuffled_segment
        if name == "random_prefix":
            # 🎲 先頭からランダムな長さ（0 から要素数まで）の
            # 部分を返す。空のリストでも生成器は進める。
            length = self._random_below(len(items) + 1)
            return items[:length]
        if name == "random_suffix":
            # 🎲 末尾からランダムな長さ（0 から要素数まで）の
            # 部分を返す。空のリストでも生成器は進める。
            length = self._random_below(len(items) + 1)
            return items[len(items) - length :]
        if name == "random_extract":
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 0 or count > len(items):
                raise AslRuntimeError(
                    f"line {line}: random_extract の個数は 0 から "
                    f"{len(items)} までで書いてください"
                )
            # 🎲 重複なしで取り出した分と、残りを組で返す。
            # 取り出した分は引いた順、残りは元の順序のまま。
            # 元のリストは変えない。
            positions = list(range(len(items)))
            for index in range(count):
                chosen = index + self._random_below(
                    len(items) - index
                )
                positions[index], positions[chosen] = (
                    positions[chosen],
                    positions[index],
                )
            taken_positions = positions[:count]
            taken_set = set(taken_positions)
            return [
                [items[position] for position in taken_positions],
                [
                    item
                    for index, item in enumerate(items)
                    if index not in taken_set
                ],
            ]
        if name == "random_remove_many":
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 0 or count > len(items):
                raise AslRuntimeError(
                    f"line {line}: random_remove_many の個数は "
                    f"0 から {len(items)} までで書いてください"
                )
            # 🎲 指定した個数を重複なしで取り除き、残りを
            # 元の順序のまま返す。元のリストは変えない。
            positions = list(range(len(items)))
            for index in range(count):
                chosen = index + self._random_below(
                    len(items) - index
                )
                positions[index], positions[chosen] = (
                    positions[chosen],
                    positions[index],
                )
            removed_set = set(positions[:count])
            return [
                item
                for index, item in enumerate(items)
                if index not in removed_set
            ]
        if name == "random_rotate_segment":
            # 🎲 連続した部分を 1 か所選び、その中だけを
            # ランダムな位置から始まるよう回転させる。
            # 要素が 2 個未満なら写しを返す。
            rotated = list(items)
            if len(rotated) >= 2:
                start = self._random_below(len(rotated))
                end = start + self._random_below(
                    len(rotated) - start
                )
                segment = rotated[start : end + 1]
                if len(segment) >= 2:
                    offset = self._random_below(len(segment))
                    segment = segment[offset:] + segment[:offset]
                    rotated[start : end + 1] = segment
            return rotated
        if name == "random_segment":
            # 🎲 連続した部分を 1 か所選び、その写しを返す。
            # 長さは 0 から残りの要素数までで、空のリストでも
            # 開始位置と長さの抽選で生成器は進める。
            start = self._random_below(len(items) + 1)
            length = self._random_below(len(items) - start + 1)
            return items[start : start + length]
        if name == "random_drop_segment":
            # 🎲 連続した部分を 1 か所選び、取り除いた残りを
            # 元の順序のまま返す。長さは 0 から残りの要素数
            # までで、元のリストは変えない。
            start = self._random_below(len(items) + 1)
            length = self._random_below(len(items) - start + 1)
            return items[:start] + items[start + length :]
        if name == "random_stride":
            # 🎲 間隔（1 から要素数まで）と開始位置を選び、
            # 間隔ごとに要素を取り出す。空のリストでも間隔と
            # 開始位置の抽選で生成器は進める。
            step = self._random_below(max(1, len(items))) + 1
            offset = self._random_below(step)
            return items[offset::step]
        if name == "random_reverse_prefix":
            # 🎲 先頭からランダムな長さ（0 から要素数まで）の
            # 部分だけを逆順にする。元のリストは変えない。
            length = self._random_below(len(items) + 1)
            return list(reversed(items[:length])) + items[length:]
        if name == "random_reverse_suffix":
            # 🎲 末尾からランダムな長さ（0 から要素数まで）の
            # 部分だけを逆順にする。元のリストは変えない。
            length = self._random_below(len(items) + 1)
            start = len(items) - length
            return items[:start] + list(reversed(items[start:]))
        if name in (
            "random_shuffle_prefix",
            "random_shuffle_suffix",
            "random_rotate_prefix",
            "random_rotate_suffix",
        ):
            # 🎲 先頭・末尾からランダムな長さ（0 から要素数
            # まで）の部分だけを並び替え・回転させる。
            # 元のリストは変えない。
            length = self._random_below(len(items) + 1)
            if name.endswith("_prefix"):
                part = list(items[:length])
                rest = items[length:]
                if name == "random_shuffle_prefix":
                    for index in range(len(part) - 1, 0, -1):
                        chosen = self._random_below(index + 1)
                        part[index], part[chosen] = (
                            part[chosen],
                            part[index],
                        )
                elif len(part) >= 2:
                    offset = self._random_below(len(part))
                    part = part[offset:] + part[:offset]
                return part + rest
            start = len(items) - length
            part = list(items[start:])
            if name == "random_shuffle_suffix":
                for index in range(len(part) - 1, 0, -1):
                    chosen = self._random_below(index + 1)
                    part[index], part[chosen] = (
                        part[chosen],
                        part[index],
                    )
            elif len(part) >= 2:
                offset = self._random_below(len(part))
                part = part[offset:] + part[:offset]
            return items[:start] + part
        if name == "random_interleave_halves":
            # 🎲 前半と後半に分け、それぞれの順序を保ちながら
            # 交互に混ぜる。どちらから始めるかはランダムで、
            # 空のリストでも生成器は進める。奇数個では前半が
            # 1 個多くなる。元のリストは変えない。
            first_start = self._random_unit() < 0.5
            middle = (len(items) + 1) // 2
            first = items[:middle]
            second = items[middle:]
            if not first_start:
                first, second = second, first
            result: list[object] = []
            for index in range(max(len(first), len(second))):
                if index < len(first):
                    result.append(first[index])
                if index < len(second):
                    result.append(second[index])
            return result
        if name == "random_partition":
            groups = self._require_integer(
                values[1], line, name, "グループ数"
            )
            if groups < 1 or groups > 10000:
                raise AslRuntimeError(
                    f"line {line}: random_partition のグループ数は "
                    "1 から 10000 までで書いてください"
                )
            # 🎲 並び替えてから順番に配るので、各グループの
            # 個数の差は最大でも 1。元のリストは変えない。
            shuffled = list(items)
            for index in range(len(shuffled) - 1, 0, -1):
                chosen = self._random_below(index + 1)
                shuffled[index], shuffled[chosen] = (
                    shuffled[chosen],
                    shuffled[index],
                )
            result: list[list[object]] = [
                [] for _ in range(groups)
            ]
            for index, item in enumerate(shuffled):
                result[index % groups].append(item)
            return result
        if name == "random_derangement":
            if len(items) == 1:
                raise AslRuntimeError(
                    f"line {line}: random_derangement は要素が "
                    "1 個のリストでは元の位置を避けられません"
                )
            # 🎲 位置の並び替えで、元の位置に残ったもの同士を
            # 入れ替えて直す。残りが 1 個だけのときは、残って
            # いない位置と入れ替える（その位置も元の位置には
            # ならない）。同じ値が複数あっても位置で判定する。
            positions = list(range(len(items)))
            for index in range(len(positions) - 1, 0, -1):
                chosen = self._random_below(index + 1)
                positions[index], positions[chosen] = (
                    positions[chosen],
                    positions[index],
                )
            fixed = [
                index
                for index, position in enumerate(positions)
                if index == position
            ]
            if len(fixed) == 1:
                target = fixed[0]
                other = 0 if target != 0 else 1
                positions[target], positions[other] = (
                    positions[other],
                    positions[target],
                )
            elif len(fixed) > 1:
                rotated = fixed[1:] + fixed[:1]
                for index, position in zip(
                    fixed, rotated, strict=True
                ):
                    positions[index] = position
            return [items[position] for position in positions]
        if name == "random_choices":
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 0 or count > 1000000:
                raise AslRuntimeError(
                    f"line {line}: random_choices の個数は 0 から "
                    "1000000 までで書いてください"
                )
            if count and not items:
                raise AslRuntimeError(
                    f"line {line}: random_choices の空のリストからは"
                    "選べません"
                )
            # 🎲 復元抽出なので同じ要素が何度でも出る。
            return [
                items[self._random_below(len(items))]
                for _ in range(count)
            ]
        if name == "random_choice":
            if not items:
                raise AslRuntimeError(
                    f"line {line}: random_choice の空のリストからは"
                    "選べません"
                )
            return items[self._random_below(len(items))]
        if name == "random_sample":
            count = self._require_integer(
                values[1], line, name, "個数"
            )
            if count < 0 or count > len(items):
                raise AslRuntimeError(
                    f"line {line}: random_sample の個数は 0 から "
                    f"{len(items)} までで書いてください"
                )
            # 🎲 位置の並びの先頭 count 個を、残りから選んで
            # 入れ替える（重複なしの抽出）。元のリストは変えず、
            # 要素そのものは参照で渡す。
            positions = list(range(len(items)))
            for index in range(count):
                chosen = index + self._random_below(
                    len(items) - index
                )
                positions[index], positions[chosen] = (
                    positions[chosen],
                    positions[index],
                )
            return [items[position] for position in positions[:count]]
        # 🎲 random_shuffle は写しを後ろから入れ替える
        # （Fisher-Yates）。元のリストは変えない。
        shuffled = list(items)
        for index in range(len(shuffled) - 1, 0, -1):
            chosen = self._random_below(index + 1)
            shuffled[index], shuffled[chosen] = (
                shuffled[chosen],
                shuffled[index],
            )
        return shuffled

    def _checked_weights(
        self,
        items: list[object],
        weights: list[object],
        line: int,
        name: str,
    ) -> tuple[list[float], float]:
        # 🎲 重み付き抽選の重み。候補と同じ個数の 0 以上の
        # 有限の数値で、合計は正でなければならない。
        if not items:
            raise AslRuntimeError(
                f"line {line}: {name} の空のリストからは"
                "選べません"
            )
        if len(weights) != len(items):
            raise AslRuntimeError(
                f"line {line}: {name} の重みは候補と"
                "同じ個数で書いてください"
            )
        checked: list[float] = []
        for weight in weights:
            value = self._finite_bound(weight, line, name, "重み")
            if value < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の重みは"
                    "0 以上で書いてください"
                )
            checked.append(value)
        total = math.fsum(checked)
        if total <= 0 or not math.isfinite(total):
            raise AslRuntimeError(
                f"line {line}: {name} の重みの合計は"
                "正の有限の数値で書いてください"
            )
        return checked, total

    def _weighted_pick(
        self,
        items: list[object],
        checked: list[float],
        total: float,
    ) -> object:
        # 🎲 重み 0 の候補は選ばれない。合計へ割合を掛けた
        # 位置が落ちた区間の候補を返す。
        point = self._random_unit() * total
        running = 0.0
        for item, weight in zip(items, checked, strict=True):
            running += weight
            if point < running:
                return item
        # 🎲 丸めで末尾を超えたら、重みのある最後の候補。
        for item, weight in zip(
            reversed(items), reversed(checked), strict=True
        ):
            if weight > 0:
                return item
        raise AssertionError("unreachable")

    def _probability(
        self, value: object, line: int, name: str, label: str = "確率"
    ) -> float:
        # 🎲 確率は 0 から 1 までの有限の数値だけを受ける。
        result = self._finite_bound(value, line, name, label)
        if result < 0 or result > 1:
            raise AslRuntimeError(
                f"line {line}: {name} の{label}は 0 から 1 までで"
                "書いてください"
            )
        return result

    def _random_distribution_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🎲 分布まわりの組み込み。どれも同じ生成器の並びを
        # 使うので、seed で種を固定すれば再現できる。
        if name == "random_chance":
            probability = self._probability(values[0], line, name)
            # 🎲 確率 0 / 1 でも生成器は 1 手進める。
            return self._random_unit() < probability
        if name == "random_normal":
            mean = self._finite_bound(values[0], line, name, "平均")
            deviation = self._finite_bound(
                values[1], line, name, "標準偏差"
            )
            if deviation < 0:
                raise AslRuntimeError(
                    f"line {line}: random_normal の標準偏差は"
                    "0 以上で書いてください"
                )
            # 🎲 Box-Muller 法。標準偏差 0 でも 2 手進める。
            first = 1.0 - self._random_unit()
            second = self._random_unit()
            standard = math.sqrt(-2.0 * math.log(first)) * math.cos(
                2.0 * math.pi * second
            )
            result = mean + deviation * standard
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: random_normal の結果が"
                    "大きすぎます"
                )
            return result
        if name == "random_triangular":
            low = self._finite_bound(values[0], line, name, "下限")
            high = self._finite_bound(values[1], line, name, "上限")
            mode = (
                self._finite_bound(values[2], line, name, "最頻値")
                if len(values) == 3
                else (low + high) / 2.0
            )
            if low > high or mode < low or mode > high:
                raise AslRuntimeError(
                    f"line {line}: random_triangular は下限 <= "
                    "最頻値 <= 上限で書いてください"
                )
            width = high - low
            if not math.isfinite(width):
                raise AslRuntimeError(
                    f"line {line}: random_triangular の範囲が"
                    "大きすぎます"
                )
            unit = self._random_unit()
            if width == 0:
                return low
            split = (mode - low) / width
            if unit < split:
                return low + math.sqrt(
                    unit * width * (mode - low)
                )
            return high - math.sqrt(
                (1.0 - unit) * width * (high - mode)
            )
        if name == "random_exponential":
            mean = self._finite_bound(values[0], line, name, "平均")
            if mean <= 0:
                raise AslRuntimeError(
                    f"line {line}: random_exponential の平均は"
                    "正の数値で書いてください"
                )
            result = -mean * math.log(1.0 - self._random_unit())
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: random_exponential の結果が"
                    "大きすぎます"
                )
            return result
        if name == "random_poisson":
            average = self._finite_bound(
                values[0], line, name, "平均"
            )
            if average < 0 or average > 100:
                raise AslRuntimeError(
                    f"line {line}: random_poisson の平均は 0 から "
                    "100 までで書いてください"
                )
            # 🎲 平均 0 でも生成器は 1 手進める。
            if average == 0:
                self._random_unit()
                return 0
            limit = math.exp(-average)
            count = 0
            product = 1.0
            while True:
                product *= self._random_unit()
                if product <= limit:
                    return count
                count += 1
        if name == "random_binomial":
            trials = self._require_integer(
                values[0], line, name, "回数"
            )
            probability = self._probability(values[1], line, name)
            if trials < 0 or trials > 1000000:
                raise AslRuntimeError(
                    f"line {line}: random_binomial の回数は 0 から "
                    "1000000 までで書いてください"
                )
            # 🎲 回数 0 でも生成器は 1 手進める。
            if trials == 0:
                self._random_unit()
                return 0
            return sum(
                1
                for _ in range(trials)
                if self._random_unit() < probability
            )
        if name == "random_geometric":
            probability = self._probability(values[0], line, name)
            if probability == 0:
                raise AslRuntimeError(
                    f"line {line}: random_geometric の確率は"
                    "0 より大きく書いてください"
                )
            unit = self._random_unit()
            if probability == 1:
                return 1
            # 🎲 初めて成功するまでの回数（成功した回を含む）。
            return int(
                math.floor(
                    math.log(1.0 - unit)
                    / math.log(1.0 - probability)
                )
            ) + 1
        if name == "roll_dice":
            count = self._require_integer(
                values[0], line, name, "個数"
            )
            sides = self._require_integer(
                values[1], line, name, "面数"
            )
            if count < 0 or count > 10000:
                raise AslRuntimeError(
                    f"line {line}: roll_dice の個数は 0 から "
                    "10000 までで書いてください"
                )
            if sides < 1:
                raise AslRuntimeError(
                    f"line {line}: roll_dice の面数は 1 以上で"
                    "書いてください"
                )
            return [
                1 + self._random_below(sides)
                for _ in range(count)
            ]
        if name == "random_lottery":
            count = self._require_integer(
                values[0], line, name, "個数"
            )
            maximum = self._require_integer(
                values[1], line, name, "最大値"
            )
            if maximum < 1 or count < 0 or count > maximum:
                raise AslRuntimeError(
                    f"line {line}: random_lottery は最大値を 1 以上、"
                    "個数を 0 から最大値までで書いてください"
                )
            if maximum > 1000000:
                raise AslRuntimeError(
                    f"line {line}: random_lottery の最大値は "
                    "1000000 までで書いてください"
                )
            # 🎲 1 から最大値までを重複なしで引き、小さい順。
            positions = list(range(1, maximum + 1))
            for index in range(count):
                chosen = index + self._random_below(
                    maximum - index
                )
                positions[index], positions[chosen] = (
                    positions[chosen],
                    positions[index],
                )
            return sorted(positions[:count])
        if name == "random_lognormal":
            mean = self._finite_bound(values[0], line, name, "平均")
            deviation = self._finite_bound(
                values[1], line, name, "標準偏差"
            )
            if deviation < 0:
                raise AslRuntimeError(
                    f"line {line}: random_lognormal の標準偏差は"
                    "0 以上で書いてください"
                )
            # 🎲 対数を取ると平均・標準偏差の正規分布になる
            # 分布。標準偏差 0 でも生成器は進める。
            result = math.exp(
                mean + deviation * self._random_standard_normal()
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: random_lognormal の結果が"
                    "大きすぎます"
                )
            return result
        if name == "random_beta":
            alpha = self._finite_bound(values[0], line, name, "α")
            beta = self._finite_bound(values[1], line, name, "β")
            if alpha <= 0 or beta <= 0:
                raise AslRuntimeError(
                    f"line {line}: random_beta の α と β は"
                    "正の数値で書いてください"
                )
            # 🎲 0 から 1 までの分布。ガンマ分布の比で作る。
            first = self._random_gamma_shape(alpha)
            second = self._random_gamma_shape(beta)
            total = first + second
            if total <= 0 or not math.isfinite(total):
                raise AslRuntimeError(
                    f"line {line}: random_beta の結果が"
                    "大きすぎます"
                )
            return first / total
        if name == "random_gamma":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: random_gamma の形は正、尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 尺度 0 でも生成器は進めてから 0 を返す。
            result = self._random_gamma_shape(shape) * scale
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: random_gamma の結果が"
                    "大きすぎます"
                )
            return result
        if name == "random_weibull":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: random_weibull の形は正、尺度は "
                    "0 以上で書いてください"
                )
            result = scale * (
                -math.log(1.0 - self._random_unit())
            ) ** (1.0 / shape)
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: random_weibull の結果が"
                    "大きすぎます"
                )
            return result
        if name == "random_cauchy":
            location = self._finite_bound(
                values[0], line, name, "位置"
            )
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: random_cauchy の尺度は "
                    "0 以上で書いてください"
                )
            result = location + scale * math.tan(
                math.pi * (self._random_unit() - 0.5)
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: random_cauchy の結果が"
                    "大きすぎます"
                )
            return result
        if name == "random_laplace":
            location = self._finite_bound(
                values[0], line, name, "位置"
            )
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: random_laplace の尺度は "
                    "0 以上で書いてください"
                )
            unit = self._random_unit() - 0.5
            offset = (
                scale * math.log1p(2.0 * unit)
                if unit < 0
                else -scale * math.log1p(-2.0 * unit)
            )
            result = location + offset
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: random_laplace の結果が"
                    "大きすぎます"
                )
            return result
        if name == "random_negative_binomial":
            successes = self._require_integer(
                values[0], line, name, "成功回数"
            )
            probability = self._probability(values[1], line, name)
            if successes < 0 or successes > 1000000:
                raise AslRuntimeError(
                    f"line {line}: random_negative_binomial の"
                    "成功回数は 0 から 1000000 までで"
                    "書いてください"
                )
            if probability == 0:
                raise AslRuntimeError(
                    f"line {line}: random_negative_binomial の"
                    "確率は 0 より大きく書いてください"
                )
            # 🎲 成功回数 0 や確率 1 でも生成器は 1 手進める。
            # 戻り値は、指定回数成功するまでの失敗の回数。
            if successes == 0 or probability == 1:
                self._random_unit()
                return 0
            denominator = math.log(1.0 - probability)
            return sum(
                int(
                    math.floor(
                        math.log(1.0 - self._random_unit())
                        / denominator
                    )
                )
                for _ in range(successes)
            )
        if name == "random_hypergeometric":
            population = self._require_integer(
                values[0], line, name, "全体の個数"
            )
            successes = self._require_integer(
                values[1], line, name, "当たりの個数"
            )
            draws = self._require_integer(
                values[2], line, name, "引く個数"
            )
            if (
                population < 0
                or successes < 0
                or successes > population
                or draws < 0
                or draws > population
                or draws > 1000000
            ):
                raise AslRuntimeError(
                    f"line {line}: random_hypergeometric は全体の"
                    "個数を 0 以上、当たりと引く個数を 0 から"
                    "全体の個数まで（引く個数は 1000000 まで）で"
                    "書いてください"
                )
            # 🎲 戻さずに引いたときの当たりの個数。引くたびに
            # 残りの当たりの割合で判定する。
            remaining = population
            remaining_successes = successes
            found = 0
            for _ in range(draws):
                if (
                    self._random_unit() * remaining
                    < remaining_successes
                ):
                    found += 1
                    remaining_successes -= 1
                remaining -= 1
            return found
        if name in (
            "random_student_t",
            "random_chi_squared",
        ):
            degrees = self._finite_bound(
                values[0], line, name, "自由度"
            )
            if degrees <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の自由度は"
                    "正の数値で書いてください"
                )
            # 🎲 カイ二乗分布は形が自由度 / 2 のガンマ分布の
            # 2 倍。t 分布は標準正規分布をその平方根で割る。
            chi_squared = 2.0 * self._random_gamma_shape(
                degrees / 2.0
            )
            if name == "random_chi_squared":
                result = chi_squared
            else:
                denominator = math.sqrt(chi_squared / degrees)
                if denominator <= 0:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果が"
                        "大きすぎます"
                    )
                result = (
                    self._random_standard_normal() / denominator
                )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_f_distribution":
            first_degrees = self._finite_bound(
                values[0], line, name, "1 つ目の自由度"
            )
            second_degrees = self._finite_bound(
                values[1], line, name, "2 つ目の自由度"
            )
            if first_degrees <= 0 or second_degrees <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の自由度はどちらも"
                    "正の数値で書いてください"
                )
            # 🎲 自由度で割ったカイ二乗分布同士の比。
            first_chi = 2.0 * self._random_gamma_shape(
                first_degrees / 2.0
            )
            second_chi = 2.0 * self._random_gamma_shape(
                second_degrees / 2.0
            )
            if second_chi <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            result = (first_chi / first_degrees) / (
                second_chi / second_degrees
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_pareto":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は正、尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 尺度 0 でも生成器は進めてから 0 を返す。
            # 結果は尺度以上で、まれに大きな値が出る。
            result = scale / (1.0 - self._random_unit()) ** (
                1.0 / shape
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_rayleigh":
            scale = self._finite_bound(
                values[0], line, name, "尺度"
            )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の尺度は "
                    "0 以上で書いてください"
                )
            result = scale * math.sqrt(
                -2.0 * math.log(1.0 - self._random_unit())
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name in ("random_gumbel", "random_logistic"):
            location = self._finite_bound(
                values[0], line, name, "位置"
            )
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 0 の乱数は対数を取れないため引き直す
            # （尺度 0 でも生成器は進める）。
            unit = self._random_unit()
            while unit == 0:
                unit = self._random_unit()
            if name == "random_gumbel":
                result = location - scale * math.log(
                    -math.log(unit)
                )
            else:
                result = location + scale * math.log(
                    unit / (1.0 - unit)
                )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_beta_prime":
            alpha = self._finite_bound(values[0], line, name, "α")
            beta = self._finite_bound(values[1], line, name, "β")
            if alpha <= 0 or beta <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の α と β は"
                    "正の数値で書いてください"
                )
            # 🎲 ベータ分布の比の形で、0 以上で上限はない。
            # ガンマ分布同士の比で作る。
            first = self._random_gamma_shape(alpha)
            second = self._random_gamma_shape(beta)
            if second <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            result = first / second
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_burr":
            shape = self._finite_bound(values[0], line, name, "形")
            exponent = self._finite_bound(
                values[1], line, name, "指数"
            )
            if shape <= 0 or exponent <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形と指数は"
                    "正の数値で書いてください"
                )
            # 🎲 0 以上で、まれに大きな値が出る分布。
            result = (
                (1.0 - self._random_unit()) ** (-1.0 / exponent)
                - 1.0
            ) ** (1.0 / shape)
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_frechet":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は正、尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 0 の乱数は対数を取れないため引き直す
            # （尺度 0 でも生成器は進める）。
            unit = self._random_unit()
            while unit == 0:
                unit = self._random_unit()
            result = scale / (-math.log(unit)) ** (1.0 / shape)
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_gompertz":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形と尺度は"
                    "正の数値で書いてください"
                )
            # 🎲 0 以上で、時間がたつほど起こりやすくなる
            # 待ち時間の分布。
            result = math.log1p(
                -shape / scale * math.log(1.0 - self._random_unit())
            ) / shape
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_power":
            shape = self._finite_bound(values[0], line, name, "形")
            if shape <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は"
                    "正の数値で書いてください"
                )
            # 🎲 0 以上 1 未満で、形が大きいほど 1 に寄る。
            return self._random_unit() ** (1.0 / shape)
        if name == "random_von_mises":
            mean_angle = self._finite_bound(
                values[0], line, name, "平均の角度"
            )
            concentration = self._finite_bound(
                values[1], line, name, "集中度"
            )
            if concentration < 0 or concentration > 1000000:
                raise AslRuntimeError(
                    f"line {line}: {name} の集中度は 0 から "
                    "1000000 までで書いてください"
                )
            # 🎲 円の上の角度の分布。結果は -π より大きく
            # π 以下にそろえ、集中度 0 は一様な角度になる。
            if concentration == 0:
                angle = mean_angle + (
                    2.0 * self._random_unit() - 1.0
                ) * math.pi
            else:
                # 🎲 Best-Fisher 法で平均からのずれを作る。
                adjusted = 1.0 + math.sqrt(
                    1.0 + 4.0 * concentration**2
                )
                ratio = (
                    adjusted - math.sqrt(2.0 * adjusted)
                ) / (2.0 * concentration)
                radius = (1.0 + ratio**2) / (2.0 * ratio)
                while True:
                    cosine = math.cos(
                        math.pi * self._random_unit()
                    )
                    fraction = (1.0 + radius * cosine) / (
                        radius + cosine
                    )
                    check = concentration * (radius - fraction)
                    unit = self._random_unit()
                    if check * (2.0 - check) > unit or (
                        unit > 0
                        and math.log(check / unit) + 1.0 - check >= 0
                    ):
                        break
                sign = (
                    -1.0 if self._random_unit() < 0.5 else 1.0
                )
                angle = mean_angle + sign * math.acos(
                    max(-1.0, min(1.0, fraction))
                )
            result = math.atan2(math.sin(angle), math.cos(angle))
            if result == -math.pi:
                result = math.pi
            return result
        if name == "random_inverse_gaussian":
            mean = self._finite_bound(values[0], line, name, "平均")
            shape = self._finite_bound(values[1], line, name, "形")
            if mean <= 0 or shape <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の平均と形は"
                    "正の数値で書いてください"
                )
            # 🎲 0 より大きい待ち時間の分布（Wald 分布）。
            standard = self._random_standard_normal()
            squared = standard**2
            candidate = (
                mean
                + mean**2 * squared / (2.0 * shape)
                - mean
                / (2.0 * shape)
                * math.sqrt(
                    4.0 * mean * shape * squared
                    + mean**2 * squared**2
                )
            )
            if candidate <= 0 or not math.isfinite(candidate):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            if self._random_unit() <= mean / (mean + candidate):
                return candidate
            result = mean**2 / candidate
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_bernoulli":
            probability = self._probability(values[0], line, name)
            # 🎲 成功なら 1、失敗なら 0。確率 0 / 1 でも
            # 生成器は 1 手進める。
            return 1 if self._random_unit() < probability else 0
        if name == "random_rademacher":
            # 🎲 -1 と 1 を同じ確率で返す。
            return -1 if self._random_unit() < 0.5 else 1
        if name in (
            "random_half_normal",
            "random_half_cauchy",
            "random_maxwell",
        ):
            scale = self._finite_bound(
                values[0], line, name, "尺度"
            )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 どれも 0 以上で、尺度 0 でも生成器は進める。
            if name == "random_half_normal":
                # 🎲 正規分布の絶対値。
                result = scale * abs(
                    self._random_standard_normal()
                )
            elif name == "random_half_cauchy":
                # 🎲 まれに尺度よりずっと大きな値が出る。
                result = scale * math.tan(
                    math.pi / 2.0 * self._random_unit()
                )
            else:
                # 🎲 3 方向の正規分布の大きさ（速さの分布）。
                result = scale * math.sqrt(
                    sum(
                        self._random_standard_normal() ** 2
                        for _ in range(3)
                    )
                )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_nakagami":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は正、尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 2 乗するとガンマ分布になる 0 以上の分布。
            # 尺度 0 でも生成器は進める。
            result = scale * math.sqrt(
                self._random_gamma_shape(shape) / shape
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_rice":
            offset = self._finite_bound(
                values[0], line, name, "ずれ"
            )
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if offset < 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} のずれと尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 中心がずれた 2 方向の正規分布の大きさ。
            # ずれ 0 ならレイリー分布と同じ形になる。
            first = offset + scale * self._random_standard_normal()
            second = scale * self._random_standard_normal()
            result = math.hypot(first, second)
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_levy":
            location = self._finite_bound(
                values[0], line, name, "位置"
            )
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 位置以上で、まれに大きな値が出る分布。
            # 尺度 0 でも生成器は進める。
            standard = self._random_standard_normal()
            while standard == 0:
                standard = self._random_standard_normal()
            result = location + scale / standard**2
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_log_series":
            probability = self._finite_bound(
                values[0], line, name, "確率"
            )
            if probability < 0 or probability >= 1:
                raise AslRuntimeError(
                    f"line {line}: {name} の確率は 0 以上 "
                    "1 未満で書いてください"
                )
            # 🎲 1 以上の整数で、確率が大きいほど大きな値が
            # 出やすい。確率 0 でも生成器は 1 手進める。
            unit = self._random_unit()
            if probability == 0:
                return 1
            # 🎲 確率の累積を順に足して、乱数が落ちた位置の
            # 値を返す（項は前の項から作る）。
            factor = -1.0 / math.log1p(-probability)
            term = factor * probability
            total = term
            value = 1
            while unit >= total:
                value += 1
                if value > 10000000:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果が"
                        "大きすぎます"
                    )
                term *= probability * (value - 1) / value
                total += term
            return value
        if name == "random_zipf":
            exponent = self._finite_bound(
                values[0], line, name, "指数"
            )
            if exponent <= 1:
                raise AslRuntimeError(
                    f"line {line}: {name} の指数は 1 より大きい"
                    "数値で書いてください"
                )
            # 🎲 1 以上の整数で、小さい値ほど出やすい
            # （順位と頻度の関係の分布）。べき分布の候補を
            # 棄却法で選び直して作る。
            while True:
                candidate = (1.0 - self._random_unit()) ** (
                    -1.0 / (exponent - 1.0)
                )
                if not math.isfinite(candidate) or (
                    candidate > 1000000000000000
                ):
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果が"
                        "大きすぎます"
                    )
                value = int(candidate)
                accept = (1.0 - 2.0 ** (1.0 - exponent)) / (
                    value
                    * (
                        1.0
                        - (value / (value + 1.0))
                        ** (exponent - 1.0)
                    )
                )
                if self._random_unit() < accept:
                    return value
        if name == "random_kumaraswamy":
            alpha = self._finite_bound(values[0], line, name, "α")
            beta = self._finite_bound(values[1], line, name, "β")
            if alpha <= 0 or beta <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の α と β は"
                    "正の数値で書いてください"
                )
            # 🎲 0 以上 1 未満で、ベータ分布に似た形。
            # 逆関数が閉じた形で書けるので 1 手で作れる。
            return (
                1.0
                - (1.0 - self._random_unit()) ** (1.0 / beta)
            ) ** (1.0 / alpha)
        if name == "random_arcsine":
            low = self._finite_bound(values[0], line, name, "下限")
            high = self._finite_bound(values[1], line, name, "上限")
            if low > high:
                raise AslRuntimeError(
                    f"line {line}: {name} の下限は上限以下で"
                    "書いてください"
                )
            width = high - low
            if not math.isfinite(width):
                raise AslRuntimeError(
                    f"line {line}: {name} の範囲が大きすぎます"
                )
            # 🎲 両端に寄りやすい分布。下限と上限が同じでも
            # 生成器は 1 手進める。
            unit = self._random_unit()
            if width == 0:
                return low
            return low + width * math.sin(
                math.pi / 2.0 * unit
            ) ** 2
        if name == "random_wigner_semicircle":
            radius = self._finite_bound(
                values[0], line, name, "半径"
            )
            if radius < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の半径は "
                    "0 以上で書いてください"
                )
            # 🎲 -半径 から半径 までで、中央に寄る半円の形。
            # 半径 0 でも生成器は進める。
            while True:
                position = 2.0 * self._random_unit() - 1.0
                height = self._random_unit()
                if height**2 <= 1.0 - position**2:
                    return radius * position
        if name == "random_yule_simon":
            shape = self._finite_bound(values[0], line, name, "形")
            if shape <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は"
                    "正の数値で書いてください"
                )
            # 🎲 1 以上の整数で、小さい値ほど出やすい。
            # 確率の累積を順に足して、乱数が落ちた位置の
            # 値を返す（項は前の項から作る）。
            unit = self._random_unit()
            term = shape / (shape + 1.0)
            total = term
            value = 1
            while unit >= total:
                value += 1
                if value > 10000000:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果が"
                        "大きすぎます"
                    )
                term *= (value - 1) / (value + shape)
                total += term
            return value
        if name == "random_borel":
            mean = self._finite_bound(values[0], line, name, "平均")
            if mean < 0 or mean >= 1:
                raise AslRuntimeError(
                    f"line {line}: {name} の平均は 0 以上 "
                    "1 未満で書いてください"
                )
            # 🎲 1 以上の整数で、平均が大きいほど大きな値が
            # 出やすい。平均 0 でも生成器は 1 手進める。
            unit = self._random_unit()
            if mean == 0:
                return 1
            # 🎲 確率の累積を順に足して、乱数が落ちた位置の
            # 値を返す（項は前の項から作る）。
            term = math.exp(-mean)
            total = term
            value = 1
            while unit >= total:
                value += 1
                if value > 10000000:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果が"
                        "大きすぎます"
                    )
                term *= (
                    mean
                    * math.exp(-mean)
                    * (1.0 + 1.0 / (value - 1)) ** (value - 2)
                    if value > 2
                    else mean * math.exp(-mean)
                )
                total += term
            return value
        if name == "random_beta_binomial":
            trials = self._require_integer(
                values[0], line, name, "回数"
            )
            alpha = self._finite_bound(values[1], line, name, "α")
            beta = self._finite_bound(values[2], line, name, "β")
            if trials < 0 or trials > 1000000:
                raise AslRuntimeError(
                    f"line {line}: {name} の回数は 0 から "
                    "1000000 までで書いてください"
                )
            if alpha <= 0 or beta <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の α と β は"
                    "正の数値で書いてください"
                )
            # 🎲 成功確率そのものをベータ分布で決めてから
            # 二項分布で数えるので、ばらつきが大きくなる。
            first = self._random_gamma_shape(alpha)
            second = self._random_gamma_shape(beta)
            if first + second <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            probability = first / (first + second)
            return sum(
                1
                for _ in range(trials)
                if self._random_unit() < probability
            )
        if name == "random_zero_inflated_poisson":
            probability = self._probability(values[0], line, name)
            average = self._finite_bound(
                values[1], line, name, "平均"
            )
            if average < 0 or average > 100:
                raise AslRuntimeError(
                    f"line {line}: {name} の平均は 0 から "
                    "100 までで書いてください"
                )
            # 🎲 確率の分だけ余分に 0 が出るポアソン分布。
            # 0 に決まっても平均 0 でも生成器は進める。
            if self._random_unit() < probability:
                return 0
            if average == 0:
                self._random_unit()
                return 0
            limit = math.exp(-average)
            count = 0
            product = 1.0
            while True:
                product *= self._random_unit()
                if product <= limit:
                    return count
                count += 1
        if name == "random_truncated_normal":
            mean = self._finite_bound(values[0], line, name, "平均")
            deviation = self._finite_bound(
                values[1], line, name, "標準偏差"
            )
            low = self._finite_bound(values[2], line, name, "下限")
            high = self._finite_bound(values[3], line, name, "上限")
            if deviation <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の標準偏差は"
                    "正の数値で書いてください"
                )
            if low >= high:
                raise AslRuntimeError(
                    f"line {line}: {name} の下限は上限より"
                    "小さい数値で書いてください"
                )
            # 🎲 正規分布を下限から上限の範囲だけに切り取る。
            # 累積分布の範囲へ乱数を写し、二分法で戻す。
            unit = self._random_unit()
            low_z = (low - mean) / deviation
            high_z = (high - mean) / deviation
            if not (
                math.isfinite(low_z) and math.isfinite(high_z)
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} の範囲が大きすぎます"
                )
            low_cdf = 0.5 * (
                1.0 + math.erf(low_z / math.sqrt(2.0))
            )
            high_cdf = 0.5 * (
                1.0 + math.erf(high_z / math.sqrt(2.0))
            )
            if high_cdf <= low_cdf:
                raise AslRuntimeError(
                    f"line {line}: {name} の範囲が平均から"
                    "遠すぎます"
                )
            target = low_cdf + unit * (high_cdf - low_cdf)
            lower = low_z
            upper = high_z
            for _ in range(100):
                middle = (lower + upper) / 2.0
                cdf = 0.5 * (
                    1.0 + math.erf(middle / math.sqrt(2.0))
                )
                if cdf < target:
                    lower = middle
                else:
                    upper = middle
            result = mean + deviation * (lower + upper) / 2.0
            return max(low, min(high, result))
        if name == "random_erlang":
            shape = self._require_integer(
                values[0], line, name, "形"
            )
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape < 1 or shape > 10000:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は 1 から "
                    "10000 までの整数で書いてください"
                )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 指数分布を整数回足した待ち時間の分布で、
            # 形が整数のガンマ分布と同じ。尺度 0 でも
            # 生成器は進める。
            result = self._random_gamma_shape(float(shape)) * scale
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_inverse_gamma":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は正、尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 ガンマ分布の逆数に尺度を掛けた 0 以上の
            # 分布。まれに大きな値が出る。尺度 0 でも
            # 生成器は進める。
            drawn = self._random_gamma_shape(shape)
            if drawn <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            result = scale / drawn
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_lomax":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は正、尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 0 以上で、まれに大きな値が出る分布
            # （パレート分布を 0 から始まるようずらした形）。
            # 尺度 0 でも生成器は進める。
            result = scale * (
                (1.0 - self._random_unit()) ** (-1.0 / shape)
                - 1.0
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_hypsecant":
            location = self._finite_bound(
                values[0], line, name, "位置"
            )
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 位置を中心に対称で、正規分布より裾の重い
            # 分布。尺度 0 でも生成器は進める。
            unit = self._random_unit()
            while unit == 0:
                unit = self._random_unit()
            result = location + scale * (2.0 / math.pi) * math.log(
                math.tan(math.pi / 2.0 * unit)
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_half_logistic":
            scale = self._finite_bound(
                values[0], line, name, "尺度"
            )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 ロジスティック分布の絶対値にあたる 0 以上
            # の分布。尺度 0 でも生成器は進める。
            unit = self._random_unit()
            result = scale * math.log(
                (1.0 + unit) / (1.0 - unit)
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_reciprocal":
            low = self._finite_bound(values[0], line, name, "下限")
            high = self._finite_bound(values[1], line, name, "上限")
            if low <= 0 or low > high:
                raise AslRuntimeError(
                    f"line {line}: {name} は 0 より大きい下限から "
                    "上限までで書いてください"
                )
            # 🎲 対数を取ると一様になる分布で、倍率の
            # ばらつきに合う。下限と上限が同じでも
            # 生成器は 1 手進める。
            unit = self._random_unit()
            if low == high:
                return low
            result = low * (high / low) ** unit
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return min(high, max(low, result))
        if name == "random_skellam":
            first_mean = self._finite_bound(
                values[0], line, name, "1 つ目の平均"
            )
            second_mean = self._finite_bound(
                values[1], line, name, "2 つ目の平均"
            )
            if (
                first_mean < 0
                or first_mean > 100
                or second_mean < 0
                or second_mean > 100
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} の平均はどちらも "
                    "0 から 100 までで書いてください"
                )
            # 🎲 2 つのポアソン分布の差で、正にも負にも
            # なる整数。平均 0 でも生成器は進める。
            return self._random_poisson_count(
                first_mean
            ) - self._random_poisson_count(second_mean)
        if name == "random_sibuya":
            theta = self._finite_bound(
                values[0], line, name, "θ"
            )
            if theta <= 0 or theta > 1:
                raise AslRuntimeError(
                    f"line {line}: {name} の θ は 0 より大きく "
                    "1 以下で書いてください"
                )
            # 🎲 1 以上の整数で、小さい値ほど出やすい。
            # θ が 1 なら常に 1。確率の累積を順に足して、
            # 乱数が落ちた位置の値を返す（項は前の項から
            # 作る）。
            unit = self._random_unit()
            term = theta
            total = term
            value = 1
            while unit >= total:
                value += 1
                if value > 10000000:
                    raise AslRuntimeError(
                        f"line {line}: {name} の結果が"
                        "大きすぎます"
                    )
                term *= (value - 1 - theta) / value
                total += term
            return value
        if name == "random_chi":
            degrees = self._finite_bound(
                values[0], line, name, "自由度"
            )
            if degrees <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の自由度は"
                    "正の数値で書いてください"
                )
            # 🎲 カイ分布はカイ二乗分布の平方根で、0 以上の
            # 値になる。自由度が大きいほど大きな値が出やすい。
            result = math.sqrt(
                2.0 * self._random_gamma_shape(degrees / 2.0)
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_log_logistic":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は正、尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 対数を取るとロジスティック分布になる 0 以上
            # の分布。尺度 0 でも生成器は進める。
            unit = self._random_unit()
            while unit == 0:
                unit = self._random_unit()
            result = scale * (unit / (1.0 - unit)) ** (
                1.0 / shape
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_birnbaum_saunders":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は正、尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 疲労寿命の分布で、尺度を中心に 0 より大きい
            # 値になる。尺度 0 でも生成器は進める。
            half = shape * self._random_standard_normal() / 2.0
            result = scale * (half + math.sqrt(half**2 + 1.0)) ** 2
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_raised_cosine":
            location = self._finite_bound(
                values[0], line, name, "位置"
            )
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 位置を中心に尺度までの範囲だけに出る、山の
            # 形の分布。累積分布の逆を二分法で求める。
            # 尺度 0 でも生成器は進める。
            unit = self._random_unit()
            if scale == 0:
                return location
            lower = -1.0
            upper = 1.0
            for _ in range(100):
                middle = (lower + upper) / 2.0
                cdf = 0.5 * (
                    1.0
                    + middle
                    + math.sin(math.pi * middle) / math.pi
                )
                if cdf < unit:
                    lower = middle
                else:
                    upper = middle
            result = location + scale * (lower + upper) / 2.0
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return max(
                location - scale, min(location + scale, result)
            )
        if name == "random_continuous_bernoulli":
            probability = self._probability(values[0], line, name)
            # 🎲 0 から 1 までの連続値で、確率が大きいほど
            # 1 に寄る。確率 0 では 0、1 では 1、0.5 では
            # 一様になる。どの確率でも生成器は進める。
            unit = self._random_unit()
            if probability == 0:
                return 0.0
            if probability == 1:
                return 1.0
            if probability == 0.5:
                return unit
            result = math.log(
                1.0
                + unit
                * (2.0 * probability - 1.0)
                / (1.0 - probability)
            ) / math.log(probability / (1.0 - probability))
            return max(0.0, min(1.0, result))
        if name in ("random_irwin_hall", "random_bates"):
            count = self._require_integer(
                values[0], line, name, "個数"
            )
            if count < 1 or count > 10000:
                raise AslRuntimeError(
                    f"line {line}: {name} の個数は 1 から "
                    "10000 までの整数で書いてください"
                )
            # 🎲 一様な乱数を個数分足した合計（アーウィン・
            # ホール）と、その平均（ベイツ）。平均は 0 から
            # 1 までで、個数が多いほど 0.5 に寄る。
            total = math.fsum(
                self._random_unit() for _ in range(count)
            )
            if name == "random_bates":
                return total / count
            return total
        if name == "random_poisson_binomial":
            probabilities = self._require_list(
                values[0], line, name
            )
            if not probabilities:
                raise AslRuntimeError(
                    f"line {line}: {name} の確率は空でない"
                    "リストで書いてください"
                )
            if len(probabilities) > 1000000:
                raise AslRuntimeError(
                    f"line {line}: {name} の確率は "
                    "1000000 個までで書いてください"
                )
            checked = [
                self._probability(probability, line, name)
                for probability in probabilities
            ]
            # 🎲 確率の違う試行ごとに成功かどうかを決め、
            # 成功した回数を数える。確率 0 / 1 でも生成器は
            # 試行ごとに進める。
            return sum(
                1
                for probability in checked
                if self._random_unit() < probability
            )
        if name == "random_exponential_power":
            shape = self._finite_bound(values[0], line, name, "形")
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if shape <= 0 or scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の形は正、尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 指数べき分布（一般化正規分布）。形が 1 で
            # ラプラス分布、2 で正規分布に近い形になる。
            # 尺度 0 でも生成器は進める。
            magnitude = scale * self._random_gamma_shape(
                1.0 / shape
            ) ** (1.0 / shape)
            if self._random_unit() < 0.5:
                magnitude = -magnitude
            if not math.isfinite(magnitude):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return magnitude
        if name == "random_moyal":
            location = self._finite_bound(
                values[0], line, name, "位置"
            )
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            if scale < 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の尺度は "
                    "0 以上で書いてください"
                )
            # 🎲 モヤル分布。位置を中心に右へ長く伸びる。
            # 尺度 0 でも生成器は進める。
            unit = self._random_unit()
            while unit == 0:
                unit = self._random_unit()
            result = location - scale * math.log(
                -2.0 * math.log(unit)
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_asymmetric_laplace":
            location = self._finite_bound(
                values[0], line, name, "位置"
            )
            scale = self._finite_bound(
                values[1], line, name, "尺度"
            )
            skew = self._finite_bound(
                values[2], line, name, "偏り"
            )
            if scale < 0 or skew <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の尺度は 0 以上、"
                    "偏りは正の数値で書いてください"
                )
            # 🎲 非対称ラプラス分布。偏りが 1 で左右対称、
            # 大きいほど右へ、小さいほど左へ長く伸びる。
            # 2 つの指数分布の差で作る。尺度 0 でも生成器は
            # 進める。
            first = -math.log(1.0 - self._random_unit())
            second = -math.log(1.0 - self._random_unit())
            result = location + scale * (
                first / skew - skew * second
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return result
        if name == "random_hermite":
            first_mean = self._finite_bound(
                values[0], line, name, "1 つ目の平均"
            )
            second_mean = self._finite_bound(
                values[1], line, name, "2 つ目の平均"
            )
            if (
                first_mean < 0
                or first_mean > 100
                or second_mean < 0
                or second_mean > 100
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} の平均はどちらも "
                    "0 から 100 までで書いてください"
                )
            # 🎲 エルミート分布。ポアソン分布の値と、別の
            # ポアソン分布の値の 2 倍の合計で、0 以上の整数。
            return self._random_poisson_count(
                first_mean
            ) + 2 * self._random_poisson_count(second_mean)
        if name == "random_polya_aeppli":
            average = self._finite_bound(
                values[0], line, name, "平均"
            )
            probability = self._probability(values[1], line, name)
            if average < 0 or average > 100 or probability == 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の平均は 0 から 100 "
                    "まで、確率は 0 より大きく 1 以下で"
                    "書いてください"
                )
            # 🎲 ポーヤ・エップリ分布。まとまりの個数は
            # ポアソン分布で、まとまりごとの大きさは幾何
            # 分布（1 以上）。合計は 0 以上の整数。
            total = 0
            for _ in range(self._random_poisson_count(average)):
                size = 1
                while self._random_unit() >= probability:
                    size += 1
                    if size > 10000000:
                        raise AslRuntimeError(
                            f"line {line}: {name} の結果が"
                            "大きすぎます"
                        )
                total += size
            return total
        if name == "random_neyman_type_a":
            average = self._finite_bound(
                values[0], line, name, "平均"
            )
            inner = self._finite_bound(
                values[1], line, name, "内側の平均"
            )
            if (
                average < 0
                or average > 100
                or inner < 0
                or inner > 100
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} の平均と内側の平均は"
                    "どちらも 0 から 100 までで書いてください"
                )
            # 🎲 ネイマン A 型分布。まとまりの個数はポアソン
            # 分布で、まとまりごとの個数もポアソン分布。
            # 合計は 0 以上の整数。
            return sum(
                self._random_poisson_count(inner)
                for _ in range(
                    self._random_poisson_count(average)
                )
            )
        if name == "random_discrete_uniform":
            low = self._require_integer(
                values[0], line, name, "下限"
            )
            high = self._require_integer(
                values[1], line, name, "上限"
            )
            if low > high:
                raise AslRuntimeError(
                    f"line {line}: {name} の下限は上限以下で"
                    "書いてください"
                )
            if high - low >= 1 << 64:
                raise AslRuntimeError(
                    f"line {line}: {name} の範囲が大きすぎます"
                )
            # 🎲 下限と上限を含む整数を同じ確率で選ぶ。
            return low + self._random_below(high - low + 1)
        if name == "random_truncated_exponential":
            rate = self._finite_bound(values[0], line, name, "率")
            low = self._finite_bound(values[1], line, name, "下限")
            high = self._finite_bound(
                values[2], line, name, "上限"
            )
            if rate < 0 or low > high:
                raise AslRuntimeError(
                    f"line {line}: {name} の率は 0 以上、下限は"
                    "上限以下で書いてください"
                )
            # 🎲 下限から上限までの範囲だけに出る指数分布。
            # 率が 0 なら一様、下限と上限が同じならその値。
            # どちらでも生成器は進める。
            unit = self._random_unit()
            width = high - low
            if not math.isfinite(width):
                raise AslRuntimeError(
                    f"line {line}: {name} の範囲が大きすぎます"
                )
            if width == 0:
                return low
            if rate == 0:
                result = low + width * unit
            else:
                span = -math.expm1(-rate * width)
                result = low - math.log1p(-unit * span) / rate
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return max(low, min(high, result))
        if name == "random_multinomial":
            trials = self._require_integer(
                values[0], line, name, "回数"
            )
            probabilities = self._require_list(
                values[1], line, name
            )
            if trials < 0 or trials > 1000000:
                raise AslRuntimeError(
                    f"line {line}: {name} の回数は 0 から "
                    "1000000 までで書いてください"
                )
            if not probabilities:
                raise AslRuntimeError(
                    f"line {line}: {name} の確率は空でない"
                    "リストで書いてください"
                )
            checked_probabilities: list[float] = []
            for probability in probabilities:
                value = self._finite_bound(
                    probability, line, name, "確率"
                )
                if value < 0:
                    raise AslRuntimeError(
                        f"line {line}: {name} の確率は "
                        "0 以上で書いてください"
                    )
                checked_probabilities.append(value)
            total_probability = math.fsum(checked_probabilities)
            if total_probability <= 0 or not math.isfinite(
                total_probability
            ):
                raise AslRuntimeError(
                    f"line {line}: {name} の確率の合計は"
                    "正の有限の数値で書いてください"
                )
            # 🎲 確率は合計で割って割合に直すので、合計が
            # 1 でなくてもよい。戻り値は候補ごとの回数で、
            # 合計は回数と一致する。
            counts = [0] * len(checked_probabilities)
            for _ in range(trials):
                point = self._random_unit() * total_probability
                running = 0.0
                for index, probability in enumerate(
                    checked_probabilities
                ):
                    running += probability
                    if point < running:
                        counts[index] += 1
                        break
                else:
                    # 🎲 丸めで末尾を超えたら、確率のある
                    # 最後の候補に数える。
                    for index in range(
                        len(checked_probabilities) - 1, -1, -1
                    ):
                        if checked_probabilities[index] > 0:
                            counts[index] += 1
                            break
            return counts
        if name == "random_dirichlet":
            alphas = self._require_list(values[0], line, name)
            if not alphas:
                raise AslRuntimeError(
                    f"line {line}: {name} の α は空でない"
                    "リストで書いてください"
                )
            checked_alphas: list[float] = []
            for alpha in alphas:
                value = self._finite_bound(
                    alpha, line, name, "α"
                )
                if value <= 0:
                    raise AslRuntimeError(
                        f"line {line}: {name} の α は"
                        "正の数値で書いてください"
                    )
                checked_alphas.append(value)
            # 🎲 α ごとのガンマ分布の値を合計で割り、
            # 合計が 1 になる割合のリストにする。
            drawn = [
                self._random_gamma_shape(alpha)
                for alpha in checked_alphas
            ]
            total_drawn = math.fsum(drawn)
            if total_drawn <= 0 or not math.isfinite(total_drawn):
                raise AslRuntimeError(
                    f"line {line}: {name} の結果が大きすぎます"
                )
            return [value / total_drawn for value in drawn]
        # 🎲 random_walk は 0 から始めて、1 歩ごとに +1 / -1
        # した位置のリスト（開始位置は含めない）。
        steps = self._require_integer(values[0], line, name, "歩数")
        if steps < 0 or steps > 1000000:
            raise AslRuntimeError(
                f"line {line}: random_walk の歩数は 0 から "
                "1000000 までで書いてください"
            )
        position = 0
        walk: list[int] = []
        for _ in range(steps):
            position += 1 if self._random_unit() < 0.5 else -1
            walk.append(position)
        return walk

    def _random_poisson_count(self, average: float) -> int:
        # 🎲 平均 average のポアソン分布の個数。平均 0 でも
        # 生成器は 1 手進める（random_poisson と同じ流儀）。
        if average == 0:
            self._random_unit()
            return 0
        limit = math.exp(-average)
        count = 0
        product = 1.0
        while True:
            product *= self._random_unit()
            if product <= limit:
                return count
            count += 1

    def _random_standard_normal(self) -> float:
        # 🎲 Box-Muller 法で標準正規分布の値を 1 つ作る
        # （生成器は 2 手進める）。
        first = 1.0 - self._random_unit()
        second = self._random_unit()
        return math.sqrt(-2.0 * math.log(first)) * math.cos(
            2.0 * math.pi * second
        )

    def _random_gamma_shape(self, shape: float) -> float:
        # 🎲 形 shape・尺度 1 のガンマ分布（Marsaglia-Tsang 法）。
        # 形が 1 未満のときは、形+1 の結果へ乱数の累乗を掛ける。
        if shape < 1:
            return self._random_gamma_shape(shape + 1.0) * (
                1.0 - self._random_unit()
            ) ** (1.0 / shape)
        adjusted = shape - 1.0 / 3.0
        factor = 1.0 / math.sqrt(9.0 * adjusted)
        while True:
            standard = self._random_standard_normal()
            base = 1.0 + factor * standard
            if base <= 0:
                continue
            cubed = base**3
            unit = self._random_unit()
            if unit < 1.0 - 0.0331 * standard**4:
                return adjusted * cubed
            if math.log(1.0 - unit) < (
                0.5 * standard**2
                + adjusted * (1.0 - cubed + math.log(cubed))
            ):
                return adjusted * cubed

    @staticmethod
    def _finite_bound(
        value: object, line: int, name: str, label: str
    ) -> float:
        # 🎲 小数の乱数の下限・上限。数値でない・無限大・
        # 小数に直せないほど大きい値は日本語エラーにする。
        if not _is_number(value):
            raise AslRuntimeError(
                f"line {line}: {name} の{label}は数値で"
                "書いてください"
            )
        try:
            result = float(value)
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: {name} の{label}が大きすぎます"
            ) from None
        if not math.isfinite(result):
            raise AslRuntimeError(
                f"line {line}: {name} の{label}は有限の数値で"
                "書いてください"
            )
        return result

    def _random_unit(self) -> float:
        # 🎲 0 以上 1 未満の小数。生成器の上位 53 ビットを使い、
        # 小数の仮数部にちょうど収まる刻みにする。
        return (self._next_random() >> 11) * (1.0 / (1 << 53))

    def _numeric_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 数値まわりの組み込み。引数は数値だけを受け付け
        # （真偽値・文字列はエラー）、丸めの結果は整数で返す。
        if name in (
            "divide_trunc",
            "sign",
            "clamp",
            "between",
            "lerp",
            "inverse_lerp",
            "map_range",
            "gcd",
            "lcm",
            "is_even",
            "is_odd",
            "round_to",
        ):
            return self._number_expansion_builtin(name, values, line)
        if name in (
            "is_perfect_square",
            "is_perfect_cube",
            "integer_sqrt",
            "next_prime",
            "prev_prime",
            "prime_count",
            "to_base",
            "from_base",
            "digits_of",
            "from_digits",
            "simplify_fraction",
            "percent_to_fraction",
            "compound_percent",
            "is_triangular_number",
            "triangular_number",
            "combinations",
            "permutations",
            "totient",
            "divisor_count",
            "divisor_sum",
            "is_perfect_number",
            "digital_root",
            "reverse_digits",
            "is_palindrome_number",
            "fraction_to_percent",
            "percent_difference",
            "is_abundant_number",
            "is_deficient_number",
            "aliquot_sum",
            "mobius_function",
            "liouville_function",
            "integer_log2",
            "bit_count",
            "bit_length",
            "trailing_zeros",
            "one_bit_ratio",
            "percent_point_change",
            "percent_to_ratio",
            "remaining_percent",
            "is_fibonacci_number",
            "is_harshad_number",
            "is_armstrong_number",
            "is_squarefree",
            "fibonacci_number",
            "catalan_number",
            "double_factorial",
            "primorial",
            "partition_count",
            "ratio_to_percent",
            "percent_of_percent",
            "add_fractions",
            "multiply_fractions",
            "is_pentagonal_number",
            "is_hexagonal_number",
            "is_pronic_number",
            "pentagonal_number",
            "hexagonal_number",
            "lucas_number",
            "bell_number",
            "derangement_count",
            "subtract_fractions",
            "divide_fractions",
            "compare_fractions",
            "percent_to_per_mille",
            "per_mille_to_percent",
            "is_heptagonal_number",
            "is_octagonal_number",
            "is_sphenic_number",
            "heptagonal_number",
            "octagonal_number",
            "tetrahedral_number",
            "lazy_caterer_number",
            "cake_number",
            "percent_to_basis_points",
            "basis_points_to_percent",
            "ratio_to_per_mille",
            "per_mille_to_ratio",
            "per_mille_to_fraction",
            "is_nonagonal_number",
            "is_decagonal_number",
            "is_semiprime_number",
            "nonagonal_number",
            "decagonal_number",
            "square_pyramidal_number",
            "jacobsthal_number",
            "pell_number",
            "ratio_to_basis_points",
            "basis_points_to_ratio",
            "basis_points_to_fraction",
            "fraction_to_per_mille",
            "fraction_to_basis_points",
            "is_hendecagonal_number",
            "is_dodecagonal_number",
            "is_practical_number",
            "hendecagonal_number",
            "dodecagonal_number",
            "pentagonal_pyramidal_number",
            "jacobsthal_lucas_number",
            "pell_lucas_number",
            "ratio_to_parts_per_million",
            "parts_per_million_to_ratio",
            "percent_to_parts_per_million",
            "parts_per_million_to_percent",
            "fraction_to_parts_per_million",
        ):
            return self._integer_percent_builtin(name, values, line)
        if name in (
            "factorial",
            "is_prime",
            "divisors",
            "prime_factors",
            "digit_sum",
            "digit_count",
            "is_multiple_of",
            "is_coprime",
            "percent_of",
            "percent_change",
            "increase_by_percent",
            "decrease_by_percent",
            "is_perfect_square",
            "is_perfect_cube",
            "integer_sqrt",
            "next_prime",
            "prev_prime",
            "prime_count",
            "to_base",
            "from_base",
            "digits_of",
            "from_digits",
            "simplify_fraction",
            "percent_to_fraction",
            "compound_percent",
            "is_triangular_number",
            "triangular_number",
            "combinations",
            "permutations",
            "totient",
            "divisor_count",
            "divisor_sum",
            "is_perfect_number",
            "digital_root",
            "reverse_digits",
            "is_palindrome_number",
            "fraction_to_percent",
            "percent_difference",
        ):
            return self._number_expansion3_builtin(name, values, line)
        if name in ("min", "max"):
            left = self._require_number(values[0], line, name)
            right = self._require_number(values[1], line, name)
            # 🔢 どちらかをそのまま返すので、整数・小数の別は保たれる。
            if name == "min":
                return left if left <= right else right
            return left if left >= right else right
        if name == "power":
            base = self._require_number(values[0], line, name)
            exponent = self._require_number(values[1], line, name)
            return self._power(base, exponent, line)
        if name in ("pi", "e", "tau"):
            # 📐 定数は変数ではなく引数なしの組み込みで返す。
            # 同名のレシピ・変数を定義しても衝突しない。
            return {"pi": math.pi, "e": math.e, "tau": math.tau}[name]
        if name in (
            "sin",
            "cos",
            "tan",
            "asin",
            "acos",
            "atan",
            "atan2",
            "hypot",
            "degrees",
            "radians",
            "exp",
            "log",
            "log10",
            "log2",
        ):
            return self._math_builtin(name, values, line)

        value = self._require_number(values[0], line, name)
        if name == "abs":
            return abs(value)
        if name == "sqrt":
            if value < 0:
                raise AslRuntimeError(
                    f"line {line}: sqrt に負の数は渡せません"
                )
            try:
                return math.sqrt(value)
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 数値が大きすぎます"
                ) from None
        # 🔢 floor は小さい側、ceil は大きい側、trunc は 0 の側へ
        # 寄せる。round は四捨五入（0.5 は 0 から遠い側へ）。
        if isinstance(value, int):
            return value
        if not math.isfinite(value):
            raise AslRuntimeError(f"line {line}: 数値が大きすぎます")
        if name == "floor":
            return math.floor(value)
        if name == "ceil":
            return math.ceil(value)
        if name == "trunc":
            return math.trunc(value)
        return (
            math.floor(value + 0.5)
            if value >= 0
            else math.ceil(value - 0.5)
        )


    def _number_expansion_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 数値の拡充 2（Phase 35）。範囲の下限が上限より
        # 大きい形は、黙って入れ替えず日本語エラーにする。
        # 補間と範囲変換は範囲の外も同じ直線で伸ばす。
        if name == "divide_trunc":
            left = self._require_number(values[0], line, name)
            right = self._require_number(values[1], line, name)
            if right == 0:
                raise AslRuntimeError(
                    f"line {line}: 0 で割ることはできません"
                )
            if isinstance(left, int) and isinstance(right, int):
                quotient = abs(left) // abs(right)
                return -quotient if (left < 0) != (right < 0) else quotient
            try:
                quotient = float(left) / float(right)
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 数値が大きすぎます"
                ) from None
            if not math.isfinite(quotient):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return math.trunc(quotient)
        if name == "sign":
            value = self._require_number(values[0], line, name)
            if value > 0:
                return 1
            if value < 0:
                return -1
            return 0
        if name in ("clamp", "between"):
            value = self._require_number(values[0], line, name)
            lower = self._require_number(values[1], line, name)
            upper = self._require_number(values[2], line, name)
            if lower > upper:
                raise AslRuntimeError(
                    f"line {line}: {name} の下限は上限以下で"
                    "書いてください"
                )
            if name == "between":
                return lower <= value <= upper
            if value < lower:
                return lower
            if value > upper:
                return upper
            return value
        if name in ("lerp", "inverse_lerp"):
            start = self._finite_number(values[0], line, name)
            end = self._finite_number(values[1], line, name)
            third = self._finite_number(values[2], line, name)
            if name == "inverse_lerp" and start == end:
                raise AslRuntimeError(
                    f"line {line}: inverse_lerp の開始と終了は"
                    "違う数値で書いてください"
                )
            result = (
                start + (end - start) * third
                if name == "lerp"
                else (third - start) / (end - start)
            )
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        if name == "map_range":
            value, in_lower, in_upper, out_lower, out_upper = (
                self._finite_number(item, line, name) for item in values
            )
            if in_lower == in_upper:
                raise AslRuntimeError(
                    f"line {line}: map_range の変換前の下限と上限は"
                    "違う数値で書いてください"
                )
            result = out_lower + (value - in_lower) * (
                out_upper - out_lower
            ) / (in_upper - in_lower)
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        if name in ("gcd", "lcm"):
            left = self._require_integer(values[0], line, name, "1 つ目")
            right = self._require_integer(values[1], line, name, "2 つ目")
            divisor = math.gcd(left, right)
            if name == "gcd":
                return divisor
            if left == 0 or right == 0:
                return 0
            return abs(left // divisor * right)
        if name in ("is_even", "is_odd"):
            value = self._require_integer(values[0], line, name, "値")
            return value % 2 == 0 if name == "is_even" else value % 2 != 0
        # 🔢 round_to は小数点以下の桁数を指定する丸め。
        # 負の桁数は十の位・百の位などへの丸めになる。
        value = self._require_number(values[0], line, name)
        digits = self._require_integer(values[1], line, name, "桁数")
        if not -100 <= digits <= 100:
            raise AslRuntimeError(
                f"line {line}: round_to の桁数は -100 から 100 までで"
                "書いてください"
            )
        if isinstance(value, float) and not math.isfinite(value):
            raise AslRuntimeError(f"line {line}: 数値が大きすぎます")
        if isinstance(value, int) and digits >= 0:
            return value
        # 🔢 小数は表示と同じ十進の形から丸める（1.005 を
        # 2 桁にすると 1.01 になり、format とそろう）。
        decimal_value = (
            Decimal(value) if isinstance(value, int) else Decimal(str(value))
        )
        precision = max(
            50,
            len(decimal_value.as_tuple().digits) + abs(digits) + 10,
            decimal_value.adjusted() + abs(digits) + 10
            if decimal_value
            else 50,
        )
        with localcontext() as context:
            context.prec = precision
            rounded = decimal_value.quantize(
                Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP
            )
        if digits < 0:
            return int(rounded)
        result = float(rounded)
        if not math.isfinite(result):
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            )
        return result

    def _number_expansion3_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 数値の拡充 3（Phase 46）。整数まわりは整数値の
        # 小数も受け付け、割合まわりは有限の数値だけを扱う。
        if name in (
            "percent_of",
            "percent_change",
            "increase_by_percent",
            "decrease_by_percent",
        ):
            left = self._finite_number(values[0], line, name)
            right = self._finite_number(values[1], line, name)
            if name in ("percent_of", "percent_change") and left == 0:
                label = "全体" if name == "percent_of" else "もとの値"
                raise AslRuntimeError(
                    f"line {line}: {name} の{label}に 0 は"
                    "渡せません"
                )
            if name == "percent_of":
                result = right / left * 100
            elif name == "percent_change":
                result = (right - left) / abs(left) * 100
            elif name == "increase_by_percent":
                result = left * (1 + right / 100)
            else:
                result = left * (1 - right / 100)
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        if name in ("is_multiple_of", "is_coprime"):
            left = self._require_integer(values[0], line, name, "1 つ目")
            right = self._require_integer(values[1], line, name, "2 つ目")
            if name == "is_coprime":
                return math.gcd(left, right) == 1
            if right == 0:
                raise AslRuntimeError(
                    f"line {line}: is_multiple_of の 2 つ目に 0 は"
                    "渡せません"
                )
            return left % right == 0
        value = self._require_integer(values[0], line, name, "値")
        if name == "factorial":
            if not 0 <= value <= 1000:
                raise AslRuntimeError(
                    f"line {line}: factorial の値は 0 から 1000 までで"
                    "書いてください"
                )
            return math.factorial(value)
        if name == "is_prime":
            return self._is_prime(value)
        if name in ("digit_sum", "digit_count"):
            digits = str(abs(value))
            if name == "digit_count":
                return len(digits)
            return sum(int(digit) for digit in digits)
        # 🔢 約数と素因数は、試し割りが終わる範囲に限る。
        if name == "divisors":
            if value == 0 or abs(value) > 10**12:
                raise AslRuntimeError(
                    f"line {line}: divisors の値は 0 でない"
                    "1000000000000 以下の整数で書いてください"
                )
            target = abs(value)
            small: list[int] = []
            large: list[int] = []
            divisor = 1
            while divisor * divisor <= target:
                if target % divisor == 0:
                    small.append(divisor)
                    if divisor * divisor != target:
                        large.append(target // divisor)
                divisor += 1
            return small + large[::-1]
        # 🔢 prime_factors は重複も含めた素因数のリスト。
        # 1 は空のリスト、0 と負の数はエラーにする。
        if not 1 <= value <= 10**12:
            raise AslRuntimeError(
                f"line {line}: prime_factors の値は 1 から"
                "1000000000000 までで書いてください"
            )
        factors: list[int] = []
        rest = value
        divisor = 2
        while divisor * divisor <= rest:
            while rest % divisor == 0:
                factors.append(divisor)
                rest //= divisor
            divisor += 1 if divisor == 2 else 2
        if rest > 1:
            factors.append(rest)
        return factors

    def _integer_percent_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 整数と割合の拡充 2（Phase 57）。整数まわりは整数値の
        # 小数も受け付け、割合まわりは有限の数値だけを扱う。
        if name in (
            "is_abundant_number",
            "is_deficient_number",
            "aliquot_sum",
            "mobius_function",
            "liouville_function",
            "integer_log2",
            "bit_count",
            "bit_length",
            "trailing_zeros",
            "one_bit_ratio",
            "percent_point_change",
            "percent_to_ratio",
            "remaining_percent",
            "is_fibonacci_number",
            "is_harshad_number",
            "is_armstrong_number",
            "is_squarefree",
            "fibonacci_number",
            "catalan_number",
            "double_factorial",
            "primorial",
            "partition_count",
            "ratio_to_percent",
            "percent_of_percent",
            "add_fractions",
            "multiply_fractions",
            "is_pentagonal_number",
            "is_hexagonal_number",
            "is_pronic_number",
            "pentagonal_number",
            "hexagonal_number",
            "lucas_number",
            "bell_number",
            "derangement_count",
            "subtract_fractions",
            "divide_fractions",
            "compare_fractions",
            "percent_to_per_mille",
            "per_mille_to_percent",
            "is_heptagonal_number",
            "is_octagonal_number",
            "is_sphenic_number",
            "heptagonal_number",
            "octagonal_number",
            "tetrahedral_number",
            "lazy_caterer_number",
            "cake_number",
            "percent_to_basis_points",
            "basis_points_to_percent",
            "ratio_to_per_mille",
            "per_mille_to_ratio",
            "per_mille_to_fraction",
            "is_nonagonal_number",
            "is_decagonal_number",
            "is_semiprime_number",
            "nonagonal_number",
            "decagonal_number",
            "square_pyramidal_number",
            "jacobsthal_number",
            "pell_number",
            "ratio_to_basis_points",
            "basis_points_to_ratio",
            "basis_points_to_fraction",
            "fraction_to_per_mille",
            "fraction_to_basis_points",
            "is_hendecagonal_number",
            "is_dodecagonal_number",
            "is_practical_number",
            "hendecagonal_number",
            "dodecagonal_number",
            "pentagonal_pyramidal_number",
            "jacobsthal_lucas_number",
            "pell_lucas_number",
            "ratio_to_parts_per_million",
            "parts_per_million_to_ratio",
            "percent_to_parts_per_million",
            "parts_per_million_to_percent",
            "fraction_to_parts_per_million",
        ):
            return self._integer_percent4_builtin(name, values, line)
        if name in (
            "is_triangular_number",
            "triangular_number",
            "combinations",
            "permutations",
            "totient",
            "divisor_count",
            "divisor_sum",
            "is_perfect_number",
            "digital_root",
            "reverse_digits",
            "is_palindrome_number",
            "fraction_to_percent",
            "percent_difference",
        ):
            return self._integer_percent3_builtin(name, values, line)
        if name == "compound_percent":
            value = self._finite_number(values[0], line, name)
            percent = self._finite_number(values[1], line, name)
            times = self._require_integer(values[2], line, name, "回数")
            if not 0 <= times <= 100000:
                raise AslRuntimeError(
                    f"line {line}: compound_percent の回数は 0 から "
                    "100000 までで書いてください"
                )
            try:
                result = value * (1 + percent / 100) ** times
            except OverflowError:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                ) from None
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        if name == "percent_to_fraction":
            percent = self._finite_number(values[0], line, name)
            # 🔢 表示と同じ十進の形から分数に直す（12.5% は 1/8）。
            decimal_value = Decimal(str(percent)) / 100
            numerator, denominator = decimal_value.as_integer_ratio()
            divisor = math.gcd(numerator, denominator)
            return [numerator // divisor, denominator // divisor]
        if name == "from_base":
            text = self._require_string(values[0], line, name)
            base = self._require_base(values[1], line, name)
            return self._from_base_text(text, base, line)
        if name == "from_digits":
            digits = self._require_list(values[0], line, name)
            base = (
                self._require_base(values[1], line, name)
                if len(values) > 1
                else 10
            )
            if not digits:
                raise AslRuntimeError(
                    f"line {line}: from_digits のリストは空に"
                    "できません"
                )
            if len(digits) > 10000:
                raise AslRuntimeError(
                    f"line {line}: from_digits の桁は 10000 個までで"
                    "書いてください"
                )
            result = 0
            for digit in digits:
                value = self._require_integer(digit, line, name, "桁")
                if not 0 <= value < base:
                    raise AslRuntimeError(
                        f"line {line}: from_digits の桁は 0 から "
                        f"{base - 1} までで書いてください"
                    )
                result = result * base + value
            return result
        if name in ("to_base", "digits_of", "simplify_fraction"):
            left = self._require_integer(values[0], line, name, "1 つ目")
            if name == "simplify_fraction":
                right = self._require_integer(
                    values[1], line, name, "2 つ目"
                )
                if right == 0:
                    raise AslRuntimeError(
                        f"line {line}: simplify_fraction の分母に 0 は"
                        "渡せません"
                    )
                divisor = math.gcd(left, right)
                numerator = left // divisor
                denominator = right // divisor
                if denominator < 0:
                    numerator = -numerator
                    denominator = -denominator
                return [numerator, denominator]
            base = (
                self._require_base(values[1], line, name)
                if len(values) > 1
                else 10
            )
            digits = self._digits_in_base(abs(left), base)
            if name == "digits_of":
                return digits
            symbols = "0123456789abcdefghijklmnopqrstuvwxyz"
            text = "".join(symbols[digit] for digit in digits)
            return f"-{text}" if left < 0 else text
        value = self._require_integer(values[0], line, name, "値")
        if name == "is_perfect_square":
            if value < 0:
                return False
            root = math.isqrt(value)
            return root * root == value
        if name == "is_perfect_cube":
            root = self._integer_cbrt(abs(value))
            return root**3 == abs(value)
        if name == "integer_sqrt":
            if value < 0:
                raise AslRuntimeError(
                    f"line {line}: integer_sqrt の値は 0 以上で"
                    "書いてください"
                )
            return math.isqrt(value)
        if name == "prime_count":
            if not 0 <= value <= 10000000:
                raise AslRuntimeError(
                    f"line {line}: prime_count の値は 0 から "
                    "10000000 までで書いてください"
                )
            return self._prime_count(value)
        # 🔢 次・前の素数は、試し割りが終わる範囲に限る。
        if value > 10**12:
            raise AslRuntimeError(
                f"line {line}: {name} の値は 1000000000000 以下で"
                "書いてください"
            )
        if name == "next_prime":
            candidate = max(value + 1, 2)
            while not self._is_prime(candidate):
                candidate += 1
            return candidate
        candidate = value - 1
        while candidate >= 2 and not self._is_prime(candidate):
            candidate -= 1
        return candidate if candidate >= 2 else None

    def _integer_percent3_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 整数と割合の拡充 3（Phase 68）。判定・変換・計算。
        # 整数まわりは整数値の小数も受け付け、割合まわりは
        # 有限の数値だけを扱う決まりは Phase 46 / 57 と同じ。
        if name in ("fraction_to_percent", "percent_difference"):
            left = self._finite_number(values[0], line, name)
            right = self._finite_number(values[1], line, name)
            if name == "fraction_to_percent":
                if right == 0:
                    raise AslRuntimeError(
                        f"line {line}: fraction_to_percent の分母に "
                        "0 は渡せません"
                    )
                result = left / right * 100
            else:
                # 🔢 割合の差は、2 つの値の絶対値の平均で割る
                # （どちらを基準にしても同じ値になる）。
                average = (abs(left) + abs(right)) / 2
                if average == 0:
                    return 0.0
                result = abs(left - right) / average * 100
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        if name in ("combinations", "permutations"):
            total = self._require_integer(values[0], line, name, "全体")
            chosen = self._require_integer(
                values[1], line, name, "選ぶ個数"
            )
            if not 0 <= chosen <= total <= 1000:
                raise AslRuntimeError(
                    f"line {line}: {name} は全体を 0 から 1000 まで、"
                    "選ぶ個数を 0 から全体までで書いてください"
                )
            if name == "combinations":
                return math.comb(total, chosen)
            return math.perm(total, chosen)
        value = self._require_integer(values[0], line, name, "値")
        if name == "is_triangular_number":
            if value < 0:
                return False
            # 🔢 8n+1 が平方数かどうかで判定する（大きな整数
            # でも溢れない）。
            root = math.isqrt(8 * value + 1)
            return root * root == 8 * value + 1
        if name == "triangular_number":
            if not 0 <= value <= 1000000:
                raise AslRuntimeError(
                    f"line {line}: triangular_number の値は 0 から "
                    "1000000 までで書いてください"
                )
            return value * (value + 1) // 2
        if name == "digital_root":
            digits = str(abs(value))
            while len(digits) > 1:
                digits = str(sum(int(digit) for digit in digits))
            return int(digits)
        if name == "reverse_digits":
            reversed_text = str(abs(value))[::-1]
            result = int(reversed_text)
            return -result if value < 0 else result
        if name == "is_palindrome_number":
            if value < 0:
                return False
            text = str(value)
            return text == text[::-1]
        # 🔢 約数・完全数・互いに素な数の個数は、試し割りが
        # 終わる範囲に限る（divisors / prime_factors と同じ）。
        if name == "is_perfect_number":
            if value <= 0:
                return False
            if value > 10**12:
                raise AslRuntimeError(
                    f"line {line}: is_perfect_number の値は "
                    "1000000000000 以下で書いてください"
                )
            return self._divisor_sum(value) == 2 * value
        if name in ("divisor_count", "divisor_sum"):
            if value == 0 or abs(value) > 10**12:
                raise AslRuntimeError(
                    f"line {line}: {name} の値は 0 でない "
                    "1000000000000 以下の整数で書いてください"
                )
            target = abs(value)
            if name == "divisor_sum":
                return self._divisor_sum(target)
            count = 0
            divisor = 1
            while divisor * divisor <= target:
                if target % divisor == 0:
                    count += 1 if divisor * divisor == target else 2
                divisor += 1
            return count
        # 🔢 totient は 1 からその数までで互いに素な数の個数。
        if not 1 <= value <= 10**12:
            raise AslRuntimeError(
                f"line {line}: totient の値は 1 から "
                "1000000000000 までで書いてください"
            )
        result = value
        rest = value
        divisor = 2
        while divisor * divisor <= rest:
            if rest % divisor == 0:
                while rest % divisor == 0:
                    rest //= divisor
                result -= result // divisor
            divisor += 1 if divisor == 2 else 2
        if rest > 1:
            result -= result // rest
        return result

    def _integer_percent4_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 整数と割合の拡充 4（Phase 79）。数論、2 進数の桁、
        # 割合。整数まわりは整数値の小数も受け付け、割合まわりは
        # 有限の数値だけを扱う決まりは Phase 46 / 57 / 68 と同じ。
        if name in (
            "is_fibonacci_number",
            "is_harshad_number",
            "is_armstrong_number",
            "is_squarefree",
            "fibonacci_number",
            "catalan_number",
            "double_factorial",
            "primorial",
            "partition_count",
            "ratio_to_percent",
            "percent_of_percent",
            "add_fractions",
            "multiply_fractions",
        ):
            return self._integer_percent5_builtin(name, values, line)
        if name in (
            "is_pentagonal_number",
            "is_hexagonal_number",
            "is_pronic_number",
            "pentagonal_number",
            "hexagonal_number",
            "lucas_number",
            "bell_number",
            "derangement_count",
            "subtract_fractions",
            "divide_fractions",
            "compare_fractions",
            "percent_to_per_mille",
            "per_mille_to_percent",
            "is_heptagonal_number",
            "is_octagonal_number",
            "is_sphenic_number",
            "heptagonal_number",
            "octagonal_number",
            "tetrahedral_number",
            "lazy_caterer_number",
            "cake_number",
            "percent_to_basis_points",
            "basis_points_to_percent",
            "ratio_to_per_mille",
            "per_mille_to_ratio",
            "per_mille_to_fraction",
            "is_nonagonal_number",
            "is_decagonal_number",
            "is_semiprime_number",
            "nonagonal_number",
            "decagonal_number",
            "square_pyramidal_number",
            "jacobsthal_number",
            "pell_number",
            "ratio_to_basis_points",
            "basis_points_to_ratio",
            "basis_points_to_fraction",
            "fraction_to_per_mille",
            "fraction_to_basis_points",
            "is_hendecagonal_number",
            "is_dodecagonal_number",
            "is_practical_number",
            "hendecagonal_number",
            "dodecagonal_number",
            "pentagonal_pyramidal_number",
            "jacobsthal_lucas_number",
            "pell_lucas_number",
            "ratio_to_parts_per_million",
            "parts_per_million_to_ratio",
            "percent_to_parts_per_million",
            "parts_per_million_to_percent",
            "fraction_to_parts_per_million",
        ):
            return self._integer_percent6_builtin(name, values, line)
        if name == "percent_to_ratio":
            percent = self._finite_number(values[0], line, name)
            return percent / 100
        if name in ("percent_point_change", "remaining_percent"):
            left = self._finite_number(values[0], line, name)
            right = self._finite_number(values[1], line, name)
            if name == "percent_point_change":
                # 🔢 割合そのものの差（ポイント）で、変化率とは違う。
                result = right - left
            else:
                if right == 0:
                    raise AslRuntimeError(
                        f"line {line}: remaining_percent の全体に "
                        "0 は渡せません"
                    )
                result = (right - left) / right * 100
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        value = self._require_integer(values[0], line, name, "値")
        if name == "integer_log2":
            if value < 1:
                raise AslRuntimeError(
                    f"line {line}: integer_log2 の値は 1 以上で"
                    "書いてください"
                )
            # 🔢 2 の何乗まで収まるか（切り捨て）。大きな整数でも
            # 溢れないよう、2 進数の桁数から求める。
            return value.bit_length() - 1
        if name in ("bit_count", "bit_length", "one_bit_ratio"):
            # 🔢 符号は見ず、絶対値の 2 進数で数える。
            target = abs(value)
            if name == "bit_count":
                return target.bit_count()
            if name == "bit_length":
                return target.bit_length()
            if target == 0:
                return 0.0
            return target.bit_count() / target.bit_length()
        if name == "trailing_zeros":
            if value == 0:
                raise AslRuntimeError(
                    f"line {line}: trailing_zeros に 0 は渡せません"
                )
            target = abs(value)
            return (target & -target).bit_length() - 1
        # 🔢 約数の合計と素因数の個数は、試し割りが終わる範囲に
        # 限る（divisor_sum / totient と同じ）。
        if name in (
            "is_abundant_number",
            "is_deficient_number",
            "aliquot_sum",
        ):
            if name == "aliquot_sum":
                if value == 0 or abs(value) > 10**12:
                    raise AslRuntimeError(
                        f"line {line}: aliquot_sum の値は 0 でない "
                        "1000000000000 以下の整数で書いてください"
                    )
                # 🔢 自分自身を除く正の約数の合計（完全数なら
                # その数自身と等しくなる）。
                target = abs(value)
                return self._divisor_sum(target) - target
            if value <= 0:
                return False
            if value > 10**12:
                raise AslRuntimeError(
                    f"line {line}: {name} の値は "
                    "1000000000000 以下で書いてください"
                )
            proper = self._divisor_sum(value) - value
            if name == "is_abundant_number":
                return proper > value
            return proper < value
        # 🔢 メビウス関数とリウヴィル関数は 1 以上だけ。
        if not 1 <= value <= 10**12:
            raise AslRuntimeError(
                f"line {line}: {name} の値は 1 から "
                "1000000000000 までで書いてください"
            )
        rest = value
        divisor = 2
        distinct = 0
        total = 0
        while divisor * divisor <= rest:
            if rest % divisor == 0:
                distinct += 1
                while rest % divisor == 0:
                    rest //= divisor
                    total += 1
                    if name == "mobius_function" and total > distinct:
                        # 🔢 同じ素数を 2 回以上含めば 0。
                        return 0
            divisor += 1 if divisor == 2 else 2
        if rest > 1:
            distinct += 1
            total += 1
        if name == "mobius_function":
            return -1 if distinct % 2 else 1
        return -1 if total % 2 else 1

    def _integer_percent5_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 整数と割合の拡充 5（Phase 90）。判定、計算、割合と
        # 分数。整数まわりは整数値の小数も受け付け、割合まわりは
        # 有限の数値だけを扱う決まりは Phase 46 / 57 / 68 / 79 と同じ。
        if name in ("ratio_to_percent", "percent_of_percent"):
            left = self._finite_number(values[0], line, name)
            if name == "ratio_to_percent":
                # 🔢 percent_to_ratio の逆（0.125 は 12.5）。
                result = left * 100
            else:
                right = self._finite_number(values[1], line, name)
                # 🔢 割合の割合（50% の 20% は 10%）。
                result = left * right / 100
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        if name in ("add_fractions", "multiply_fractions"):
            numbers = [
                self._require_integer(value, line, name, f"{index} つ目")
                for index, value in enumerate(values, start=1)
            ]
            first_numerator, first_denominator = numbers[0], numbers[1]
            second_numerator, second_denominator = numbers[2], numbers[3]
            if first_denominator == 0 or second_denominator == 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の分母に 0 は渡せません"
                )
            if name == "add_fractions":
                numerator = (
                    first_numerator * second_denominator
                    + second_numerator * first_denominator
                )
                denominator = first_denominator * second_denominator
            else:
                numerator = first_numerator * second_numerator
                denominator = first_denominator * second_denominator
            # 🔢 simplify_fraction と同じく約分し、分母は正にそろえる。
            divisor = math.gcd(numerator, denominator)
            numerator //= divisor
            denominator //= divisor
            if denominator < 0:
                numerator = -numerator
                denominator = -denominator
            return [numerator, denominator]
        value = self._require_integer(values[0], line, name, "値")
        if name == "is_fibonacci_number":
            if value < 0:
                return False
            # 🔢 5n^2+4 か 5n^2-4 が平方数ならフィボナッチ数
            # （大きな整数でも溢れない）。
            for candidate in (5 * value * value + 4, 5 * value * value - 4):
                if candidate >= 0:
                    root = math.isqrt(candidate)
                    if root * root == candidate:
                        return True
            return False
        if name == "is_harshad_number":
            if value <= 0:
                return False
            return value % sum(int(digit) for digit in str(value)) == 0
        if name == "is_armstrong_number":
            if value < 0:
                return False
            digits = str(value)
            power = len(digits)
            return (
                sum(int(digit) ** power for digit in digits) == value
            )
        if name == "is_squarefree":
            if value == 0:
                return False
            if abs(value) > 10**12:
                raise AslRuntimeError(
                    f"line {line}: is_squarefree の値は絶対値が "
                    "1000000000000 以下で書いてください"
                )
            # 🔢 同じ素数を 2 回以上含まなければ平方因子を持たない
            # （メビウス関数が 0 でないことと同じ）。
            rest = abs(value)
            divisor = 2
            while divisor * divisor <= rest:
                if rest % divisor == 0:
                    rest //= divisor
                    if rest % divisor == 0:
                        return False
                divisor += 1 if divisor == 2 else 2
            return True
        # 🔢 数列の計算は、結果が大きくなりすぎない範囲に限る。
        limits = {
            "fibonacci_number": 10000,
            "catalan_number": 1000,
            "double_factorial": 1000,
            "primorial": 100,
            "partition_count": 500,
        }
        limit = limits[name]
        if not 0 <= value <= limit:
            raise AslRuntimeError(
                f"line {line}: {name} の値は 0 から {limit} までで"
                "書いてください"
            )
        if name == "fibonacci_number":
            # 🔢 0 番目を 0、1 番目を 1 とする。
            previous, current = 0, 1
            for _ in range(value):
                previous, current = current, previous + current
            return previous
        if name == "catalan_number":
            return math.comb(2 * value, value) // (value + 1)
        if name == "double_factorial":
            # 🔢 2 つ置きの積（0 と 1 はどちらも 1）。
            result = 1
            for factor in range(value, 1, -2):
                result *= factor
            return result
        if name == "primorial":
            # 🔢 その数以下の素数の積（2 未満なら空の積で 1）。
            result = 1
            for candidate in range(2, value + 1):
                if self._is_prime(candidate):
                    result *= candidate
            return result
        # 🔢 分割数は、大きさごとに分ける方法を数え上げる
        # （0 の分割は空の分け方の 1 通り）。
        counts = [0] * (value + 1)
        counts[0] = 1
        for part in range(1, value + 1):
            for total in range(part, value + 1):
                counts[total] += counts[total - part]
        return counts[value]

    def _integer_percent6_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 整数と割合の拡充 6（Phase 101）。判定、数列、割合と
        # 分数。整数まわりは整数値の小数も受け付け、割合まわりは
        # 有限の数値だけを扱う決まりは Phase 46 / 57 / 68 / 79 /
        # 90 と同じ。
        if name in (
            "is_heptagonal_number",
            "is_octagonal_number",
            "is_sphenic_number",
            "heptagonal_number",
            "octagonal_number",
            "tetrahedral_number",
            "lazy_caterer_number",
            "cake_number",
            "percent_to_basis_points",
            "basis_points_to_percent",
            "ratio_to_per_mille",
            "per_mille_to_ratio",
            "per_mille_to_fraction",
            "is_nonagonal_number",
            "is_decagonal_number",
            "is_semiprime_number",
            "nonagonal_number",
            "decagonal_number",
            "square_pyramidal_number",
            "jacobsthal_number",
            "pell_number",
            "ratio_to_basis_points",
            "basis_points_to_ratio",
            "basis_points_to_fraction",
            "fraction_to_per_mille",
            "fraction_to_basis_points",
            "is_hendecagonal_number",
            "is_dodecagonal_number",
            "is_practical_number",
            "hendecagonal_number",
            "dodecagonal_number",
            "pentagonal_pyramidal_number",
            "jacobsthal_lucas_number",
            "pell_lucas_number",
            "ratio_to_parts_per_million",
            "parts_per_million_to_ratio",
            "percent_to_parts_per_million",
            "parts_per_million_to_percent",
            "fraction_to_parts_per_million",
        ):
            return self._integer_percent7_builtin(name, values, line)
        if name in ("percent_to_per_mille", "per_mille_to_percent"):
            value = self._finite_number(values[0], line, name)
            # 🔢 パーミルは 1000 分率（12.5% は 125‰）。
            if name == "percent_to_per_mille":
                result = value * 10
            else:
                result = value / 10
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        if name in (
            "subtract_fractions",
            "divide_fractions",
            "compare_fractions",
        ):
            numbers = [
                self._require_integer(value, line, name, f"{index} つ目")
                for index, value in enumerate(values, start=1)
            ]
            first_numerator, first_denominator = numbers[0], numbers[1]
            second_numerator, second_denominator = numbers[2], numbers[3]
            if first_denominator == 0 or second_denominator == 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の分母に 0 は渡せません"
                )
            if name == "compare_fractions":
                # 🔢 分母の符号をそろえてから、たすき掛けで比べる
                # （小さいなら -1、等しいなら 0、大きいなら 1）。
                left = first_numerator * second_denominator
                right = second_numerator * first_denominator
                if first_denominator * second_denominator < 0:
                    left, right = right, left
                if left < right:
                    return -1
                return 1 if left > right else 0
            if name == "subtract_fractions":
                numerator = (
                    first_numerator * second_denominator
                    - second_numerator * first_denominator
                )
                denominator = first_denominator * second_denominator
            else:
                if second_numerator == 0:
                    raise AslRuntimeError(
                        f"line {line}: divide_fractions の割る分数の"
                        "分子に 0 は渡せません"
                    )
                numerator = first_numerator * second_denominator
                denominator = first_denominator * second_numerator
            # 🔢 simplify_fraction と同じく約分し、分母は正にそろえる。
            divisor = math.gcd(numerator, denominator)
            numerator //= divisor
            denominator //= divisor
            if denominator < 0:
                numerator = -numerator
                denominator = -denominator
            return [numerator, denominator]
        value = self._require_integer(values[0], line, name, "値")
        if name == "is_pentagonal_number":
            if value < 0:
                return False
            if value == 0:
                return True
            # 🔢 24n+1 が平方数で、その平方根を 6 で割った余りが
            # 5 なら五角数（大きな整数でも溢れない）。
            root = math.isqrt(24 * value + 1)
            return root * root == 24 * value + 1 and root % 6 == 5
        if name == "is_hexagonal_number":
            if value < 0:
                return False
            if value == 0:
                return True
            # 🔢 8n+1 が平方数で、その平方根を 4 で割った余りが
            # 3 なら六角数。
            root = math.isqrt(8 * value + 1)
            return root * root == 8 * value + 1 and root % 4 == 3
        if name == "is_pronic_number":
            if value < 0:
                return False
            # 🔢 4n+1 が平方数なら、連続する 2 整数の積。
            root = math.isqrt(4 * value + 1)
            return root * root == 4 * value + 1
        # 🔢 数列の計算は、結果が大きくなりすぎない範囲に限る。
        limits = {
            "pentagonal_number": 1000000,
            "hexagonal_number": 1000000,
            "lucas_number": 10000,
            "bell_number": 200,
            "derangement_count": 1000,
        }
        limit = limits[name]
        if not 0 <= value <= limit:
            raise AslRuntimeError(
                f"line {line}: {name} の値は 0 から {limit} までで"
                "書いてください"
            )
        if name == "pentagonal_number":
            # 🔢 0 番目を 0、1 番目を 1 とする五角数。
            return value * (3 * value - 1) // 2
        if name == "hexagonal_number":
            # 🔢 0 番目を 0、1 番目を 1 とする六角数。
            return value * (2 * value - 1)
        if name == "lucas_number":
            # 🔢 0 番目を 2、1 番目を 1 とし、フィボナッチ数と
            # 同じ足し方で進むリュカ数。
            previous, current = 2, 1
            for _ in range(value):
                previous, current = current, previous + current
            return previous
        if name == "bell_number":
            # 🔢 ベル数は、集合の分け方の総数（0 個は 1 通り）。
            # ベルの三角形を 1 行ずつ作って数える。
            row = [1]
            for _ in range(value):
                next_row = [row[-1]]
                for item in row:
                    next_row.append(next_row[-1] + item)
                row = next_row
            return row[0]
        # 🔢 完全順列の個数は、元の位置に 1 つも残らない
        # 並べ替えの数（0 個と 1 個はそれぞれ 1 通りと 0 通り）。
        previous, current = 1, 0
        if value == 0:
            return previous
        for count in range(2, value + 1):
            previous, current = current, (count - 1) * (
                current + previous
            )
        return current

    def _integer_percent7_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 整数と割合の拡充 7（Phase 112）。判定、数列、割合。
        # 整数まわりは整数値の小数も受け付け、割合まわりは
        # 有限の数値だけを扱う決まりは Phase 46 / 57 / 68 / 79 /
        # 90 / 101 と同じ。
        if name in (
            "is_nonagonal_number",
            "is_decagonal_number",
            "is_semiprime_number",
            "nonagonal_number",
            "decagonal_number",
            "square_pyramidal_number",
            "jacobsthal_number",
            "pell_number",
            "ratio_to_basis_points",
            "basis_points_to_ratio",
            "basis_points_to_fraction",
            "fraction_to_per_mille",
            "fraction_to_basis_points",
            "is_hendecagonal_number",
            "is_dodecagonal_number",
            "is_practical_number",
            "hendecagonal_number",
            "dodecagonal_number",
            "pentagonal_pyramidal_number",
            "jacobsthal_lucas_number",
            "pell_lucas_number",
            "ratio_to_parts_per_million",
            "parts_per_million_to_ratio",
            "percent_to_parts_per_million",
            "parts_per_million_to_percent",
            "fraction_to_parts_per_million",
        ):
            return self._integer_percent8_builtin(name, values, line)
        if name in (
            "percent_to_basis_points",
            "basis_points_to_percent",
            "ratio_to_per_mille",
            "per_mille_to_ratio",
            "per_mille_to_fraction",
        ):
            value = self._finite_number(values[0], line, name)
            if name == "per_mille_to_fraction":
                # 🔢 表示と同じ十進の形から分数に直す
                # （125‰ は 1/8）。percent_to_fraction と同じ。
                decimal_value = Decimal(str(value)) / 1000
                numerator, denominator = (
                    decimal_value.as_integer_ratio()
                )
                divisor = math.gcd(numerator, denominator)
                return [numerator // divisor, denominator // divisor]
            # 🔢 ベーシスポイントは 1% の 100 分の 1
            # （1.25% は 125）。パーミルは 1000 分率で、
            # 比 0.125 は 125‰ になる。
            if name == "percent_to_basis_points":
                result = value * 100
            elif name == "basis_points_to_percent":
                result = value / 100
            elif name == "ratio_to_per_mille":
                result = value * 1000
            else:
                result = value / 1000
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        value = self._require_integer(values[0], line, name, "値")
        if name == "is_heptagonal_number":
            if value < 0:
                return False
            if value == 0:
                return True
            # 🔢 40n+9 が平方数で、その平方根を 10 で割った
            # 余りが 7 なら七角数（大きな整数でも溢れない）。
            root = math.isqrt(40 * value + 9)
            return root * root == 40 * value + 9 and root % 10 == 7
        if name == "is_octagonal_number":
            if value < 0:
                return False
            if value == 0:
                return True
            # 🔢 12n+4 が平方数で、その平方根を 6 で割った
            # 余りが 4 なら八角数。
            root = math.isqrt(12 * value + 4)
            return root * root == 12 * value + 4 and root % 6 == 4
        if name == "is_sphenic_number":
            if value <= 0:
                return False
            if value > 10**12:
                raise AslRuntimeError(
                    f"line {line}: is_sphenic_number の値は "
                    "1000000000000 以下で書いてください"
                )
            # 🔢 異なる 3 つの素数の積なら楔数。同じ素数を
            # 2 回以上含む場合と、素因数が 3 個でない場合は
            # 違う（30 は 2×3×5 で楔数、60 は違う）。
            rest = value
            distinct = 0
            divisor = 2
            while divisor * divisor <= rest:
                if rest % divisor == 0:
                    distinct += 1
                    rest //= divisor
                    if rest % divisor == 0:
                        return False
                divisor += 1 if divisor == 2 else 2
            if rest > 1:
                distinct += 1
            return distinct == 3
        # 🔢 数列の計算は、結果が大きくなりすぎない範囲に限る。
        limits = {
            "heptagonal_number": 1000000,
            "octagonal_number": 1000000,
            "tetrahedral_number": 1000000,
            "lazy_caterer_number": 1000000,
            "cake_number": 1000000,
        }
        limit = limits[name]
        if not 0 <= value <= limit:
            raise AslRuntimeError(
                f"line {line}: {name} の値は 0 から {limit} までで"
                "書いてください"
            )
        if name == "heptagonal_number":
            # 🔢 0 番目を 0、1 番目を 1 とする七角数。
            return value * (5 * value - 3) // 2
        if name == "octagonal_number":
            # 🔢 0 番目を 0、1 番目を 1 とする八角数。
            return value * (3 * value - 2)
        if name == "tetrahedral_number":
            # 🔢 三角数を積み重ねた四面体数（0 番目は 0）。
            return value * (value + 1) * (value + 2) // 6
        if name == "lazy_caterer_number":
            # 🔢 円を直線で切ったときの最大の分け数
            # （切らないときは 1 つ）。
            return value * (value + 1) // 2 + 1
        # 🔢 球を平面で切ったときの最大の分け数
        # （切らないときは 1 つ）。
        return (value**3 + 5 * value + 6) // 6


    def _integer_percent8_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 整数と割合の拡充 8（Phase 123）。判定、数列、割合。
        # 整数まわりは整数値の小数も受け付け、割合まわりは
        # 有限の数値だけを扱う決まりは Phase 46 / 57 / 68 / 79 /
        # 90 / 101 / 112 と同じ。
        if name in (
            "is_hendecagonal_number",
            "is_dodecagonal_number",
            "is_practical_number",
            "hendecagonal_number",
            "dodecagonal_number",
            "pentagonal_pyramidal_number",
            "jacobsthal_lucas_number",
            "pell_lucas_number",
            "ratio_to_parts_per_million",
            "parts_per_million_to_ratio",
            "percent_to_parts_per_million",
            "parts_per_million_to_percent",
            "fraction_to_parts_per_million",
        ):
            return self._integer_percent9_builtin(name, values, line)
        if name in ("fraction_to_per_mille", "fraction_to_basis_points"):
            numerator = self._finite_number(values[0], line, name)
            denominator = self._finite_number(values[1], line, name)
            if denominator == 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の分母に 0 は渡せません"
                )
            # 🔢 分数をパーミル（1000 分率）やベーシスポイント
            # （1% の 100 分の 1）へ直す（1/8 は 125‰、1250）。
            scale = 1000 if name == "fraction_to_per_mille" else 10000
            result = numerator / denominator * scale
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        if name in (
            "ratio_to_basis_points",
            "basis_points_to_ratio",
            "basis_points_to_fraction",
        ):
            value = self._finite_number(values[0], line, name)
            if name == "basis_points_to_fraction":
                # 🔢 表示と同じ十進の形から分数に直す
                # （125 は 1/80）。per_mille_to_fraction と同じ。
                decimal_value = Decimal(str(value)) / 10000
                numerator, denominator = (
                    decimal_value.as_integer_ratio()
                )
                divisor = math.gcd(numerator, denominator)
                return [numerator // divisor, denominator // divisor]
            # 🔢 比 0.0125 は 125 ベーシスポイントになる。
            if name == "ratio_to_basis_points":
                result = value * 10000
            else:
                result = value / 10000
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        value = self._require_integer(values[0], line, name, "値")
        if name == "is_nonagonal_number":
            if value < 0:
                return False
            if value == 0:
                return True
            # 🔢 56n+25 が平方数で、その平方根に 5 を足すと
            # 14 で割り切れるなら九角数（大きな整数でも溢れない）。
            root = math.isqrt(56 * value + 25)
            return (
                root * root == 56 * value + 25
                and (root + 5) % 14 == 0
            )
        if name == "is_decagonal_number":
            if value < 0:
                return False
            if value == 0:
                return True
            # 🔢 16n+9 が平方数で、その平方根に 3 を足すと
            # 8 で割り切れるなら十角数。
            root = math.isqrt(16 * value + 9)
            return (
                root * root == 16 * value + 9
                and (root + 3) % 8 == 0
            )
        if name == "is_semiprime_number":
            if value <= 1:
                return False
            if value > 10**12:
                raise AslRuntimeError(
                    f"line {line}: is_semiprime_number の値は "
                    "1000000000000 以下で書いてください"
                )
            # 🔢 重複も数えた素因数がちょうど 2 個なら半素数
            # （4 は 2×2、6 は 2×3 で半素数、8 や 30 は違う）。
            rest = value
            factors = 0
            divisor = 2
            while divisor * divisor <= rest:
                while rest % divisor == 0:
                    factors += 1
                    rest //= divisor
                    if factors > 2:
                        return False
                divisor += 1 if divisor == 2 else 2
            if rest > 1:
                factors += 1
            return factors == 2
        # 🔢 数列の計算は、結果が大きくなりすぎない範囲に限る。
        limits = {
            "nonagonal_number": 1000000,
            "decagonal_number": 1000000,
            "square_pyramidal_number": 1000000,
            "jacobsthal_number": 10000,
            "pell_number": 10000,
        }
        limit = limits[name]
        if not 0 <= value <= limit:
            raise AslRuntimeError(
                f"line {line}: {name} の値は 0 から {limit} までで"
                "書いてください"
            )
        if name == "nonagonal_number":
            # 🔢 0 番目を 0、1 番目を 1 とする九角数。
            return value * (7 * value - 5) // 2
        if name == "decagonal_number":
            # 🔢 0 番目を 0、1 番目を 1 とする十角数。
            return value * (4 * value - 3)
        if name == "square_pyramidal_number":
            # 🔢 四角い底を積み重ねた四角錐数（0 番目は 0）。
            return value * (value + 1) * (2 * value + 1) // 6
        if name == "jacobsthal_number":
            # 🔢 0 番目を 0、1 番目を 1 とし、前の値と
            # 2 つ前の値の 2 倍を足して進むヤコブスタール数。
            previous, current = 0, 1
            for _ in range(value):
                previous, current = current, current + 2 * previous
            return previous
        # 🔢 0 番目を 0、1 番目を 1 とし、前の値の 2 倍と
        # 2 つ前の値を足して進むペル数。
        previous, current = 0, 1
        for _ in range(value):
            previous, current = current, 2 * current + previous
        return previous

    def _integer_percent9_builtin(
        self, name: str, values: list[object], line: int
    ) -> object:
        # 🔢 整数と割合の拡充 9（Phase 134）。判定、数列、割合。
        # 整数まわりは整数値の小数も受け付け、割合まわりは
        # 有限の数値だけを扱う決まりは Phase 46 / 57 / 68 / 79 /
        # 90 / 101 / 112 / 123 と同じ。
        if name == "fraction_to_parts_per_million":
            numerator = self._finite_number(values[0], line, name)
            denominator = self._finite_number(values[1], line, name)
            if denominator == 0:
                raise AslRuntimeError(
                    f"line {line}: {name} の分母に 0 は渡せません"
                )
            # 🔢 分数を ppm（100 万分の 1 単位）へ直す
            # （1/8000 は 125 ppm）。
            result = numerator / denominator * 1000000
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        if name in (
            "ratio_to_parts_per_million",
            "parts_per_million_to_ratio",
            "percent_to_parts_per_million",
            "parts_per_million_to_percent",
        ):
            value = self._finite_number(values[0], line, name)
            # 🔢 ppm は 100 万分の 1 単位で、比 0.000125 や
            # 0.0125% はどちらも 125 ppm になる。
            if name == "ratio_to_parts_per_million":
                result = value * 1000000
            elif name == "parts_per_million_to_ratio":
                result = value / 1000000
            elif name == "percent_to_parts_per_million":
                result = value * 10000
            else:
                result = value / 10000
            if not math.isfinite(result):
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return result
        value = self._require_integer(values[0], line, name, "値")
        if name == "is_hendecagonal_number":
            if value < 0:
                return False
            if value == 0:
                return True
            # 🔢 72n+49 が平方数で、その平方根に 7 を足すと
            # 18 で割り切れるなら十一角数（大きな整数でも
            # 溢れない）。
            root = math.isqrt(72 * value + 49)
            return (
                root * root == 72 * value + 49
                and (root + 7) % 18 == 0
            )
        if name == "is_dodecagonal_number":
            if value < 0:
                return False
            if value == 0:
                return True
            # 🔢 5n+4 が平方数で、その平方根に 2 を足すと
            # 5 で割り切れるなら十二角数。
            root = math.isqrt(5 * value + 4)
            return (
                root * root == 5 * value + 4
                and (root + 2) % 5 == 0
            )
        if name == "is_practical_number":
            if value <= 0:
                return False
            if value > 10**12:
                raise AslRuntimeError(
                    f"line {line}: is_practical_number の値は "
                    "1000000000000 以下で書いてください"
                )
            # 🔢 実用数は、自分より小さい正の整数がどれも
            # 異なる約数の和で書ける数（1、2、4、6、8、12 など）。
            # 素因数を小さい順に見て、次の素数がそれまでの
            # 約数の合計に 1 を足した値以下なら実用数になる。
            rest = value
            divisor_sum = 1
            divisor = 2
            while divisor * divisor <= rest:
                if rest % divisor == 0:
                    if divisor > divisor_sum + 1:
                        return False
                    power_sum = 1
                    power = 1
                    while rest % divisor == 0:
                        rest //= divisor
                        power *= divisor
                        power_sum += power
                    divisor_sum *= power_sum
                divisor += 1 if divisor == 2 else 2
            if rest > 1 and rest > divisor_sum + 1:
                return False
            return True
        # 🔢 数列の計算は、結果が大きくなりすぎない範囲に限る。
        limits = {
            "hendecagonal_number": 1000000,
            "dodecagonal_number": 1000000,
            "pentagonal_pyramidal_number": 1000000,
            "jacobsthal_lucas_number": 10000,
            "pell_lucas_number": 10000,
        }
        limit = limits[name]
        if not 0 <= value <= limit:
            raise AslRuntimeError(
                f"line {line}: {name} の値は 0 から {limit} までで"
                "書いてください"
            )
        if name == "hendecagonal_number":
            # 🔢 0 番目を 0、1 番目を 1 とする十一角数。
            return value * (9 * value - 7) // 2
        if name == "dodecagonal_number":
            # 🔢 0 番目を 0、1 番目を 1 とする十二角数。
            return value * (5 * value - 4)
        if name == "pentagonal_pyramidal_number":
            # 🔢 五角数を積み重ねた五角錐数（0 番目は 0）。
            return value * value * (value + 1) // 2
        if name == "jacobsthal_lucas_number":
            # 🔢 0 番目を 2、1 番目を 1 とし、前の値と
            # 2 つ前の値の 2 倍を足して進む
            # ヤコブスタール・リュカ数。
            previous, current = 2, 1
            for _ in range(value):
                previous, current = current, current + 2 * previous
            return previous
        # 🔢 0 番目も 1 番目も 2 とし、前の値の 2 倍と
        # 2 つ前の値を足して進むペル・リュカ数。
        previous, current = 2, 2
        for _ in range(value):
            previous, current = current, 2 * current + previous
        return previous

    @staticmethod
    def _divisor_sum(target: int) -> int:
        # 🔢 正の約数の合計（その数自身も含む）。
        total = 0
        divisor = 1
        while divisor * divisor <= target:
            if target % divisor == 0:
                total += divisor
                if divisor * divisor != target:
                    total += target // divisor
            divisor += 1
        return total

    def _require_base(self, value: object, line: int, name: str) -> int:
        # 🔢 進数は 2 から 36 まで（数字と英小文字で書ける範囲）。
        base = self._require_integer(value, line, name, "進数")
        if not 2 <= base <= 36:
            raise AslRuntimeError(
                f"line {line}: {name} の進数は 2 から 36 までで"
                "書いてください"
            )
        return base

    @staticmethod
    def _digits_in_base(value: int, base: int) -> list[int]:
        # 🔢 0 以上の整数を、大きい桁から並べたリストにする。
        if value == 0:
            return [0]
        digits: list[int] = []
        while value > 0:
            digits.append(value % base)
            value //= base
        return digits[::-1]

    @staticmethod
    def _from_base_text(text: str, base: int, line: int) -> int:
        # 🔢 符号（任意）＋数字・英字だけを受け付け、接頭辞や
        # 空白、下線入りは受け付けない。英字は大文字も可。
        body = text[1:] if text[:1] in ("+", "-") else text
        if not body or len(body) > 10000:
            raise AslRuntimeError(
                f"line {line}: from_base の文字列は 1 文字から "
                "10000 文字までの数字・英字で書いてください"
            )
        result = 0
        for character in body:
            if "0" <= character <= "9":
                digit = ord(character) - ord("0")
            elif "a" <= character <= "z":
                digit = ord(character) - ord("a") + 10
            elif "A" <= character <= "Z":
                digit = ord(character) - ord("A") + 10
            else:
                digit = base
            if digit >= base:
                raise AslRuntimeError(
                    f"line {line}: from_base の文字列に {base} 進数で"
                    "使えない文字があります"
                )
            result = result * base + digit
        return -result if text[:1] == "-" else result

    @staticmethod
    def _prime_count(limit: int) -> int:
        # 🔢 エラトステネスのふるいで limit 以下の素数を数える。
        if limit < 2:
            return 0
        sieve = bytearray(b"\x01") * (limit + 1)
        sieve[0:2] = b"\x00\x00"
        for candidate in range(2, math.isqrt(limit) + 1):
            if sieve[candidate]:
                step = candidate
                start = candidate * candidate
                sieve[start : limit + 1 : step] = b"\x00" * (
                    (limit - start) // step + 1
                )
        return sum(sieve)

    @staticmethod
    def _integer_cbrt(value: int) -> int:
        # 🔢 0 以上の整数の三乗根の切り捨て。大きな整数でも
        # 溢れないよう、整数のままニュートン法で求める。
        if value == 0:
            return 0
        root = 1 << ((value.bit_length() + 2) // 3)
        while True:
            next_root = (2 * root + value // (root * root)) // 3
            if next_root >= root:
                return root
            root = next_root

    @staticmethod
    def _is_prime(value: int) -> bool:
        # 🔢 素数判定。2 未満は素数でない。大きな整数でも
        # 終わるよう、決定的な Miller-Rabin 法を使う。
        if value < 2:
            return False
        small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
        for prime in small_primes:
            if value % prime == 0:
                return value == prime
        odd_part = value - 1
        shifts = 0
        while odd_part % 2 == 0:
            odd_part //= 2
            shifts += 1
        # 🔢 2^64 未満で決定的になる底の組。もっと大きい
        # 整数では小さい素数を底に足して誤判定を避ける。
        for base in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
            if base % value == 0:
                continue
            result = pow(base, odd_part, value)
            if result in (1, value - 1):
                continue
            for _ in range(shifts - 1):
                result = result * result % value
                if result == value - 1:
                    break
            else:
                return False
        return True

    def _math_builtin(
        self, name: str, values: list[object], line: int
    ) -> float:
        # 📐 三角関数・指数・対数。角度はラジアンで、結果は小数。
        # 定義域の外・大きすぎる入力や結果は、行番号付きの
        # 日本語エラーにする（try / rescue で受け止められる）。
        numbers = [
            self._finite_number(value, line, name) for value in values
        ]
        if name in ("asin", "acos") and not -1 <= numbers[0] <= 1:
            raise AslRuntimeError(
                f"line {line}: {name} に渡せるのは -1 から 1 までです"
            )
        if name in ("log", "log10", "log2"):
            if numbers[0] <= 0:
                raise AslRuntimeError(
                    f"line {line}: {name} に渡せるのは正の数だけです"
                )
            if name == "log" and len(numbers) == 2 and (
                numbers[1] <= 0 or numbers[1] == 1
            ):
                raise AslRuntimeError(
                    f"line {line}: log の底は 1 でない正の数で"
                    "書いてください"
                )
        functions = {
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "asin": math.asin,
            "acos": math.acos,
            "atan": math.atan,
            "atan2": math.atan2,
            "hypot": math.hypot,
            "degrees": math.degrees,
            "radians": math.radians,
            "exp": math.exp,
            "log": math.log,
            "log10": math.log10,
            "log2": math.log2,
        }
        try:
            result = functions[name](*numbers)
        except (OverflowError, ValueError):
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None
        if not math.isfinite(result):
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            )
        return result

    def _finite_number(
        self, value: object, line: int, name: str
    ) -> float:
        # 📐 小数へ直してから計算する。巨大な整数や無限大は
        # そのまま渡さず、日本語エラーにする。
        number = self._require_number(value, line, name)
        try:
            result = float(number)
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 数値が大きすぎます"
            ) from None
        if not math.isfinite(result):
            raise AslRuntimeError(f"line {line}: 数値が大きすぎます")
        return result

    @staticmethod
    def _power(
        base: int | float, exponent: int | float, line: int
    ) -> int | float:
        # 🔢 整数同士で指数が 0 以上なら整数のまま返す。それ以外は
        # 小数で計算し、負の数の小数乗のような複素数になる形と
        # 0 の負の累乗は日本語エラーにする。
        if (
            isinstance(base, int)
            and isinstance(exponent, int)
            and exponent >= 0
        ):
            # ⚠️ 巨大な累乗で止まらないよう、桁数の見積もりで弾く。
            if abs(base) > 1 and exponent * math.log10(abs(base)) > 10000:
                raise AslRuntimeError(
                    f"line {line}: 計算結果が大きすぎます"
                )
            return base**exponent
        if base == 0 and exponent < 0:
            raise AslRuntimeError(
                f"line {line}: 0 を負の数で累乗することはできません"
            )
        if base < 0 and not (
            isinstance(exponent, int) or exponent.is_integer()
        ):
            raise AslRuntimeError(
                f"line {line}: 負の数を小数で累乗することはできません"
            )
        try:
            result = float(base) ** float(exponent)
        except OverflowError:
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None
        if not math.isfinite(result):
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            )
        return result

    def _random_below(self, count: int) -> int:
        # 🎲 0 以上 count 未満の整数。偏りが出ないよう、範囲に
        # 収まらない値は捨てて引き直す（棄却サンプリング）。
        if count == 1:
            # 🎲 候補が 1 つでも生成器は 1 手進める
            # （呼び出しの回数と並びの対応をそろえる）。
            self._next_random()
            return 0
        limit = (1 << 64) - ((1 << 64) % count)
        while True:
            value = self._next_random()
            if value < limit:
                return value % count

    def _next_random(self) -> int:
        # 🎲 SplitMix64 の 1 手。状態を進めて 64 ビットの値を返す。
        self._random_state = (
            self._random_state + 0x9E3779B97F4A7C15
        ) & _MASK64
        value = self._random_state
        value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
        value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & _MASK64
        return value ^ (value >> 31)

    @staticmethod
    def _case_words(text: str) -> list[str]:
        # 🔤 識別子形式への変換で使う単語分け。文字と十進数字
        # 以外は区切りとし、大文字で始まる単語の境目でも分ける
        # （eggMilk は egg と Milk、HTTPServer は HTTP と
        # Server）。数字は前後の単語に付けたままにする。
        words: list[str] = []
        current: list[str] = []
        for index, char in enumerate(text):
            category = unicodedata.category(char)
            if not (category.startswith("L") or category == "Nd"):
                if current:
                    words.append("".join(current))
                    current = []
                continue
            if current and category.startswith("Lu"):
                previous = current[-1]
                following = text[index + 1 : index + 2]
                if (
                    unicodedata.category(previous).startswith("Ll")
                    or unicodedata.category(previous) == "Nd"
                    or (
                        unicodedata.category(previous).startswith("Lu")
                        and following
                        and unicodedata.category(following).startswith(
                            "Ll"
                        )
                    )
                ):
                    words.append("".join(current))
                    current = []
            current.append(char)
        if current:
            words.append("".join(current))
        return words

    @staticmethod
    def _split_lines(text: str) -> list[str]:
        # 🔤 改行は LF / CRLF / CR のどれでも行の区切りにする。
        # 最後の改行の後ろに空の行は作らず、空の文字列は
        # 0 行として扱う。途中の空行はそのまま残す。
        if not text:
            return []
        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        lines = normalized.split("\n")
        if normalized.endswith("\n"):
            lines.pop()
        return lines

    @classmethod
    def _dedent_lines(cls, text: str) -> str:
        # 🔤 空でない行に共通する先頭の空白（半角空白・タブ・
        # 全角空白）を取り除く。空白だけの行は空の行にする。
        # 改行は LF にそろえ、最後の改行は付けない
        # （split_lines と同じ分け方）。空の文字列はそのまま。
        lines = cls._split_lines(text)
        indents = []
        for entry in lines:
            if not entry.strip():
                continue
            stripped = entry.lstrip(" \t　")
            indents.append(entry[: len(entry) - len(stripped)])
        common = ""
        if indents:
            common = indents[0]
            for indent in indents[1:]:
                while not indent.startswith(common):
                    common = common[:-1]
        return "\n".join(
            entry[len(common) :] if entry.strip() else ""
            for entry in lines
        )

    @classmethod
    def _wrap_text(cls, text: str, width: int) -> list[str]:
        # 🔤 折り返しは行のリストで返す。幅は表示幅ではなく
        # 文字数で数える。元の改行は段落の区切りとして保ち
        # （空行は空の行のまま）、段落の中では空白の連続を
        # 半角空白 1 つにそろえて単語の境目で折る。幅より
        # 長い単語（空白の無い日本語の文など）は文字の境目で
        # 切り、最後の切れ端には次の単語を続けられる。
        wrapped: list[str] = []
        for paragraph in cls._split_lines(text):
            words = paragraph.split()
            if not words:
                wrapped.append("")
                continue
            current = ""
            for word in words:
                while len(word) > width:
                    if current:
                        wrapped.append(current)
                        current = ""
                    wrapped.append(word[:width])
                    word = word[width:]
                if not current:
                    current = word
                elif len(current) + 1 + len(word) <= width:
                    current = f"{current} {word}"
                else:
                    wrapped.append(current)
                    current = word
            if current:
                wrapped.append(current)
        return wrapped

    @staticmethod
    def _require_candidates(
        value: object, line: int, name: str
    ) -> list[str]:
        # 🔤 候補は空でない文字列のリスト。重複は最初に
        # 現れたものだけを残す。
        parts = Evaluator._require_list(value, line, name)
        candidates: list[str] = []
        for part in parts:
            if not isinstance(part, str) or not part:
                raise AslRuntimeError(
                    f"line {line}: {name} の候補は空でない"
                    "文字列のリストで書いてください"
                )
            if part not in candidates:
                candidates.append(part)
        return candidates

    @staticmethod
    def _find_any_matches(
        text: str, candidates: list[str]
    ) -> list[tuple[int, str]]:
        # 🔤 左から重ならないように探し、同じ位置では
        # 一番長い候補を優先する。
        matches: list[tuple[int, str]] = []
        index = 0
        while index < len(text):
            matched = [
                candidate
                for candidate in candidates
                if text.startswith(candidate, index)
            ]
            if not matched:
                index += 1
                continue
            candidate = max(matched, key=len)
            matches.append((index, candidate))
            index += len(candidate)
        return matches

    @staticmethod
    def _require_number(
        value: object, line: int, name: str
    ) -> int | float:
        if not _is_number(value):
            raise AslRuntimeError(
                f"line {line}: {name} に渡せるのは数値だけです"
            )
        return value

    @staticmethod
    def _require_integer(
        value: object, line: int, name: str, label: str
    ) -> int:
        if not _is_number(value):
            raise AslRuntimeError(
                f"line {line}: {name} の{label}は数値で書いてください"
            )
        if isinstance(value, float) and not value.is_integer():
            raise AslRuntimeError(
                f"line {line}: {name} の{label}は整数で書いてください"
            )
        return int(value)

    @staticmethod
    def _slice_position(value: object, line: int, label: str) -> int:
        if not _is_number(value):
            raise AslRuntimeError(
                f"line {line}: slice の{label}は数値で書いてください"
            )
        if isinstance(value, float) and not value.is_integer():
            raise AslRuntimeError(
                f"line {line}: slice の{label}は整数で書いてください"
            )
        position = int(value)
        if position < 0:
            raise AslRuntimeError(
                f"line {line}: slice の{label}は 0 以上で書いてください"
            )
        return position

    @staticmethod
    def _require_list(value: object, line: int, name: str) -> list:
        if not isinstance(value, list):
            raise AslRuntimeError(
                f"line {line}: {name} に渡せるのはリストだけです"
            )
        return value

    @staticmethod
    def _require_dict(value: object, line: int, name: str) -> dict:
        if not isinstance(value, dict):
            raise AslRuntimeError(
                f"line {line}: {name} に渡せるのは辞書だけです"
            )
        return value

    @staticmethod
    def _require_key(value: object, line: int, name: str) -> str:
        if not isinstance(value, str):
            raise AslRuntimeError(
                f"line {line}: {name} のキーは文字列で書いてください"
            )
        return value

    @staticmethod
    def _require_string(value: object, line: int, name: str) -> str:
        if not isinstance(value, str):
            raise AslRuntimeError(
                f"line {line}: {name} に渡せるのは文字列だけです"
            )
        return value

    def _checked_index(
        self,
        target: object,
        index_expr: object,
        env: Environment,
        line: int,
        *,
        for_assign: bool = False,
    ) -> int | str:
        # 🧺 リストと文字列の添字は 0 始まりの整数、辞書の添字は
        # 文字列のキー。対象や添字の型が合わない・範囲外・無いキーは、
        # すべて日本語エラーにする。辞書への代入だけは、無いキーでも
        # 新しい組を作れるのでエラーにしない。
        if not isinstance(target, (list, str, dict)):
            raise AslRuntimeError(
                f"line {line}: 添字で取り出せるのは"
                "リストか文字列か辞書だけです"
            )
        index = self._value(index_expr, env)
        if isinstance(target, dict):
            if not isinstance(index, str):
                raise AslRuntimeError(
                    f"line {line}: 辞書のキーは文字列で書いてください"
                )
            if not for_assign and index not in target:
                raise AslRuntimeError(
                    f"line {line}: キー '{index}' は辞書にありません"
                )
            return index
        if not _is_number(index):
            raise AslRuntimeError(
                f"line {line}: 添字は数値で書いてください"
            )
        if isinstance(index, float) and not index.is_integer():
            raise AslRuntimeError(
                f"line {line}: 添字は整数で書いてください"
            )
        position = int(index)
        if position < 0 or position >= len(target):
            unit = "文字" if isinstance(target, str) else "個"
            noun = "文字" if isinstance(target, str) else "要素"
            raise AslRuntimeError(
                f"line {line}: 添字 {position} は範囲外です"
                f"（{noun}は {len(target)} {unit}です）"
            )
        return position

    def _execute_if(self, statement: IfStatement, env: Environment) -> None:
        condition = self._value(statement.condition, env)
        if not isinstance(condition, bool):
            raise AslRuntimeError(
                f"line {statement.line}: "
                "if の条件は true か false で書いてください"
            )
        if condition:
            self._execute_all(statement.then_branch, env)
        elif statement.else_branch is not None:
            self._execute_all(statement.else_branch, env)

    def _execute_repeat(
        self, statement: RepeatStatement, env: Environment
    ) -> None:
        line = statement.line
        count = self._value(statement.count, env)
        if not _is_number(count):
            raise AslRuntimeError(
                f"line {line}: repeat の回数は数値で書いてください"
            )
        # ⚠️ 小数の整数チェックは float.is_integer() で行う。
        # inf / nan は False を返すので「整数で書いてください」に倒れ、
        # int() 変換時の OverflowError / ValueError を避けられる。
        if isinstance(count, float) and not count.is_integer():
            raise AslRuntimeError(
                f"line {line}: repeat の回数は整数で書いてください"
            )
        if count < 0:
            raise AslRuntimeError(
                f"line {line}: repeat の回数は 0 以上で書いてください"
            )
        for _ in range(int(count)):
            try:
                self._execute_all(statement.body, env)
            except _ContinueSignal:
                continue
            except _BreakSignal:
                break

    def _execute_while(
        self, statement: WhileStatement, env: Environment
    ) -> None:
        line = statement.line
        iterations = 0
        while True:
            condition = self._value(statement.condition, env)
            if not isinstance(condition, bool):
                raise AslRuntimeError(
                    f"line {line}: "
                    "while の条件は true か false で書いてください"
                )
            if not condition:
                return
            iterations += 1
            if iterations > _WHILE_LIMIT:
                raise AslRuntimeError(
                    f"line {line}: while の繰り返しが "
                    f"{_WHILE_LIMIT} 回を超えました"
                    "（条件が変わらず、終わらなくなっていないか"
                    "確かめてください）"
                )
            try:
                self._execute_all(statement.body, env)
            except _ContinueSignal:
                continue
            except _BreakSignal:
                return

    def _value(self, expression: object, env: Environment) -> object:
        if isinstance(expression, StringLiteral):
            return expression.value
        if isinstance(expression, NumberLiteral):
            return expression.value
        if isinstance(expression, BoolLiteral):
            return expression.value
        if isinstance(expression, Identifier):
            return env.lookup(expression.name, expression.line)
        if isinstance(expression, ListLiteral):
            # 🧺 リテラルは評価のたびに新しいリストを作る
            # （repeat やレシピの繰り返しで使い回されない）。
            return [
                self._value(element, env) for element in expression.elements
            ]
        if isinstance(expression, DictLiteral):
            # 📖 リテラルは評価のたびに新しい辞書を作る。キーは
            # 文字列だけを受け付け、同じキーが重なったら後の値で
            # 上書きする（代入と同じ流儀。並び順は最初の位置のまま）。
            result: dict[str, object] = {}
            for key_expr, value_expr in expression.entries:
                key = self._value(key_expr, env)
                if not isinstance(key, str):
                    raise AslRuntimeError(
                        f"line {expression.line}: "
                        "辞書のキーは文字列で書いてください"
                    )
                result[key] = self._value(value_expr, env)
            return result
        if isinstance(expression, IndexExpr):
            target = self._value(expression.target, env)
            index = self._checked_index(
                target, expression.index, env, expression.line
            )
            assert isinstance(target, (list, str, dict))
            return target[index]
        if isinstance(expression, AskExpr):
            return self._ask(expression, env)
        if isinstance(expression, CallExpr):
            value = self._call(expression, env)
            if value is _NO_VALUE:
                raise AslRuntimeError(
                    f"line {expression.line}: "
                    f"レシピ '{expression.name}' は値を返しません"
                    "（serve がありません）"
                )
            return value
        if isinstance(expression, BinaryExpr):
            return self._binary(expression, env)

        raise RuntimeError("unknown AST node")

    def _ask(self, expression: AskExpr, env: Environment) -> str:
        prompt = self._display(self._value(expression.prompt, env))
        try:
            answer = self._input(prompt)
        except EOFError:
            raise InputEndedError(
                f"line {expression.line}: 入力が終わりました"
                "（ask に答える入力がありません）"
            ) from None
        # 💬 入力は文字列のまま返す。数値として使いたい場合は
        # number(ask "個数は？") のように明示して変換する。
        return answer if isinstance(answer, str) else str(answer)

    def _binary(
        self, expression: BinaryExpr, env: Environment
    ) -> object:
        left = self._value(expression.left, env)
        right = self._value(expression.right, env)
        operator = expression.operator
        line = expression.line

        if operator == "+":
            # 🧵 どちらかが文字列なら、もう一方を表示形式に直して結合する。
            if isinstance(left, str) or isinstance(right, str):
                return self._display(left) + self._display(right)
            if isinstance(left, list) and isinstance(right, list):
                # 🧺 リスト同士の + は新しいリストを作る（元の 2 つは
                # 変わらない。中の要素は参照のまま共有する）。
                return [*left, *right]
            if isinstance(left, dict) and isinstance(right, dict):
                # 📖 辞書同士の + は新しい辞書を作る。同じキーは
                # 右側の値で上書きし、元の 2 つは変わらない。
                return {**left, **right}
            if isinstance(left, dict):
                raise AslRuntimeError(
                    f"line {line}: 辞書に足せるのは辞書か文字列だけです"
                )
            if isinstance(left, list) or isinstance(right, list):
                raise AslRuntimeError(
                    f"line {line}: リストに足せるのはリストか文字列だけです"
                )
            if isinstance(right, dict):
                raise AslRuntimeError(
                    f"line {line}: 辞書に足せるのは辞書か文字列だけです"
                )
            return self._arithmetic(left, right, operator, line)

        if operator in ("==", "!="):
            equal = self._equal(left, right, set())
            return equal if operator == "==" else not equal

        if operator in ("<", "<=", ">", ">="):
            if not _is_number(left) or not _is_number(right):
                raise AslRuntimeError(f"line {line}: 比べられるのは数値だけです")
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
            raise AslRuntimeError(f"line {line}: 計算できるのは数値だけです")
        try:
            if operator == "+":
                return left + right
            if operator == "-":
                return left - right
            if operator == "*":
                return left * right
            if operator == "/":
                if right == 0:
                    raise AslRuntimeError(
                        f"line {line}: 0 で割ることはできません"
                    )
                return left / right
            if operator == "%":
                # 🔢 余りの符号は割る数の符号に合わせる
                # （-10 % 3 は 2、10 % -3 は -2）。
                if right == 0:
                    raise AslRuntimeError(
                        f"line {line}: 0 で割った余りは求められません"
                    )
                return left % right
        except OverflowError:
            # 🔢 巨大な整数と小数の混合演算など、float 化できない計算。
            raise AslRuntimeError(
                f"line {line}: 計算結果が大きすぎます"
            ) from None

        raise AslRuntimeError(f"line {line}: 知らない演算子 '{operator}' です")

    @classmethod
    def _equal(
        cls, left: object, right: object, seen: set[tuple[int, int]]
    ) -> bool:
        # 🔀 真偽値とそれ以外の型は「別の型」として扱う。
        # Python の素の == では 1 == true が真になってしまうため。
        if isinstance(left, bool) != isinstance(right, bool):
            return False
        if isinstance(left, dict) or isinstance(right, dict):
            # 📖 辞書はキーと値を比べる（並び順は関係ない。入れ子も
            # たどり、自分自身を含む辞書でも止まるよう組を覚える）。
            if not isinstance(left, dict) or not isinstance(right, dict):
                return False
            pair = (id(left), id(right))
            if pair in seen:
                return True
            seen.add(pair)
            return left.keys() == right.keys() and all(
                cls._equal(left[key], right[key], seen) for key in left
            )
        if isinstance(left, list) or isinstance(right, list):
            # 🧺 リストは中身を要素ごとに比べる（入れ子もたどる）。
            # 自分自身を含むリストでも止まるよう、比べた組を覚える。
            if not isinstance(left, list) or not isinstance(right, list):
                return False
            pair = (id(left), id(right))
            if pair in seen:
                return True
            seen.add(pair)
            return len(left) == len(right) and all(
                cls._equal(item_left, item_right, seen)
                for item_left, item_right in zip(left, right, strict=True)
            )
        return left == right

    @classmethod
    def _display(cls, value: object) -> str:
        return cls._display_inner(value, set())

    @classmethod
    def _display_inner(cls, value: object, seen: set[int]) -> str:
        # 💡 真偽値は Python の True / False ではなく言語の綴りで出す。
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, dict):
            # 📖 {"卵": 2, "牛乳": 1} の形。キーは引用符付きで出し、
            # 自分自身を含む辞書は {...} と省略して止める。
            if id(value) in seen:
                return "{...}"
            seen.add(id(value))
            try:
                items = ", ".join(
                    f'"{key}": {cls._display_element(item, seen)}'
                    for key, item in value.items()
                )
            finally:
                seen.discard(id(value))
            return f"{{{items}}}"
        if isinstance(value, list):
            # 🧺 [1, "卵", true] の形。文字列要素は引用符付きで出し、
            # 自分自身を含むリストは [...] と省略して止める。
            if id(value) in seen:
                return "[...]"
            seen.add(id(value))
            try:
                items = ", ".join(
                    cls._display_element(item, seen) for item in value
                )
            finally:
                seen.discard(id(value))
            return f"[{items}]"
        return str(value)

    @classmethod
    def _display_element(cls, value: object, seen: set[int]) -> str:
        if isinstance(value, str):
            return f'"{value}"'
        return cls._display_inner(value, seen)
