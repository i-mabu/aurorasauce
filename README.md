# 🍅 Aurora Sauce Language

オーロラソースをテーマにした、学習用の小さなプログラミング言語処理系。

> Code it. Mix it. Taste it.

| 項目 | 内容 |
|---|---|
| バージョン | v1.47.0 |
| 状態 | 開発中（初期開発段階） |
| 入手先 | GitHub（i-mabu/aurorasauce） |
| 実装 | Python 3.11+ |
| 更新履歴 | [CHANGELOG.md](CHANGELOG.md) |

## 📖 概要

初期開発段階です。言語仕様と実装は確定していません。

## ✨ 機能

- `say "...";` の字句解析・構文解析・評価
- コメント、文字列、行番号付き構文エラー
- `asl run examples/hello.asl` による実行
- 変数と計算（Phase 2a）：`add 名前 = 式;` による宣言、代入による書き換え、数値・四則演算・括弧・文字列結合
- `asl run examples/ingredients.asl` による実行例
- 条件分岐（Phase 2b）：`if` / `else`、`== != < <= > >=` による比較、真偽値 `true` / `false`（条件は真偽値必須）
- `asl run examples/tasting.asl` による実行例
- 繰り返し（Phase 2c）：`repeat N { ... }`（回数は数値リテラル・変数・式、0 なら 0 回、負数・小数・文字列はエラー）
- `asl run examples/stirring.asl` による実行例
- レシピ（Phase 2d）：`recipe 名前(引数) { ... }` による関数定義、`名前(値)` による呼び出し（式・文のどちらでも可）、`serve 値;` による戻り値。引数とレシピ内で `add` した変数はローカルで、外の変数は読めるが書き換えられない。再帰も可能
- `asl run examples/pancake.asl` による実行例
- 対話（Phase 3）：`ask "質問"` で入力を文字列として受け取る式と、1 行ずつ実行できる対話モード `asl repl`（変数・レシピを保持、複数行ブロック可、`:quit` で終了）
- `asl run examples/chat.asl` による実行例
- リスト（Phase 4）：`[1, 2, 3]` リテラルと空リスト `[]`、添字参照 `list[0]`（0 始まり）と要素の書き換え `list[0] = 値;`、組み込みレシピ `count(list)` / `push(list, 値)` / `pop(list)`。表示は `[1, "卵", true]` 形式、リスト同士の `+` は新しいリスト、`==` は中身の比較。代入・引数・戻り値は参照で受け渡す
- `asl run examples/basket.asl` による実行例
- 文字列操作と数値変換（Phase 5）：組み込みレシピ `number(文字列)`（`number(ask "個数は？")` のように入力を計算に使える。変換できない入力は日本語エラー）と `text(値)`（表示形式の文字列化）、`count(文字列)`（文字数）、`contains` / `replace` / `slice`（部分文字列）/ `trim` / `upper` / `lower` / `split`（区切りでリスト化）/ `join`（リストを文字列化）。文字列への添字 `sauce[0]` は 1 文字の読み取り専用で、書き換えはエラー
- `asl run examples/seasoning.asl` による実行例
- 辞書（Phase 6）：`{"卵": 2}` リテラルと空の辞書 `{}`、キー参照 `dict["卵"]` と書き換え・追加 `dict["牛乳"] = 1;`（無いキーは増える）、組み込みレシピ `keys(dict)` / `values(dict)` / `has(dict, キー)` / `remove(dict, キー)` / `count(dict)`。キーは文字列だけ、表示は `{"卵": 2}` 形式、辞書同士の `+` は新しい辞書、`==` は中身の比較。代入・引数・戻り値は参照で受け渡す
- `asl run examples/pantry.asl` による実行例
- エラー処理（Phase 7）：`try { ... } rescue { ... }` で実行エラーを
  受け止めて代わりの処理へ進める。`rescue problem { ... }` と名前を
  書くと、行番号付きのエラーメッセージを文字列として受け取れる
  （その名前は `rescue` の中だけ）。構文エラー・Ctrl-C・深すぎる
  再帰は受け止めず、`serve` は通常の戻りとして素通りする。
  `ask` の入力終了は受け止められる。`try` / `rescue` は予約語
- `asl run examples/recovery.asl` による実行例
- 条件繰り返しと中断・継続（Phase 8）：`while 条件 { ... }` は条件が
  成り立つ間繰り返す（条件は毎回評価し、真偽値必須。最初から
  成り立たなければ 0 回）。`break;` で繰り返しを抜け、`continue;` で
  次の回へ進める（既存の `repeat` でも使え、一番内側の繰り返しだけに
  効く。繰り返しの外では構文エラー）。無限ループへの備えとして
  `while` 1 回の実行は 100 万回までで、超えると日本語の実行エラーに
  なる（`try` / `rescue` で受け止められる）。
  `while` / `break` / `continue` は予約語
- `asl run examples/simmering.asl` による実行例
- 数値まわりの組み込み（Phase 9）：丸め `floor`（小さい側）/
  `ceil`（大きい側）/ `trunc`（0 の側へ切り捨て）/ `round`（四捨五入）、
  `abs`（絶対値）、`min` / `max`、`sqrt`（平方根）、`power`（累乗）、
  `random(下限, 上限)`（両端を含む整数の乱数。`seed(種)` で種を
  固定すると同じ並びを再現できる）、余り演算子 `%`（`10 % 3` は `1`）。
  引数は数値だけを受け付け、真偽値・文字列は日本語エラー
- `asl run examples/measuring.asl` による実行例
- ファイル分割（Phase 10）：`import "recipes.asl";` で別ファイルの
  レシピ定義や変数を取り込む（書いた場所でそのまま実行される）。
  拡張子 `.asl` は省略でき、相対パスは取り込むファイルのある
  フォルダを基準に探す。同じファイルの二重取り込みは 1 回だけで、
  循環取り込みは日本語エラー。取り込んだファイルで起きたエラーは
  `ファイル名:行番号:` の形で場所が分かる。`import` はプログラムの
  一番外側だけに書ける予約語。対話モードでも使え、その場合は
  作業フォルダを基準に探す
- `asl run examples/sharing.asl` による実行例
  （`examples/sauce_book.asl` を取り込む）
- 日付・時刻（Phase 11）：日付は `"2026-12-23"`、日時は
  `"2026-12-23 13:05:09"` の文字列で表す。`today()` / `now()` で
  現在の日付・時刻（ローカル時刻）、`date(年, 月, 日)` /
  `datetime(年, 月, 日, 時, 分, 秒)` で作成、`year` / `month` /
  `day` / `hour` / `minute` / `second` / `weekday`（`"水曜日"` の
  ような日本語）で要素の取り出し、`add_days` / `add_hours` /
  `add_minutes` / `add_seconds` で加算、`days_between` /
  `seconds_between` で差、`format_date(日時, "YYYY年MM月DD日（W）")`
  で整形できる。存在しない日付・形の違う文字列は日本語エラー。
  同名のレシピを定義した場合はそちらが優先される
- `asl run examples/calendar.asl` による実行例
- ファイルの読み書き（Phase 12）：`read_file(パス)` でファイルを
  文字列として読み、`write_file(パス, 内容)` で上書き（無ければ
  作る）、`append_file(パス, 内容)` で末尾へ追記（無ければ作る）、
  `file_exists(パス)` でファイルの存在を確かめられる。相対パスは
  作業フォルダを基準に扱い（`import` の基準とは違う）、絶対パスも
  書ける。内容は UTF-8 の文字列で、改行の変換はしない。見つから
  ないファイル・ディレクトリ・UTF-8 でない内容・書けない場所は
  行番号付きの日本語エラーで、`try` / `rescue` で受け止められる。
  同名のレシピを定義した場合はそちらが優先される
- `asl run examples/notebook.asl` による実行例
  （作業フォルダに `shopping_memo.txt` を書く）
- JSON の読み書き（Phase 13）：`parse_json(文字列)` で JSON 文字列を
  値（辞書・リスト・文字列・数値・真偽値）にし、`to_json(値)` で
  値を JSON 文字列にできる。往復しても `==` で等しく、ファイルの
  読み書きと組み合わせて辞書やリストをそのまま保存・復元できる。
  言語に無い `null`・形の違う JSON・大きすぎる数値・深すぎる
  入れ子は行番号付きの日本語エラーで、`try` / `rescue` で
  受け止められる。自分自身を含む値は `to_json` できない。
  同名のレシピを定義した場合はそちらが優先される
- `asl run examples/recipe_card.asl` による実行例
  （作業フォルダに `recipe_card.json` を書く）
- リスト操作の拡充（Phase 14）：`sort(list)` で並び替え（数値だけ・
  文字列だけ。混ざった型は日本語エラー）、`reverse(list)` で逆順、
  `index_of(list, 値)` で最初の位置（無ければ `-1`）、
  `contains(list, 値)` で含むかの確認、`sum(list)` で合計（空は `0`）、
  `average(list)` で平均（空は日本語エラー）ができる。どれも元の
  リストは変えず、新しいリストや値を返す。同名のレシピを定義した
  場合はそちらが優先される
- `asl run examples/scores.asl` による実行例
- コマンドライン引数（Phase 15）：`asl run shopping.asl 卵 牛乳` の
  ようにファイル名の後ろに書いた引数を、組み込みレシピ `args()` で
  文字列のリストとして受け取れる（引数が無ければ空のリスト。
  数として使うときは `number(args()[0])` のように変換する）。
  `-` で始まる引数もそのまま渡り、先頭の `--` は区切りとして
  読み飛ばす。対話モードでも `asl repl 卵 牛乳` の形で渡せる。
  呼び出すたびに新しいリストを返すので、受け取ったリストを
  書き換えても次に受け取る引数は変わらない。同名のレシピを
  定義した場合はそちらが優先される
- `asl run examples/shopping.asl 卵 牛乳` による実行例
- 環境変数の読み取り（Phase 16）：`env("名前")` で環境変数の値を
  文字列として受け取れる（無ければ空の文字列。
  `env("名前", "既定値")` で無いときの既定値を渡せる。
  空の文字列が設定されている場合は「ある」として扱い既定値は
  使わない）。あるかどうかは `has_env("名前")` で確かめられる。
  読み取り専用で、書き換えはできない。数として使うときは
  `number(env("名前", "2"))` のように変換する。対話モードでも
  同じで、`:help` に使い方を表示する。同名のレシピを定義した
  場合はそちらが優先される
- `ASL_CHEF=オーロラ asl run examples/kitchen.asl` による実行例
- 時間待ち（Phase 17）：組み込みレシピ `wait(秒数)` で指定した
  秒数だけ待てる（`wait(0.5)` のように小数も書け、待った秒数を
  そのまま返す）。待てるのは 0 秒から 3600 秒（1 時間）までで、
  負の数・上限超え・数値でない値は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）。待っている間の Ctrl-C は
  中断としてそのまま外へ出て、対話モードでは表示して次の入力へ
  進む。対話モードでも同じで、`:help` に使い方を表示する。
  同名のレシピを定義した場合はそちらが優先される
- `asl run examples/resting.asl` による実行例
- 型の確認（Phase 18）：組み込みレシピ `type_of(値)` で型名を
  日本語の文字列（数値・文字列・真偽値・リスト・辞書）で
  受け取れる。`is_number(値)` / `is_text(値)` / `is_boolean(値)` /
  `is_list(値)` / `is_dict(値)` で型ごとの判定もできる。数値は
  整数と小数を区別しない型のまま、`is_integer(値)` /
  `is_decimal(値)` で値の形だけを確かめられる（`2.0` は整数、
  `2.5` は小数。真偽値は数値ではない）。対話モードでも同じで、
  `:help` に使い方を表示する。同名のレシピを定義した場合は
  そちらが優先される
- `asl run examples/tasting_types.asl` による実行例
- 文字列の整形（Phase 19）：組み込みレシピ
  `format("卵は{}個、合計{:.2f}円", 3, 123.4)` で書式文字列の
  `{}` に値を埋め込める。`{0}` の位置指定（並び替え・繰り返し）、
  `{{` / `}}` の波括弧そのもの、`{:.2f}` の小数点以下の桁数
  （省略時は 2 桁、丸めは `round` と同じ四捨五入）、`{:.1%}` の
  百分率、`{:d}` の整数、`{:,}` の桁区切り、`{:+}` の符号、
  `{:08}` の 0 埋め、`{:>6}` / `{:<6}` / `{:^6}` の幅と寄せ方
  （埋める文字も指定可）、`{:.2s}` の切り詰めが書ける。幅は
  文字数で数え、数値は右寄せ・それ以外は左寄せが既定。値が
  足りない・余る、書式が正しくない場合は行番号付きの日本語
  エラー（`try` / `rescue` で受け止められる）。対話モードでも
  同じで、`:help` に使い方を表示する。同名のレシピを定義した
  場合はそちらが優先される
- `asl run examples/plating.asl` による実行例
- 並び替えの指定（Phase 20）：`sort(list, "desc")` で大きい順
  （降順）に並び替えられる（省略・`"asc"` は従来どおり小さい
  順）。辞書のリストは `sort_by(list, "キー")` でキーの値の
  順に並び替えられ、`sort_by(list, "キー", "desc")` で降順にも
  できる。キーの値は数値だけ・文字列だけ（混ざった型・真偽値・
  入れ子は日本語エラー）で、無いキー・辞書でない要素・向きの
  書き間違いも行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）。元のリストは変えず、同じ値の並びは元の
  順のまま。対話モードでも同じで、`:help` に使い方を表示する。
  同名のレシピを定義した場合はそちらが優先される
- `asl run examples/ranking.asl` による実行例
- 重複除去と集合演算（Phase 21）：`unique(list)` で重複を
  取り除いた新しいリストを受け取れる（最初に現れた順のまま）。
  リスト同士は `union(a, b)`（どちらかにあるもの）、
  `intersection(a, b)`（両方にあるもの）、
  `difference(a, b)`（左にだけあるもの）、
  `symmetric_difference(a, b)`（どちらか一方にだけあるもの）で
  比べられる。比べ方は `==` と同じ（入れ子は中身で比べ、
  `1` と `1.0` は同じ、`1` と `true` は別）で、並びは最初に
  現れた順。元のリストは変えず、リストでない引数や引数の
  個数違いは行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）。対話モードでも同じで、`:help` に使い方を
  表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/gathering.asl` による実行例
- 集計（グループ化・数え上げ）（Phase 22）：`tally(list)` で
  値ごとの件数を `{"value": 値, "count": 件数}` のリストで
  受け取れる。辞書のリストは `group_by(list, "キー")` で
  キーの値ごとに `{"key": キーの値, "items": [要素...]}` へ
  まとめられ、`count_by(list, "キー")` でキーごとの件数を
  `{"key": キーの値, "count": 件数}` のリストで数えられる。
  辞書のキーは文字列だけのため、数値や入れ子の値もそのまま
  扱えるよう結果は辞書のリストで返し、並びは最初に現れた順。
  比べ方は `==` と同じ（入れ子は中身で比べ、`1` と `1.0` は
  同じ、`1` と `true` は別）で、キーの値は文字列でなくても
  よい。元のリストは変えず、無いキー・辞書でない要素・
  キーが文字列でない・リストでない引数や引数の個数違いは
  行番号付きの日本語エラー（`try` / `rescue` で受け止め
  られる）。対話モードでも同じで、`:help` に使い方を
  表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/counting.asl` による実行例
- 数学の拡充（Phase 23）：定数は引数なしの組み込みレシピ
  `pi()`（円周率）/ `e()`（自然対数の底）/ `tau()`（円周率の
  2 倍）で受け取れる。三角関数は `sin(角度)` / `cos(角度)` /
  `tan(角度)`、逆三角関数は `asin(値)` / `acos(値)` /
  `atan(値)` / `atan2(y, x)`、斜辺は `hypot(a, b)` で求められる。
  角度はラジアンで書き、`radians(度)` で度から、`degrees(角度)`
  で度へ変換できる。指数・対数は `exp(数値)`（e の累乗）、
  `log(数値)`（自然対数。`log(数値, 底)` で底の指定も可）、
  `log10(数値)` / `log2(数値)` が使える。結果は小数で、
  定義域の外（`asin` / `acos` の -1 から 1 の外、0 以下の
  対数、底が 1 や 0 以下など）・大きすぎる入力や結果・数値で
  ない引数は行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）。対話モードでも同じで、`:help` に使い方を
  表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/geometry.asl` による実行例
- 文字列の拡充（Phase 24）：`repeat_text(文字列, 回数)` で
  文字列を繰り返し、`pad_left(文字列, 幅)` /
  `pad_right(文字列, 幅)` / `pad_center(文字列, 幅)` で
  指定した文字数まで埋められる（埋める文字は 3 つ目の引数で
  1 文字だけ指定でき、省略時は半角空白。すでに幅以上なら
  切り詰めずそのまま返す。中央で余りが奇数なら右側を
  1 文字多くする）。`split_lines(文字列)` で改行（LF / CRLF /
  CR）ごとに分けてリストにできる（最後の改行の後ろに空の行は
  作らず、空の文字列は 0 行、途中の空行は残る）。幅は表示幅
  ではなく文字数で数える。繰り返しと埋めの結果は
  100 万文字までで、負の回数・幅、整数でない回数・幅、
  1 文字でない埋める文字、文字列でない引数は行番号付きの
  日本語エラー（`try` / `rescue` で受け止められる）。
  対話モードでも同じで、`:help` に使い方を表示する。
  同名のレシピを定義した場合はそちらが優先される
- `asl run examples/labels.asl` による実行例
- ファイル操作の拡充（Phase 25）：`list_files(フォルダ)` で
  フォルダ直下の名前の一覧（文字コード順。引数なしは作業
  フォルダ）、`folder_exists(パス)` でフォルダの存在確認、
  `make_folder(パス)` でフォルダ作成（すでにあればそのまま
  成功。親フォルダは作らない）、`delete_file(パス)` でファイル
  削除、`rename_file(元, 先)` で名前変更・移動、
  `copy_file(元, 先)` で複写、`file_size(パス)` で大きさ
  （バイト数）ができる。削除・名前変更・複写・大きさは
  ファイルだけが対象で、フォルダは対象にしない。移動先・
  複写先にすでに何かあれば上書きせず、無い対象も含め
  行番号付きの日本語エラーで止まる（`try` / `rescue` で
  受け止められる）。相対パスは作業フォルダ基準で、対話
  モードでも同じで、`:help` に使い方を表示する。同名の
  レシピを定義した場合はそちらが優先される
- `asl run examples/shelf.asl` による実行例
  （作業フォルダに `shelf` フォルダを作る）
- CSV の読み書き（Phase 26）：`parse_csv(文字列)` で CSV を
  行（文字列のリスト）のリストに、`to_csv(行のリスト)` で
  CSV 文字列にできる。見出し行を使う形は
  `parse_csv_records(文字列)`（1 行目を見出しとして辞書の
  リストにする）と `to_csv_records(辞書のリスト)`（見出しは
  キーが最初に現れた順、無いキーの場所は空の値）。区切りは
  カンマだけで、読んだ値は変換せずすべて文字列にする
  （数として使うときは `number` で変換）。引用符で囲んだ中の
  カンマ・引用符（2 つ重ね）・改行は値の一部として読み、
  書くときは必要な値だけ引用符で囲む。改行は LF / CRLF / CR、
  先頭の BOM は読み飛ばし、空行も読み飛ばす。列数が最初の行と
  違う行、空・重なった見出し、引用符の対応違い、リスト・辞書の
  値などは行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）。対話モードでも同じで、`:help` に使い方を
  表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/stock_table.asl` による実行例
  （作業フォルダに `stock.csv` を作る）
- 正規表現（Phase 27）：`pattern_matches(文字列, パターン)` で
  文字列のどこかに一致するか、`pattern_full_matches` で全体が
  一致するかを確認できる。取り出しは `pattern_find`（最初の
  一致。無ければ空の文字列）、`pattern_find_all`（すべての一致の
  リスト）、`pattern_groups`（全体とグループのリスト。一致
  しなければ空のリスト）。`pattern_replace(文字列, パターン,
  置き換える文字列)` はすべて置き換え、置き換える文字列では
  `$0` が一致全体、`$1` / `${1}` がグループ、`${名前}` が
  名前付きグループ、`$$` が `$` そのもの。`pattern_split` は
  一致した部分を区切りに分ける。最後の引数に指定を書け、
  `"i"` は大小を区別しない、`"m"` は `^` `$` が行頭・行末にも
  一致、`"s"` は `.` が改行にも一致する。パターンは文字列に
  そのまま書け（`\d` は数字、`\.` は点）、終わらなくなるほど
  重い形（2 回以上繰り返すグループの中の繰り返しや `|`、
  後方参照、先読み・後読み）は行番号付きの日本語エラーで止まる。
  パターンの形の誤り・空のパターン・知らない指定・無いグループを
  指す `$`・文字列でない引数や引数の個数違いも同じく日本語
  エラー（`try` / `rescue` で受け止められる）。対話モードでも
  同じで、`:help` に使い方を表示する。同名のレシピを定義した
  場合はそちらが優先される
- `asl run examples/pattern.asl` による実行例
- ハッシュと符号化（Phase 28）：`hash_sha256(文字列)` /
  `hash_sha512(文字列)` で、文字列（UTF-8）のハッシュを小文字の
  16 進数で得られる（同じ文字列からは常に同じ値。元には戻せず、
  暗号化ではない）。符号化は `encode_base64` / `decode_base64`、
  `encode_hex` / `decode_hex`（UTF-8 のバイトごとの 16 進数）、
  `encode_url` / `decode_url`（予約されていない文字以外を
  `%XX` にする。空白は `%20` で、`+` は `+` そのものとして読む）。
  復号では前後の空白だけ取り除き（URL はそのまま読む）、形の違う
  文字列や UTF-8 として読めない中身は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）。入力と符号化の結果は
  1000000 文字まで。対話モードでも同じで、`:help` に使い方を
  表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/fingerprint.asl` による実行例
- 乱数と種の拡充（Phase 29）：`random_decimal()` で 0 以上
  1 未満の小数の乱数、`random_decimal_between(下限, 上限)` で
  下限以上・上限未満の小数の乱数が引ける。リストからは
  `random_choice(list)` で 1 つ選び、`random_sample(list, 個数)`
  で重複なしに抽出し、`random_shuffle(list)` で並び替えた
  新しいリストが得られる（元のリストは変わらない）。種は
  `seed(42)` の整数のほか `seed("言葉")` の文字列でも固定でき、
  整数・小数・選択のどれも同じ並びを使うので、種を固定すれば
  呼び出しの順番どおりに再現できる。空のリストからの選択、
  個数の範囲外、下限が上限より大きい範囲、リスト・数値でない
  引数や引数の個数違いは行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）。対話モードでも同じで、
  `:help` に使い方を表示する。同名のレシピを定義した場合は
  そちらが優先される
- `asl run examples/drawing.asl` による実行例
- 辞書とリストの拡充（Phase 30）：辞書は
  `merge_dicts(a, b)` で結合（同じキーは右側の値。辞書同士の
  `+` と同じ）、`get_or(dict, "キー", 既定値)` で無いキーに
  既定値を返す取り出し、`pick(dict, ["キー", ...])` で指定した
  キーだけを指定した順に残す絞り込み、`omit(dict, ["キー", ...])`
  で指定したキーを取り除く絞り込み、`entries(dict)` で
  `{"key": キー, "value": 値}` のリストへの変換と
  `from_entries(組のリスト)` で辞書への復元ができる。リストは
  `first(list)` / `last(list)` で先頭と末尾、`take(list, 個数)` /
  `drop(list, 個数)` で先頭からの切り取りと読み飛ばし
  （要素数より多く指定したらある分だけ）、`flatten(list)` で
  入れ子のリストを 1 段だけ平らに、`chunk(list, 大きさ)` で
  指定した大きさごとの分割、`zip_lists(a, b)` で同じ位置同士の
  対応付け（長さが違う場合はエラー）、
  `pluck(list, "キー")` で辞書のリストから同じキーの値を
  集められる。どれも元の辞書・リストは変えず、新しい値や
  中身そのもの（参照）を返す。無いキー、形の違う要素・組、
  重なったキー、空のリストの先頭・末尾、負や整数でない
  個数・大きさ、辞書・リストでない引数や引数の個数違いは
  行番号付きの日本語エラー（`try` / `rescue` で受け止め
  られる）。対話モードでも同じで、`:help` に使い方を表示する。
  同名のレシピを定義した場合はそちらが優先される
- `asl run examples/organizing.asl` による実行例
- 日時の拡充（Phase 31）：`add_weeks(日付, 数)` /
  `add_months(日付, 数)` / `add_years(日付, 数)` で週・月・年を
  足したり引いたりできる（足した先にその日が無ければその月の
  最後の日に寄せる。1 月 31 日の 1 か月後は 2 月末日）。
  `months_between(開始, 終了)` / `years_between(開始, 終了)` は
  まるごとの月・年の差（符号付き、時刻は見ない）。
  `weekday_number(日付)` は月曜が 1・日曜が 7 の曜日番号、
  `is_weekend(日付)` は土日かどうか、`is_leap_year(日付)` は
  うるう年かどうか、`days_in_month(日付)` はその月の日数、
  `start_of_month(日付)` / `end_of_month(日付)` は月の初めと
  終わり。日付だけの入力は日付のまま、日時入力は時刻を保って
  日時で返す。存在しない日付・形の違う文字列・範囲を超える
  加算は行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）。対話モードでも同じで、`:help` に使い方を
  表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/monthly.asl` による実行例
- 統計の拡充（Phase 32）：`median(list)` で中央値
  （偶数個なら真ん中 2 つの平均）、`mode(list)` /
  `modes(list)` で最頻値（同点のとき `mode` は一番小さい値、
  `modes` は全部を小さい順のリスト。すべて 1 回ずつなら
  `mode` は最小値、`modes` は全部の値）、
  `variance(list)` / `standard_deviation(list)` で分散と
  標準偏差（母集団。要素数で割る）、
  `sample_variance(list)` /
  `sample_standard_deviation(list)` で標本の分散と標準偏差
  （要素数 - 1 で割る。2 個以上が必要）、
  `quartiles(list)` で第 1 四分位数・中央値・第 3 四分位数の
  リスト、`percentile(list, 百分位)` で百分位数
  （0 は最小値、100 は最大値。要素と要素の間は線形補間）、
  `minimum(list)` / `maximum(list)` でリストの最小と最大が
  求められる。対象は数値だけ（真偽値は除く）の空でない
  リストで、元のリストは並び替わらない。空のリスト、
  数値でない・有限でない要素、範囲外の百分位、リストでない
  引数や引数の個数違いは行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）。対話モードでも同じで、
  `:help` に使い方を表示する。同名のレシピを定義した場合は
  そちらが優先される
- `asl run examples/statistics.asl` による実行例
- 文字列の拡充 2（Phase 33）：`starts_with(文字列, 部分)` /
  `ends_with(文字列, 部分)` で先頭・末尾の確認（空の部分は
  どの文字列でも `true`）、`count_text(文字列, 部分)` で
  出現回数（重ならないように左から数える）、
  `find_text(文字列, 部分)` で最初の出現位置（0 始まり。
  無ければ `-1`）、`take_text(文字列, 文字数)` /
  `drop_text(文字列, 文字数)` で先頭からの切り取りと
  読み飛ばし（多く指定したらある分だけ）、
  `split_words(文字列)` で空白の連続を区切りにした単語の
  リスト、`wrap_text(文字列, 幅)` で指定した文字数に
  折り返した行のリストが得られる（幅は表示幅ではなく
  文字数。元の改行と空行は保ち、幅より長い単語は文字の
  境目で切る）。空の探す文字列、負の文字数、1 未満の幅、
  文字列・数値でない引数や引数の個数違いは行番号付きの
  日本語エラー（`try` / `rescue` で受け止められる）。
  対話モードでも同じで、`:help` に使い方を表示する。
  同名のレシピを定義した場合はそちらが優先される
- `asl run examples/notes.asl` による実行例
- ファイル操作の拡充 2（Phase 34）：`read_lines(パス)` で
  ファイルを行のリストとして読み（改行は LF / CRLF / CR、
  最後の改行の後ろに空の行は作らず、空のファイルは 0 行、
  途中の空行は残る）、`write_lines(パス, 行のリスト)` で
  各行の後ろに LF を付けて上書き（空のリストは空の
  ファイル）、`append_line(パス, 行)` /
  `append_lines(パス, 行のリスト)` で行を追記できる
  （無ければ作る。既存の末尾に改行が無ければ区切りの LF を
  先に足すので、前の行とくっつかない）。1 行は改行を含まない
  文字列で、形の誤りでは既存の内容を消したり足したりしない。
  戻り値は書いた値（行のリストは写し）。パス操作は
  `join_path(フォルダ, 名前, ...)` で 2 個以上の部分をつなぎ
  （2 つ目以降の絶対パスは、前の部分が消えてしまうため
  エラー）、`path_name(パス)` で名前、`path_folder(パス)` で
  フォルダ部分（無ければ空の文字列、ルート直下はルート）、
  `path_extension(パス)` で点なしの拡張子（隠しファイルの
  先頭の点や末尾の点は拡張子にしない）、`path_stem(パス)` で
  拡張子を除いた名前、`is_absolute_path(パス)` で絶対パスか
  どうかが分かる。パス操作は文字列だけを扱い、実在は
  確かめない。見つからないファイル・ディレクトリ・UTF-8 で
  ない内容・改行を含む行・空や文字列でないパスや引数の
  個数違いは行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）。相対パスは作業フォルダ基準で、対話
  モードでも同じで、`:help` に使い方を表示する。同名の
  レシピを定義した場合はそちらが優先される
- `asl run examples/journal.asl` による実行例
  （作業フォルダに `journal` フォルダを作る）
- 数値の拡充 2（Phase 35）：`divide_trunc(a, b)` で商を
  0 の側へ切り捨て（`-7` を `2` で割ると `-3`。余りの
  符号を割る数に合わせる `%` とは役割を分ける）、
  `sign(数値)` で符号（正は `1`、負は `-1`、0 は `0`）、
  `clamp(値, 下限, 上限)` で範囲への収め、
  `between(値, 下限, 上限)` で両端を含む範囲の確認、
  `lerp(開始, 終了, 割合)` で線形補間（割合が 0 から 1 の
  外でも同じ直線で伸ばす）、
  `inverse_lerp(開始, 終了, 値)` で割合の取り出し、
  `map_range(値, 変換前の下限, 変換前の上限, 変換後の下限,
  変換後の上限)` で範囲の変換、`gcd(a, b)` / `lcm(a, b)` で
  最大公約数と最小公倍数（0 との最小公倍数は `0`）、
  `is_even(整数)` / `is_odd(整数)` で偶奇、
  `round_to(数値, 桁数)` で小数点以下の桁数を指定した
  丸め（四捨五入。負の桁数は十の位・百の位などへの丸め）が
  できる。0 で割る、下限が上限より大きい、補間の開始と
  終了が同じ、整数でない値、桁数が -100 から 100 の範囲外、
  数値でない引数や引数の個数違いは行番号付きの日本語
  エラー（`try` / `rescue` で受け止められる）。
  対話モードでも同じで、`:help` に使い方を表示する。
  同名のレシピを定義した場合はそちらが優先される
- `asl run examples/scaling.asl` による実行例
- リストの拡充 2（Phase 36）：`range_list(開始, 終了)` で
  両端を含む整数のリスト（`range_list(開始, 終了, 刻み)` で
  刻みも指定でき、省略時は開始と終了の向きに合わせて
  1 ずつ進む。終了にちょうど届かない刻みでは超える手前で
  止まる）、`rotate(list, 個数)` で回転（正の数は末尾の
  要素を先頭へ回し、負の数はその逆。要素数以上の回転は
  一周分を読み飛ばす）、`insert_at(list, 位置, 値)` /
  `remove_at(list, 位置)` / `replace_at(list, 位置, 値)` /
  `swap_at(list, 位置, 位置)` で位置を指定した挿入・削除・
  置換・交換（位置は 0 始まり。挿入だけは要素数と同じ
  位置で末尾へ足せる）、`remove_value(list, 値)` で最初に
  見つかった値の削除、`replace_value(list, 古い値, 新しい値)`
  で見つかった全部の置換、`count_value(list, 値)` で値の
  個数、`last_index_of(list, 値)` で最後に見つかった位置
  （無ければ `-1`）、`slice_list(list, 開始位置, 終了位置)`
  で部分リスト（終了位置の要素は含めない）、
  `repeat_value(値, 個数)` で同じ値を繰り返したリストが
  作れる。値の比べ方は `==` と同じ（入れ子は中身で比べ、
  `1` と `1.0` は同じ、`1` と `true` は別）。どれも元の
  リストは変えず、新しいリストや値を返し、中身の値は
  参照で受け渡す。刻みが 0・向きが合わない、位置が
  範囲外、無い値の削除・置換、部分リストの範囲の誤り、
  結果が 1000000 個を超える、整数でない値、リストでない
  引数や引数の個数違いは行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）。対話モードでも
  同じで、`:help` に使い方を表示する。同名のレシピを
  定義した場合はそちらが優先される
- `asl run examples/lineup.asl` による実行例
- 辞書の拡充 2（Phase 37）：`map_values(dict, "text")` で
  全ての値の変換（変換は `"text"` / `"number"` / `"upper"` /
  `"lower"` / `"trim"` で指定し、変換できない値はキー名付きで
  知らせる）、`filter_type(dict, "数値")` で型による絞り込み
  （型の名前は `type_of` と同じ日本語）、`keep_value(dict, 値)` /
  `drop_value(dict, 値)` で値による絞り込み、
  `invert_dict(dict)` でキーと値の反転（値は文字列だけ、
  重なった値はエラー）、`rename_keys(dict, {"旧": "新"})` で
  キーの改名（無いキー・改名先の重なりはエラー）、
  `fill_defaults(dict, 既定値の辞書)` で無いキーだけを既定値で
  埋める、`get_path(dict, ["材料", "卵"])` で入れ子の取り出し、
  `get_path_or(dict, パス, 既定値)` で無い場合の既定値付き
  取り出し、`has_value(dict, 値)` / `keys_with_value(dict, 値)` で
  値による検索、`zip_dict(キーのリスト, 値のリスト)` で
  対応付けによる辞書の作成、`sort_dict_by_key(dict)` /
  `sort_dict_by_value(dict)` でキー・値による並び替え
  （向きは省略・`"asc"` が小さい順、`"desc"` が大きい順。
  値の並び替えは数値だけ・文字列だけの辞書が対象）ができる。
  値の比べ方は `==` と同じ。どれも元の辞書は変えず、
  新しい辞書・リストや値を返し、中身の値は参照で受け渡す。
  形の違う入力や引数の個数違いは行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）。対話モードでも
  同じで、`:help` に使い方を表示する。同名のレシピを
  定義した場合はそちらが優先される
- `asl run examples/stockroom.asl` による実行例
- 文字列の拡充 3（Phase 38）：`count_lines(文字列)` /
  `count_words(文字列)` で行数・単語数の数え上げ
  （分け方は `split_lines` / `split_words` と同じ。空の
  文字列はどちらも 0）、`find_last_text(文字列, 部分)` で
  最後の出現位置（無ければ `-1`）、
  `replace_times(文字列, 探す文字列, 置き換える文字列, 回数)`
  で左から指定した回数までの置換（0 回はそのまま、見つかった
  数より多い回数はある分だけ）、`remove_prefix(文字列, 部分)` /
  `remove_suffix(文字列, 部分)` で先頭・末尾の取り除き
  （無い場合と空の部分はそのまま）、`trim_left(文字列)` /
  `trim_right(文字列)` で片側だけの空白の除去、
  `indent_lines(文字列, 行頭に付ける文字列)` で空でない行の
  字下げ、`dedent_lines(文字列)` で共通する先頭の空白の
  取り除き（空白だけの行は空の行）、`number_lines(文字列)` で
  「1. 」のような行番号付け（空行は番号だけ）、
  `join_lines(行のリスト)` で改行による結合
  （`split_lines` の逆。最後の行の後ろに改行は付けず、空の
  リストは空の文字列）ができる。行の整形は改行を LF に
  そろえ、最後の改行は付けない。空の探す文字列、負・整数で
  ない回数、行頭に付ける文字列や行の要素への改行の混入、
  結果が 1000000 文字を超える形、文字列・リストでない引数や
  引数の個数違いは行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）。対話モードでも
  同じで、`:help` に使い方を表示する。同名のレシピを
  定義した場合はそちらが優先される
- `asl run examples/memo.asl` による実行例
- 日付と時刻の拡充 2（Phase 39）：`weekday_short(日付)` で
  曜日の 1 文字、`is_weekday(日付)` で平日（月曜から金曜）
  かどうか、`date_text(日付)` で「2026年12月23日（水曜日）」
  のような日本語表記、`day_of_year(日付)` で年内の通日、
  `week_of_year(日付)` で ISO 週番号（月曜始まり。年初・
  年末は前年・翌年の週に属することがある）、
  `quarter(日付)` で四半期（1〜4）が分かる。
  `start_of_week(日付)` / `end_of_week(日付)` は週
  （月曜始まり・日曜終わり）の初めと終わり、
  `start_of_year(日付)` / `end_of_year(日付)` は年の初めと
  終わり（日付だけの入力は日付のまま、日時入力は時刻を
  保って日時で返す）。期間の長さは
  `minutes_between(開始, 終了)` / `hours_between(開始, 終了)`
  でまるごとの分・時間（0 の側へ切り捨て、日付だけの入力は
  0 時）、`weeks_between(開始, 終了)` でまるごとの週
  （日付部分だけを見て、0 の側へ切り捨て）、
  `duration_text(秒数)` で「1日1時間1分1秒」のような
  日本語表記（0 の単位は省き、0 秒は「0秒」、負の数は
  先頭に `-`）。営業日は `add_business_days(日付, 数)` で
  土日を飛ばした加減（0 は週末でもそのまま）、
  `business_days_between(開始, 終了)` で開始の日を含まず
  終了の日を含む平日の数（逆向きは負）ができる。存在しない
  日付・形の違う文字列・整数でない数・日付の範囲を超える
  計算は行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）。対話モードでも同じで、`:help` に
  使い方を表示する。同名のレシピを定義した場合は
  そちらが優先される
- `asl run examples/timetable.asl` による実行例
- ファイルとパスの拡充 2（Phase 40）：`path_exists(パス)` で
  種類を問わない存在確認（壊れたリンクも「ある」）、
  `path_kind(パス)` で種類（「ファイル」/「フォルダ」/
  「リンク」/「その他」/「なし」）が分かる。
  `touch_file(パス)` は空のファイルを用意し（あれば中身を
  変えず更新日時だけ今にする。親フォルダは作らない）、
  `ensure_folder(パス)` は途中のフォルダまで用意し、
  `delete_folder(パス)` は空のフォルダだけを削除する
  （中身があるフォルダやリンクは消さない）。
  `list_files_recursive(フォルダ)` は入れ子のファイルの
  相対パス一覧（引数なしで作業フォルダ。隠しファイルも
  含み、フォルダへのリンクはたどらない）、
  `folder_size(フォルダ)` は入れ子のファイルの大きさの
  合計（リンクは数えない）、`file_modified(パス)` は
  更新日時（`now` と同じ形、ローカル時刻）を返す。
  パスの形だけを扱う操作は
  `replace_extension(パス, 拡張子)` で拡張子の付け替え
  （点なし・点付きどちらも可、空の文字列で取り除く）、
  `path_parts(パス)` で部分のリスト、
  `normalize_path(パス)` で `.` や `..` の整理、
  `relative_path(パス, 基準フォルダ)` で基準からの
  相対パス（絶対パス同士・相対パス同士だけ、同じ場所は
  `.`）ができる。見つからない対象・中身のあるフォルダ・
  区切りや点を含む拡張子・空や文字列でないパスや引数の
  個数違いは行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）。相対パスは作業フォルダ基準で、対話
  モードでも同じで、`:help` に使い方を表示する。同名の
  レシピを定義した場合はそちらが優先される
- `asl run examples/storage.asl` による実行例
  （作業フォルダに `storage` フォルダを作る）
- データ形式の拡充（Phase 41）：`is_valid_json(文字列)` で
  JSON として読めるか（`null` を含む形は読めないものとして
  `false`）、`format_json(文字列)` で字下げした整形、
  `minify_json(文字列)` で空白を除いた圧縮、
  `to_json_pretty(値)` で値を字下げして書ける（整形の幅は
  2 番目の引数で 0 から 8、省略時は 2）。1 行に 1 件の
  JSON Lines は `parse_json_lines(文字列)` /
  `to_json_lines(リスト)` で読み書きできる（空行は読み飛ばし、
  各行の後ろに改行を付ける）。CSV は
  `is_valid_csv(文字列)` で列数のそろった形か、
  `csv_header(文字列)` で最初の行（見出し）が分かる
  （空の CSV は空のリスト）。CSV の読み書き 4 件は
  2 番目の引数で区切り文字を指定できる（省略時はカンマ。
  `";"` やタブ区切りの `"tab"`）。読めない JSON・
  `null`・字下げの幅の範囲外・区切り文字の形の違い・
  文字列やリストでない引数や引数の個数違いは行番号付きの
  日本語エラー（`try` / `rescue` で受け止められる）。
  対話モードでも同じで、`:help` に使い方を表示する。
  同名のレシピを定義した場合はそちらが優先される
- `asl run examples/ledger.asl` による実行例
- 正規表現の拡充（Phase 42）：`pattern_count(文字列, パターン)`
  で一致の数、`pattern_find_last` で最後の一致（無ければ空の
  文字列）、`pattern_position` / `pattern_last_position` で
  最初・最後の一致の位置（0 始まり、無ければ -1）が分かる。
  `pattern_groups_all` はすべての一致をグループのリストの
  リストで、`pattern_named_groups` は最初の一致の名前付き
  グループを辞書で返す（一致しなければ空の辞書、一致
  しなかったグループは空の文字列）。置換は
  `pattern_replace_first`（最初の 1 件）、
  `pattern_replace_times(文字列, パターン, 置き換える文字列, 回数)`
  （左から指定の回数まで。0 はそのまま）、`pattern_remove`
  （一致をすべて取り除く）。`pattern_split_limit(文字列,
  パターン, 件数)` は件数の上限までで分け、残りは最後の要素に
  残す。`pattern_escape(文字列)` は記号を文字そのものとして
  探せる形に変え、`is_valid_pattern(パターン)` は使える
  パターンかを `true` / `false` で返す（空・形の誤り・
  重すぎる形・知らない指定は `false`）。指定（`"i"` / `"m"` /
  `"s"`）や重いパターンの拒否などの決まりは Phase 27 と同じ。
  回数・件数の範囲外や整数でない値・文字列でない引数や
  引数の個数違いは行番号付きの日本語エラー（`try` / `rescue`
  で受け止められる）。対話モードでも同じで、`:help` に
  使い方を表示する。同名のレシピを定義した場合はそちらが
  優先される
- `asl run examples/searching.asl` による実行例
- 符号化とハッシュの拡充（Phase 43）：
  `hash_sha384(文字列)` で 96 桁のハッシュ、
  `checksum_crc32(文字列)` / `checksum_adler32(文字列)` で
  壊れていないかを確認する短い数（0 以上の整数）が分かる。
  `is_valid_base64(文字列)` / `is_valid_hex(文字列)` /
  `is_valid_url_encoded(文字列)` は形として読めるかを
  `true` / `false` で返す（中身が文字列として読めるかは
  見ない）。`encode_base64_url(文字列)` /
  `decode_base64_url(文字列)` は URL に置ける Base64
  （`-` と `_`、`=` の埋めなし。復号では埋めが有っても
  よい）。`base64_to_hex(文字列)` /
  `hex_to_base64(文字列)` は文字列に戻さず形だけ変える。
  `encode_html(文字列)` / `decode_html(文字列)` は HTML の
  中で文字として表示される形との往復。
  `hash_matches(文字列, ハッシュ値)` は長さ（64 / 96 /
  128 桁）から方式を決めて比べる（大文字・小文字は
  区別しない）。形の違う入力・文字列でない引数や引数の
  個数違いは行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）。対話モードでも同じで、`:help` に
  使い方を表示する。同名のレシピを定義した場合はそちらが
  優先される
- `asl run examples/sealing.asl` による実行例
- 統計の拡充 2（Phase 44）：`value_range(list)` で範囲
  （最大 - 最小）、`interquartile_range(list)` で四分位範囲、
  `mean_absolute_deviation(list)` /
  `median_absolute_deviation(list)` で平均・中央値からの
  絶対偏差、`coefficient_of_variation(list)` で変動係数
  （標準偏差 ÷ 平均の絶対値。平均が 0 ならエラー）が
  求められる。平均の種類は `geometric_mean(list)` /
  `harmonic_mean(list)` の幾何・調和平均（正の数値だけ）、
  `root_mean_square(list)` の二乗平均、
  `trimmed_mean(list, 割合)` の刈り込み平均（両端から
  割合の分だけ切り取る。割合は 0 以上 50 未満で、切り取る
  個数は切り捨て）。`deciles(list)` は 10% 刻みの十分位数
  9 個のリスト。2 つのリストの関係は
  `covariance(list, list)` /
  `sample_covariance(list, list)` の共分散（母集団と標本）、
  `correlation(list, list)` の相関（-1 から 1。一定の値
  だけのリストを含むとエラー）で分かる。対象は数値だけ
  （真偽値は除く）の空でないリストで、2 つのリストは同じ
  長さ。元のリストは並び替わらない。形の違う入力や引数の
  個数違いは行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）。対話モードでも同じで、`:help` に
  使い方を表示する。同名のレシピを定義した場合はそちらが
  優先される
- `asl run examples/distribution.asl` による実行例
- 乱数の拡充 2（Phase 45）：`weighted_choice(list, 重み)` で重み付きの抽選（重みは候補と同じ個数の 0 以上の有限の数値で、合計は正。重み 0 の候補は選ばれない）、`random_choices(list, 個数)` で復元抽出（個数は 0 から 1000000 まで）、`random_chance(確率)` で確率判定（確率は 0 から 1 まで）。分布は `random_normal(平均, 標準偏差)` の正規分布（標準偏差は 0 以上）、`random_triangular(下限, 上限[, 最頻値])` の三角分布（最頻値の省略時は中央）、`random_exponential(平均)` の指数分布（平均は正）、`random_poisson(平均)` のポアソン分布（平均は 0 から 100 まで）、`random_binomial(回数, 確率)` の二項分布（回数は 0 から 1000000 まで）、`random_geometric(確率)` の幾何分布（初めて成功するまでの回数で、確率は 0 より大きい）。`roll_dice(個数, 面数)` はサイコロの出目のリスト（個数は 0 から 10000 まで）、`random_lottery(個数, 最大値)` は 1 から最大値までを重複なしで引いた小さい順のリスト、`random_walk(歩数)` は 0 から 1 歩ごとに +1 / -1 した位置のリスト（歩数は 0 から 1000000 まで）。どれも既存の乱数と同じ生成器の並びを使い、`seed` で種を固定すれば再現できる。元のリストは変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/raffle.asl` による実行例
- 数値の拡充 3（Phase 46）：`factorial(整数)` で階乗（0 から 1000 まで）、`is_prime(整数)` で素数判定（2 未満は `false`）、`divisors(整数)` で正の約数の小さい順のリスト（0 でない1000000000000 以下の整数が対象で、負の数は絶対値の約数）、`prime_factors(整数)` で重複も含めた素因数のリスト（1 は空のリスト、1 から 1000000000000 まで）、`digit_sum(整数)` / `digit_count(整数)` で各桁の和と桁数（符号は見ず、0 は和が 0 で桁数が 1）、`is_multiple_of(a, b)` で倍数判定（b に 0 は渡せない）、`is_coprime(a, b)` で互いに素かの判定ができます。割合は `percent_of(全体, 部分)` で部分が全体の何%か、`percent_change(もと, あと)` で変化率（もとの値の絶対値で割る）、`increase_by_percent(値, 割合)` / `decrease_by_percent(値, 割合)` で割合だけ増減した値が求められます（全体・もとの値に 0 は渡せない）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/portioning.asl` による実行例
- リストの拡充 3（Phase 47）：`map_list(list, 変換)` で要素の変換（変換は `"text"` / `"number"` / `"upper"` / `"lower"` / `"trim"` / `"abs"` / `"negate"` の名前で指定）、`filter_list_type(list, 型)` で型による絞り込み（型は `type_of` と同じ日本語の型名）、`partition_value(list, 値)` で合うものと合わないものの2 つのリストへの分割（比べ方は `==` と同じ）、`split_at(list, 位置)` で位置での分割（位置の要素は後ろ側で、0 から要素数まで）、`windows(list, 大きさ)` で 1 つずつずらした窓のリスト（大きさが要素数より多ければ空）、`concat_lists(list, list, ...)` で 2 個以上のリストの結合（結果は 1000000 個まで）、`interleave(list, list)` で交互の結合（長さが違えば余りはそのまま後ろに付く）、`transpose(list)` で行と列の入れ替え（行の長さはそろえる）、`unzip_lists(list)` で 2 個の組のリストを1 つ目同士・2 つ目同士に分ける、`enumerate_list(list)` で 0 始まりの`index` と `value` の辞書のリスト、`cumulative_sum(list)` で累積和、`differences(list)` で隣との差が求められます。累積和と差は有限の数値だけのリストが対象です。どれも元のリストは変えず、中身の値は参照で受け渡します。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/arranging.asl` による実行例
- 辞書の拡充 3（Phase 48）：`sum_values(dict)` で値の合計（空の辞書は 0）、`average_values(dict)` で平均（空の辞書はエラー）、`min_entry(dict)` / `max_entry(dict)` で最小・最大の `key` / `value` の組（数値だけ・文字列だけの辞書が対象で、同点は先に現れたキー）、`type_counts(dict)` で `type_of` と同じ日本語の型名ごとの件数、`common_keys(dict, dict)` で共通のキー、`diff_keys(dict, dict)` で左だけにあるキー、`changed_keys(dict, dict)` で共通だが値の違うキー（比べ方は `==` と同じで、並びは左の順）、`deep_merge(dict, dict)` で両方とも辞書のキーは中まで結合する深い結合、`flatten_dict(dict[, 区切り])` で入れ子を区切り（省略時は `.`）でつないだキーに平ら化（空の辞書とリストは値のまま残し、キーの重なりはエラー）、`prefix_keys(dict, 接頭辞)` で全てのキーへの接頭辞付け、`scale_values(dict, 倍率)` で全ての値への倍率変換ができます。集計と倍率変換は有限の数値だけが対象です。どれも元の辞書は変えず、中身の値は参照で受け渡します。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/pantry_totals.asl` による実行例
- 文字列の拡充 4（Phase 49）：`is_blank(文字列)` で空か空白だけか、`is_digits(文字列)` で全角を含む十進数字だけか、`is_letters(文字列)` で仮名・漢字・アルファベットなどの文字だけか、`is_palindrome(文字列)` で回文かを確認でき、`capitalize_text(文字列)` で先頭の 1 文字だけを大文字に、`title_case(文字列)` で単語ごとに先頭を大文字・残りを小文字に、`swap_case(文字列)` で大文字と小文字を入れ替え、`reverse_text(文字列)` で文字の並びを逆にできます。`collapse_spaces(文字列)` は空白（改行や全角空白を含む）の連続を半角空白 1 つにそろえて前後を取り除き、`truncate_text(文字列, 文字数[, 省略記号])` は省略記号（省略時は `…`）を含めて指定の文字数に切り詰め（収まる場合はそのまま）、`ensure_prefix(文字列, 部分)` / `ensure_suffix(文字列, 部分)` は先頭・末尾にその部分が無ければ付けます。空の文字列は `is_blank` と `is_palindrome` だけ `true` で、数字だけ・文字だけとは言いません。回文は大小・空白も含めてそのまま比べます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/nameplates.asl` による実行例
- 日付と時刻の拡充 3（Phase 50）：`is_valid_date(文字列)` / `is_valid_datetime(文字列)` で日付だけの形・時刻つきの形として読めるかを判定でき（存在しない日付・時刻は `false`、文字列でない引数はエラー）、`is_before(a, b)` / `is_after(a, b)` で時刻まで比べた前後（日付だけの入力は 0 時で、同じ時刻はどちらも `false`）、`is_same_day(a, b)` で日付部分が同じ日かどうかが分かります。範囲は `is_between_dates(値, 下限, 上限)` で両端を含む判定、`clamp_date(値, 下限, 上限)` で範囲への寄せ（選ばれた側の形のまま返し、下限が上限より後はエラー）、`date_range(開始, 終了)` で日付部分だけを見た両端を含む日付の並び（開始が終了より後は空のリスト、結果は 1000000 個まで）が求められます。暦は `nth_weekday_of_month(年, 月, 曜日番号, 何番目か)` で第何曜日（曜日番号は月曜が 1・日曜が 7、何番目かは 1 から 5 または末尾から数える -1 から -5 で、その月にない曜日はエラー）、`start_of_quarter(日付)` / `end_of_quarter(日付)` で四半期の初めと終わり（日付だけの入力は日付のまま、日時入力は時刻を保って日時で返す）、`age_on(誕生日, 対象日)` で満年齢（日付部分だけを見て、対象日が誕生日より前はエラー。2 月 29 日生まれはうるう年でない年は3 月 1 日に年を取るものとして数える）が求められます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- `asl run examples/almanac.asl` による実行例
- CLI のエラー境界：ファイルなし・構文エラー・実行エラーを日本語の短いメッセージで表示し、終了コード 1 で終わる（トレースバックは出さない）
- `asl --version` によるバージョン表示
- カバレッジ計測（下限 90%）と CLI の E2E テスト、依存関係監査

言語仕様と実装は初期段階です。仕様を変更する場合は、テストと `ARCHITECTURE.md` を同時に更新してください。

## 📝 使い方

```bash
asl run examples/hello.asl
asl run examples/ingredients.asl
asl run examples/tasting.asl
asl run examples/stirring.asl
asl run examples/pancake.asl
asl run examples/chat.asl
asl run examples/basket.asl
asl run examples/seasoning.asl
asl run examples/pantry.asl
asl run examples/recovery.asl
asl run examples/simmering.asl
asl run examples/measuring.asl
asl run examples/sharing.asl
asl run examples/calendar.asl
asl run examples/notebook.asl
asl run examples/recipe_card.asl
asl run examples/scores.asl
asl run examples/shopping.asl 卵 牛乳
ASL_CHEF=オーロラ asl run examples/kitchen.asl
asl run examples/resting.asl
asl run examples/tasting_types.asl
asl run examples/plating.asl
asl run examples/ranking.asl
asl run examples/gathering.asl
asl run examples/counting.asl
asl run examples/geometry.asl
asl run examples/labels.asl
asl run examples/stock_table.asl
asl run examples/pattern.asl
asl run examples/fingerprint.asl
asl run examples/drawing.asl
asl run examples/organizing.asl
asl run examples/monthly.asl
asl run examples/statistics.asl
asl run examples/notes.asl
asl run examples/journal.asl
asl run examples/scaling.asl
asl run examples/lineup.asl
asl run examples/stockroom.asl
asl run examples/memo.asl
asl run examples/timetable.asl
asl run examples/storage.asl
asl run examples/distribution.asl
asl repl
```

`asl repl` では文を 1 行ずつ入力して実行できます。式だけの入力
（例: `1 + 2`）は値を表示し、末尾の `;` は省略できます。
`if` / `repeat` / `recipe` / `try` / `while` の複数行ブロックは閉じ括弧が揃うまで
読み続け、エラーが出てもセッションは続きます。`:quit`（または
入力の終わり）で終了し、`:help` で使い方を表示します。

## 🚀 セットアップ

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## 🧪 テスト

一括検証（テスト・カバレッジ・Lint・依存関係監査・Build）:

```sh
python scripts/verify.py
# オフライン時など、監査だけ省く場合
python scripts/verify.py --skip-audit
```

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
ruff check .
python -m pip_audit --skip-editable .
python -m build
```

テストはカバレッジ下限 90% で実行されます。監査はプロジェクトの
依存関係だけが対象で、実行環境の pip 自体は対象外です。

ワンコマンドビルド（依存関係のインストールから一括検証まで）:

```sh
./build.sh
# Windows
build.bat
```

## 🔗 関連

- [開発ガイド](DEVELOPMENT.md)
- [テスト方針](TESTING.md)
- [アーキテクチャ](ARCHITECTURE.md)
- [設計と判断記録](DESIGN.md)
- [セキュリティ](SECURITY.md)
- [ロードマップ](ROADMAP.md)
- [変更履歴](CHANGELOG.md)

## 📄 ライセンス

Aurora Sauce Language は、
[Apache License, Version 2.0](LICENSE) のもとでライセンスされています。
