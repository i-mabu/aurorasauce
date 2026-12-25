# 🗺️ ロードマップ

## ✅ Phase 0: 管理基盤

- README と開発文書
- CI の再現可能な検証
- Windows / PowerShell を含む手順
- セキュリティとリリース方針

## ✅ Phase 1: 品質強化

- カバレッジ計測（下限 90%、2026-11-14 時点で 98.9%）と E2E
- 依存関係監査を `scripts/verify.py` と CI 経路に組み込み（監査は毎回の検証で実行）
- エラー境界の改善：CLI が日本語メッセージ＋終了コードでエラーを返す
- `scripts/verify.py` の修正：venv 未アクティブでも ruff / pip-audit が動く

## 📈 Phase 2: 機能拡張

設計は [Phase 2 設計文書](PHASE2_DESIGN.md) を参照。

- ✅ 2a：材料と分量（変数・数値・四則演算・文字列結合）
- ✅ 2b：味見（`if` / `else`、比較演算・真偽値）
- ✅ 2c：繰り返し（`repeat N { }`）
- ✅ 2d：レシピ（関数定義・呼び出し・引数・`serve`）
- ✅ 2e：対話（`ask` / `asl repl`）→ Phase 3 として実装済み

## 💬 Phase 3: 対話

- ✅ `ask "質問"`：入力を文字列で返す式
- ✅ `asl repl`：変数・レシピを保持する対話モード（複数行ブロック、式の値表示、`:quit` / `:help`）

## 🧺 Phase 4: リスト

- ✅ `[1, 2, 3]` リテラル・空リスト、添字参照と要素の書き換え
- ✅ 組み込みレシピ `count` / `push` / `pop`
- ✅ 表示形式・リスト同士の `+`・中身の等値比較・参照の受け渡し

## 🔤 Phase 5: 文字列操作と数値変換

- ✅ 組み込みレシピ `number` / `text` による変換（`ask` の入力を計算に使える）
- ✅ `count` の文字列対応、`contains` / `replace` / `slice` / `trim` / `upper` / `lower` / `split` / `join`
- ✅ 文字列への添字アクセス（読み取り専用）

## 📖 Phase 6: 辞書

- ✅ `{"キー": 値}` リテラル・空の辞書、キー参照と書き換え・追加
- ✅ 組み込みレシピ `keys` / `values` / `has` / `remove`、`count` の辞書対応
- ✅ 表示形式・辞書同士の `+`・中身の等値比較・参照の受け渡し

## 🛟 Phase 7: エラー処理

- ✅ `try { ... } rescue { ... }` で実行エラーを受け止めて代わりの処理へ進む
- ✅ `rescue problem { ... }` で行番号付きメッセージを文字列として受け取る
- ✅ 構文エラー・Ctrl-C・深すぎる再帰は対象外、`serve` は素通り、`ask` の入力終了は対象

## 🔁 Phase 8: 条件繰り返しと中断・継続

- ✅ `while 条件 { ... }`：条件が成り立つ間繰り返す（毎回評価、真偽値必須）
- ✅ `break;` / `continue;`：`repeat` / `while` の一番内側だけに効く
- ✅ 無限ループへの備え：`while` 1 回の実行は 100 万回まで

## 🔢 Phase 9: 数値まわりの組み込み

- ✅ 丸め `floor` / `ceil` / `trunc` / `round`（四捨五入）、`abs`、`min` / `max`
- ✅ `sqrt` / `power`、余り演算子 `%`
- ✅ `random(下限, 上限)` と `seed(種)`（種を固定すると同じ並びを再現できる）

## 📚 Phase 10: ファイル分割

- ✅ `import "recipes.asl";`：別ファイルのレシピ定義・変数を
  書いた場所で取り込む（拡張子 `.asl` は省略可、相対パスは
  取り込むファイルのフォルダ基準）
- ✅ 同じファイルの二重取り込みは 1 回だけ、循環取り込みは検出して
  日本語エラー
- ✅ 取り込んだファイルのエラーは `ファイル名:行番号:` で場所を示す。
  対話モードでは作業フォルダ基準で取り込める

## 📅 Phase 11: 日付・時刻

- ✅ `today()` / `now()`：現在の日付・時刻（ローカル時刻）を
  `"2026-12-23"` / `"2026-12-23 13:05:09"` の文字列で返す
- ✅ `date(年, 月, 日)` / `datetime(年, 月, 日, 時, 分, 秒)` と
  `year` / `month` / `day` / `hour` / `minute` / `second` /
  `weekday`（日本語）による要素の取り出し
- ✅ `add_days` / `add_hours` / `add_minutes` / `add_seconds`、
  `days_between` / `seconds_between`、
  `format_date(日時, "YYYY年MM月DD日（W）")`
- ✅ 現在時刻の取得先は評価器へ差し込める（テストで固定できる）

## 📁 Phase 12: ファイルの読み書き

- ✅ `read_file(パス)` / `write_file(パス, 内容)` /
  `append_file(パス, 内容)` / `file_exists(パス)`
- ✅ 相対パスは作業フォルダ基準（`import` の基準とは違う）。
  内容は UTF-8 の文字列で、改行変換はしない
- ✅ 見つからない・ディレクトリ・UTF-8 でない・書けない場合は
  行番号付きの日本語エラー（`try` / `rescue` で受け止められる）

## 🧾 Phase 13: JSON の読み書き

- ✅ `parse_json(文字列)` / `to_json(値)`：辞書・リスト・文字列・
  数値・真偽値を JSON 文字列と相互に変換する（往復しても等しい）
- ✅ 言語に無い `null`・形の違う JSON・大きすぎる数値・深すぎる
  入れ子は行番号付きの日本語エラー（`try` / `rescue` で受け止め
  られる）。自分自身を含む値は `to_json` できない

## 🧺 Phase 14: リスト操作の拡充

- ✅ `sort(list)`：数値だけ・文字列だけのリストを小さい順に
  並び替えた新しいリストを返す（混ざった型・真偽値・入れ子は
  日本語エラー。元のリストは変わらない）
- ✅ `reverse(list)`：逆順の新しいリスト、`index_of(list, 値)`：
  最初の位置（無ければ `-1`）、`contains(list, 値)`：含むかの確認
  （比べ方は `==` と同じ）
- ✅ `sum(list)`：合計（空は `0`）、`average(list)`：平均
  （空は日本語エラー）。要素は数値だけ

## ⌨️ Phase 15: コマンドライン引数

- ✅ `asl run shopping.asl 卵 牛乳` のファイル名の後ろの引数を、
  組み込みレシピ `args()` で文字列のリストとして受け取る
  （無ければ空のリスト。数として使うときは `number` で変換）
- ✅ `-` で始まる引数もそのまま渡り、先頭の `--` は区切り。
  対話モードでも `asl repl 卵 牛乳` の形で渡せる
- ✅ 呼び出すたびに新しいリストを返す（書き換えが次に届かない）

## 🌡️ Phase 16: 環境変数の読み取り

- ✅ `env("名前")` で環境変数の値を文字列として受け取る
  （無ければ空の文字列。`env("名前", "既定値")` で既定値を渡せる。
  空の文字列が設定されている場合は既定値を使わない）
- ✅ `has_env("名前")` で設定されているか確かめる。
  読み取り専用で、書き換えはしない
- ✅ 名前が文字列でない・空・`=` を含む、既定値が文字列でない
  場合は行番号付きの日本語エラー（`try` / `rescue` で受け止め
  られる）

## ⏳ Phase 17: 待つ（時間待ち）

- ✅ `wait(秒数)`：指定した秒数だけ待つ（小数可、待った秒数を
  そのまま返す）。0 秒から 3600 秒（1 時間）まで
- ✅ 負の数・上限超え・数値でない値は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）
- ✅ 待っている間の Ctrl-C は中断として外へ出す。待つ処理は
  評価器へ差し込める（テストでは実際に待たない）

## 🔍 Phase 18: 型の確認

- ✅ `type_of(値)`：型名を日本語の文字列で返す
  （数値・文字列・真偽値・リスト・辞書）
- ✅ `is_number(値)` / `is_text(値)` / `is_boolean(値)` /
  `is_list(値)` / `is_dict(値)`：型ごとの判定を真偽値で返す
- ✅ 数値は整数と小数を区別しない型のまま、`is_integer(値)` /
  `is_decimal(値)` で値の形だけを確かめられる
  （`2.0` は整数、`2.5` は小数。真偽値は数値ではない）

## 🧾 Phase 19: 文字列の整形（埋め込み）

- ✅ `format(書式, 値...)`：書式文字列の `{}` に値を埋め込む。
  `{0}` の位置指定で並び替え・繰り返し、`{{` / `}}` で波括弧
  そのものを書ける
- ✅ `{:.2f}` の小数点以下の桁数（省略時は 2 桁、丸めは
  `round` と同じ四捨五入）、`{:.1%}` の百分率、`{:d}` の整数、
  `{:,}` の桁区切り、`{:+}` の符号、`{:08}` の 0 埋め
- ✅ `{:>6}` / `{:<6}` / `{:^6}` の幅と寄せ方（埋める文字も
  指定可、幅は文字数）、`{:.2s}` の切り詰め
- ✅ 値が足りない・余る、書式が正しくない場合は行番号付きの
  日本語エラー（`try` / `rescue` で受け止められる）

## 🧺 Phase 20: 並び替えの指定（降順・キー）

- ✅ `sort(list, "desc")`：大きい順（降順）の新しいリストを返す
  （省略・`"asc"` は従来どおり小さい順）
- ✅ `sort_by(list, "キー")`：辞書のリストをキーの値の順に
  並び替える（`"desc"` で降順）。キーの値は数値だけ・
  文字列だけ
- ✅ 元のリストは変えず、同じ値の並びは元の順のまま。
  無いキー・辞書でない要素・向きの書き間違いは行番号付きの
  日本語エラー（`try` / `rescue` で受け止められる）

## 🧺 Phase 21: 重複除去と集合演算

- ✅ `unique(list)`：重複を取り除いた新しいリストを返す
  （最初に現れた順のまま）
- ✅ `union(a, b)` / `intersection(a, b)` / `difference(a, b)` /
  `symmetric_difference(a, b)`：リスト同士の集合演算。
  並びは最初に現れた順
- ✅ 比べ方は `==` と同じ（入れ子は中身で比べ、`1` と `1.0` は
  同じ、`1` と `true` は別）。元のリストは変えず、リストで
  ない引数や引数の個数違いは行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧺 Phase 22: 集計（グループ化・数え上げ）

- ✅ `tally(list)`：値ごとの件数を
  `{"value": 値, "count": 件数}` のリストで返す
  （最初に現れた順）
- ✅ `group_by(list, "キー")`：辞書のリストをキーの値ごとに
  `{"key": キーの値, "items": [要素...]}` へまとめる
- ✅ `count_by(list, "キー")`：キーごとの件数を
  `{"key": キーの値, "count": 件数}` のリストで返す
- ✅ 比べ方は `==` と同じ（入れ子は中身で比べ、`1` と `1.0` は
  同じ、`1` と `true` は別）。元のリストは変えず、無いキー・
  辞書でない要素・リストでない引数は行番号付きの日本語
  エラー（`try` / `rescue` で受け止められる）

## 📐 Phase 23: 数学の拡充（三角関数・対数など）

- ✅ `pi()` / `e()` / `tau()`：定数を引数なしの組み込みで返す
- ✅ `sin` / `cos` / `tan` / `asin` / `acos` / `atan` / `atan2` /
  `hypot`：三角関数と斜辺。角度はラジアンで、`radians(度)` /
  `degrees(角度)` で変換できる
- ✅ `exp` / `log`（底の指定可）/ `log10` / `log2`：指数・対数
- ✅ 定義域の外・大きすぎる入力や結果は行番号付きの日本語
  エラー（`try` / `rescue` で受け止められる）

## 🔤 Phase 24: 文字列の拡充（繰り返し・埋め・行分割）

- ✅ `repeat_text(文字列, 回数)`：文字列を指定した回数だけ
  繰り返す（0 回は空の文字列）
- ✅ `pad_left(文字列, 幅, 埋める文字)` /
  `pad_right(文字列, 幅, 埋める文字)` /
  `pad_center(文字列, 幅, 埋める文字)`：指定した文字数まで
  埋める（埋める文字は省略でき、省略時は半角空白）
- ✅ `split_lines(文字列)`：改行（LF / CRLF / CR）ごとに
  分けてリストにする
- ✅ 繰り返しと埋めの結果は 100 万文字まで。大きすぎる結果や
  形の違う指定は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 25: ファイル操作の拡充（一覧・削除など）

- ✅ `list_files(フォルダ)`：フォルダ直下の名前の一覧を
  文字コード順のリストで返す（引数なしは作業フォルダ。
  ファイルもフォルダも隠しファイルも含み、入れ子はたどらない）
- ✅ `folder_exists(パス)` / `make_folder(パス)`：フォルダの
  存在確認と作成（すでにフォルダがあればそのまま成功。
  親フォルダは作らない）
- ✅ `delete_file(パス)` / `rename_file(元, 先)` /
  `copy_file(元, 先)` / `file_size(パス)`：ファイルの削除・
  名前変更・複写・大きさ（バイト数）
- ✅ フォルダの削除・移動先への上書き・無い対象は行番号付きの
  日本語エラーで止める（`try` / `rescue` で受け止められる）

## 📊 Phase 26: CSV の読み書き

- ✅ `parse_csv(文字列)` / `to_csv(行のリスト)`：CSV 文字列と
  行（文字列のリスト）のリストを相互に変換する
- ✅ `parse_csv_records(文字列)` /
  `to_csv_records(辞書のリスト)`：1 行目を見出しとして、
  辞書のリストと相互に変換する（見出しはキーが最初に現れた順、
  無いキーの場所は空の値）
- ✅ 区切りはカンマだけ。読んだ値はすべて文字列で、引用符で
  囲んだ中のカンマ・引用符・改行は値の一部。改行は
  LF / CRLF / CR、先頭の BOM と空行は読み飛ばす
- ✅ 列数が最初の行と違う行・空や重なった見出し・引用符の
  対応違いは行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 27: 正規表現

- ✅ `pattern_matches(文字列, パターン)` /
  `pattern_full_matches(文字列, パターン)`：一致確認
  （どこかに一致するか、全体が一致するか）
- ✅ `pattern_find(文字列, パターン)` /
  `pattern_find_all(文字列, パターン)` /
  `pattern_groups(文字列, パターン)`：取り出し（最初の一致、
  すべての一致、全体とグループ）
- ✅ `pattern_replace(文字列, パターン, 置き換える文字列)` /
  `pattern_split(文字列, パターン)`：置換（`$1` などで
  グループを差し込める）と分割
- ✅ 最後の引数に指定（`"i"` 大小を区別しない、`"m"` `^` `$`
  が行頭・行末にも一致、`"s"` `.` が改行にも一致）を書ける
- ✅ 重すぎるパターン（2 回以上繰り返すグループの中の
  繰り返しや `|`、後方参照、先読み・後読み）と、パターンの
  形の誤りは行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 28: ハッシュと符号化

- ✅ `hash_sha256(文字列)` / `hash_sha512(文字列)`：
  文字列（UTF-8）のハッシュを小文字の 16 進数で返す
  （元には戻せず、暗号化ではない）
- ✅ `encode_base64(文字列)` / `decode_base64(文字列)`、
  `encode_hex(文字列)` / `decode_hex(文字列)`、
  `encode_url(文字列)` / `decode_url(文字列)`：符号化と復号
  （空白は `%20`、`+` は `+` そのものとして読む）
- ✅ 形の違う文字列・UTF-8 として読めない中身・上限
  （入力と結果は 1000000 文字まで）を超えた場合は
  行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）

## 🎲 Phase 29: 乱数と種の拡充

- ✅ `random_decimal()`：0 以上 1 未満の小数の乱数
- ✅ `random_decimal_between(下限, 上限)`：下限以上・上限未満の
  小数の乱数（下限と上限が同じならその値）
- ✅ `random_choice(list)` / `random_sample(list, 個数)` /
  `random_shuffle(list)`：リストから 1 つ選ぶ・重複なしに
  抽出する・並び替えた新しいリストを返す
  （元のリストは変えない）
- ✅ `seed("言葉")`：文字列でも種を固定できる。整数・小数・
  選択はすべて同じ並びを使い、種を固定すれば再現できる
- ✅ 空のリストからの選択・個数の範囲外・下限が上限より
  大きい範囲は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 30: 辞書とリストの拡充

- ✅ `merge_dicts(a, b)`：辞書の結合（同じキーは右側の値）。
  `get_or(dict, "キー", 既定値)`：無いキーに既定値を返す
  取り出し
- ✅ `pick(dict, ["キー", ...])` / `omit(dict, ["キー", ...])`：
  指定したキーだけを残す・取り除く絞り込み
  （`pick` は指定した順、`omit` は元の並び）
- ✅ `entries(dict)` / `from_entries(組のリスト)`：
  `{"key": キー, "value": 値}` のリストと辞書の相互変換
- ✅ `first(list)` / `last(list)`：先頭と末尾の要素。
  `take(list, 個数)` / `drop(list, 個数)`：先頭からの
  切り取りと読み飛ばし
- ✅ `flatten(list)`：入れ子のリストを 1 段だけ平らにする。
  `chunk(list, 大きさ)`：指定した大きさごとに分ける。
  `zip_lists(a, b)`：同じ位置同士を対応付ける。
  `pluck(list, "キー")`：辞書のリストから同じキーの値を集める
- ✅ どれも元の辞書・リストは変えない。無いキー・形の違う
  要素や組・重なったキー・空のリストの先頭と末尾・長さの
  違う対応付けは行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 31: 日時の拡充

- ✅ `add_weeks(日付, 数)` / `add_months(日付, 数)` /
  `add_years(日付, 数)`：週・月・年の加減（足した先に
  その日が無ければその月の最後の日に寄せる）
- ✅ `months_between(開始, 終了)` /
  `years_between(開始, 終了)`：まるごとの月・年の差
  （符号付き、時刻は見ない）
- ✅ `weekday_number(日付)`（月曜が 1）/ `is_weekend(日付)` /
  `is_leap_year(日付)` / `days_in_month(日付)` /
  `start_of_month(日付)` / `end_of_month(日付)`
- ✅ 日付だけの入力は日付のまま、日時入力は時刻を保って
  日時で返す。範囲を超える加算・形の違う入力は
  行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）

## 📈 Phase 32: 統計の拡充

- ✅ `median(list)`：中央値（偶数個なら真ん中 2 つの平均）。
  `mode(list)` / `modes(list)`：最頻値（同点のとき `mode` は
  一番小さい値、`modes` は全部を小さい順のリスト）
- ✅ `variance(list)` / `standard_deviation(list)`：分散と
  標準偏差（母集団）。`sample_variance(list)` /
  `sample_standard_deviation(list)`：標本の分散と標準偏差
  （要素数 - 1 で割る。2 個以上が必要）
- ✅ `quartiles(list)`：第 1 四分位数・中央値・第 3 四分位数。
  `percentile(list, 百分位)`：百分位数（要素と要素の間は
  線形補間）。`minimum(list)` / `maximum(list)`：最小と最大
- ✅ 対象は数値だけの空でないリストで、元のリストは
  並び替わらない。空のリスト・数値でない要素・範囲外の
  百分位は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 33: 文字列の拡充 2

- ✅ `starts_with(文字列, 部分)` / `ends_with(文字列, 部分)`：
  先頭・末尾の確認（空の部分はどの文字列でも `true`）
- ✅ `count_text(文字列, 部分)`：出現回数（重ならないように
  左から数える）。`find_text(文字列, 部分)`：最初の
  出現位置（0 始まり。無ければ `-1`）
- ✅ `take_text(文字列, 文字数)` / `drop_text(文字列, 文字数)`：
  先頭からの切り取りと読み飛ばし（多く指定したらある分だけ）
- ✅ `split_words(文字列)`：空白の連続を区切りにした単語の
  リスト。`wrap_text(文字列, 幅)`：指定した文字数に
  折り返した行のリスト（元の改行と空行は保ち、幅より
  長い単語は文字の境目で切る）
- ✅ 空の探す文字列・負の文字数・1 未満の幅は行番号付きの
  日本語エラー（`try` / `rescue` で受け止められる）

## 📁 Phase 34: ファイル操作の拡充 2

- ✅ `read_lines(パス)`：ファイルを行のリストとして読む
  （改行は LF / CRLF / CR。最後の改行の後ろに空の行は
  作らず、空のファイルは 0 行、途中の空行は残る）
- ✅ `write_lines(パス, 行のリスト)`：各行の後ろに LF を
  付けて上書きする（空のリストは空のファイル）
- ✅ `append_line(パス, 行)` /
  `append_lines(パス, 行のリスト)`：行を追記する
  （無ければ作る。既存の末尾に改行が無ければ区切りの
  LF を先に足す）
- ✅ `join_path(フォルダ, 名前, ...)`：2 個以上の部分を
  つなぐ（2 つ目以降の絶対パスはエラー）。
  `path_name(パス)` / `path_folder(パス)` /
  `path_extension(パス)`（点なし）/ `path_stem(パス)` /
  `is_absolute_path(パス)`：パス文字列の操作
  （実在は確かめない）
- ✅ 改行を含む行・形の違う行のリスト・空や文字列でない
  パスは行番号付きの日本語エラーで止める
  （`try` / `rescue` で受け止められる。形の誤りでは
  既存の内容を消したり足したりしない）

## 🔢 Phase 35: 数値の拡充 2

- ✅ `divide_trunc(a, b)`：商を 0 の側へ切り捨てる除算
  （`-7` を `2` で割ると `-3`）。`sign(数値)`：符号
  （正は `1`、負は `-1`、0 は `0`）
- ✅ `clamp(値, 下限, 上限)`：範囲への収め。
  `between(値, 下限, 上限)`：両端を含む範囲の確認
  （下限が上限より大きい形はエラー）
- ✅ `lerp(開始, 終了, 割合)`：線形補間（割合が 0 から
  1 の外でも同じ直線で伸ばす）。
  `inverse_lerp(開始, 終了, 値)`：割合の取り出し。
  `map_range(値, 変換前の下限, 変換前の上限, 変換後の下限,
  変換後の上限)`：範囲の変換
- ✅ `gcd(a, b)` / `lcm(a, b)`：最大公約数と最小公倍数
  （0 との最小公倍数は `0`）。`is_even(整数)` /
  `is_odd(整数)`：偶奇。`round_to(数値, 桁数)`：
  小数点以下の桁数を指定した丸め（負の桁数は十の位・
  百の位などへの丸め）
- ✅ 0 で割る・下限が上限より大きい・補間の開始と終了が
  同じ・整数でない値・範囲外の桁数は行番号付きの
  日本語エラー（`try` / `rescue` で受け止められる）

## 🧺 Phase 36: リストの拡充 2

- ✅ `range_list(開始, 終了)`：両端を含む整数のリスト。
  `range_list(開始, 終了, 刻み)` で刻みも指定でき、
  省略時は開始と終了の向きに合わせて 1 ずつ進む
  （終了にちょうど届かない刻みでは超える手前で止まる）
- ✅ `rotate(list, 個数)`：回転。正の数は末尾の要素を
  先頭へ回し、負の数はその逆。要素数以上の回転は
  一周分を読み飛ばす
- ✅ `insert_at(list, 位置, 値)` /
  `remove_at(list, 位置)` /
  `replace_at(list, 位置, 値)` /
  `swap_at(list, 位置, 位置)`：位置を指定した挿入・
  削除・置換・交換（位置は 0 始まり。挿入だけは
  要素数と同じ位置で末尾へ足せる）
- ✅ `remove_value(list, 値)`：最初に見つかった値の削除。
  `replace_value(list, 古い値, 新しい値)`：見つかった
  全部の置換。`count_value(list, 値)`：値の個数。
  `last_index_of(list, 値)`：最後に見つかった位置
  （無ければ `-1`）。値の比べ方は `==` と同じ
- ✅ `slice_list(list, 開始位置, 終了位置)`：部分リスト
  （終了位置の要素は含めない）。
  `repeat_value(値, 個数)`：同じ値を繰り返したリスト
- ✅ どれも元のリストは変えない。刻みが 0・向きが
  合わない、位置が範囲外、無い値の削除・置換、
  部分リストの範囲の誤り、結果が 1000000 個を超える形は
  行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）

## 📖 Phase 37: 辞書の拡充 2

- ✅ `map_values(dict, "text")`：全ての値の変換。変換は
  `"text"` / `"number"` / `"upper"` / `"lower"` / `"trim"` で
  指定し、変換できない値はキー名付きで知らせる
- ✅ `filter_type(dict, "数値")`：型による絞り込み
  （型の名前は `type_of` と同じ日本語）。
  `keep_value(dict, 値)` / `drop_value(dict, 値)`：
  値による絞り込み。値の比べ方は `==` と同じ
- ✅ `invert_dict(dict)`：キーと値の反転（値は文字列だけ、
  重なった値はエラー）。`rename_keys(dict, {"旧": "新"})`：
  キーの改名。`fill_defaults(dict, 既定値の辞書)`：
  無いキーだけを既定値で埋める
- ✅ `get_path(dict, ["材料", "卵"])`：入れ子の取り出し。
  `get_path_or(dict, パス, 既定値)`：既定値付きの取り出し
- ✅ `has_value(dict, 値)` / `keys_with_value(dict, 値)`：
  値による検索。`zip_dict(キーのリスト, 値のリスト)`：
  対応付けによる辞書の作成
- ✅ `sort_dict_by_key(dict)` / `sort_dict_by_value(dict)`：
  キー・値による並び替え（向きは省略・`"asc"` が
  小さい順、`"desc"` が大きい順）
- ✅ どれも元の辞書は変えない。形の違う入力は
  行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）

## 🔤 Phase 38: 文字列の拡充 3

- ✅ `count_lines(文字列)` / `count_words(文字列)`：
  行数・単語数の数え上げ（分け方は `split_lines` /
  `split_words` と同じ）
- ✅ `find_last_text(文字列, 部分)`：最後の出現位置
  （無ければ `-1`）
- ✅ `replace_times(文字列, 探す文字列, 置き換える文字列,
  回数)`：左から指定した回数までの置換（0 回はそのまま）
- ✅ `remove_prefix(文字列, 部分)` /
  `remove_suffix(文字列, 部分)`：先頭・末尾の取り除き。
  `trim_left(文字列)` / `trim_right(文字列)`：
  片側だけの空白の除去
- ✅ `indent_lines(文字列, 行頭に付ける文字列)`：
  空でない行の字下げ。`dedent_lines(文字列)`：
  共通する先頭の空白の取り除き。`number_lines(文字列)`：
  行番号付け。`join_lines(行のリスト)`：改行による結合
- ✅ 行の整形は改行を LF にそろえ、最後の改行は付けない。
  形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 39: 日付と時刻の拡充 2

- ✅ `weekday_short(日付)`：曜日の 1 文字。
  `is_weekday(日付)`：平日かどうか。
  `date_text(日付)`：日本語の日付表記
- ✅ `day_of_year(日付)`：年内の通日。
  `week_of_year(日付)`：ISO 週番号。
  `quarter(日付)`：四半期
- ✅ `start_of_week(日付)` / `end_of_week(日付)`：
  週（月曜始まり）の初めと終わり。
  `start_of_year(日付)` / `end_of_year(日付)`：
  年の初めと終わり
- ✅ `minutes_between(開始, 終了)` /
  `hours_between(開始, 終了)` /
  `weeks_between(開始, 終了)`：まるごとの分・時間・週
  （0 の側へ切り捨て）。`duration_text(秒数)`：
  期間の日本語表記
- ✅ `add_business_days(日付, 数)`：土日を飛ばした
  営業日の加減。`business_days_between(開始, 終了)`：
  開始を含まず終了を含む平日の数
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 40: ファイルとパスの拡充 2

- ✅ `path_exists(パス)`：種類を問わない存在確認
  （壊れたリンクも「ある」）。`path_kind(パス)`：種類
  （「ファイル」/「フォルダ」/「リンク」/「その他」/
  「なし」）
- ✅ `touch_file(パス)`：空のファイルを用意する
  （あれば中身を変えず更新日時だけ今にする）。
  `ensure_folder(パス)`：途中のフォルダまで用意する。
  `delete_folder(パス)`：空のフォルダだけを削除する
- ✅ `list_files_recursive(フォルダ)`：入れ子のファイルの
  相対パス一覧（引数なしで作業フォルダ、リンクは
  たどらない）。`folder_size(フォルダ)`：大きさの合計。
  `file_modified(パス)`：更新日時
- ✅ `replace_extension(パス, 拡張子)`：拡張子の付け替え
  （空の文字列で取り除く）。`path_parts(パス)`：部分の
  リスト。`normalize_path(パス)`：`.` や `..` の整理。
  `relative_path(パス, 基準フォルダ)`：基準からの相対パス
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧾 Phase 41: データ形式の拡充

- ✅ `is_valid_json(文字列)`：JSON として読めるかの検証
  （`null` を含む形は `false`）。
  `format_json(文字列)`：字下げした整形。
  `minify_json(文字列)`：空白を除いた圧縮。
  `to_json_pretty(値)`：値を字下げして書く
  （幅は 0 から 8、省略時 2）
- ✅ `parse_json_lines(文字列)` /
  `to_json_lines(リスト)`：1 行 1 件の JSON Lines の
  読み書き（空行は読み飛ばす）
- ✅ `is_valid_csv(文字列)`：列数のそろった形かの検証。
  `csv_header(文字列)`：最初の行（見出し）の取り出し
  （空の CSV は空のリスト）
- ✅ CSV の読み書き 4 件に区切り文字の引数を追加
  （省略時はカンマ。`";"` やタブ区切りの `"tab"`）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 42: 正規表現の拡充

- ✅ `pattern_count(文字列, パターン)`：一致の数。
  `pattern_find_last`：最後の一致（無ければ空の文字列）。
  `pattern_position` / `pattern_last_position`：最初・最後の
  一致の位置（0 始まり、無ければ -1）
- ✅ `pattern_groups_all`：すべての一致をグループのリストの
  リストで返す。`pattern_named_groups`：最初の一致の
  名前付きグループを辞書で返す（一致しなければ空の辞書）
- ✅ `pattern_replace_first`：最初の 1 件だけ置換。
  `pattern_replace_times(文字列, パターン, 置き換える文字列,
  回数)`：左から指定の回数まで（0 はそのまま）。
  `pattern_remove`：一致をすべて取り除く
- ✅ `pattern_split_limit(文字列, パターン, 件数)`：件数の
  上限までで分け、残りは最後の要素に残す
- ✅ `pattern_escape(文字列)`：記号を文字そのものとして
  探せる形へ変換。`is_valid_pattern(パターン)`：使える
  パターンかの検証（重すぎる形も `false`）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 43: 符号化とハッシュの拡充

- ✅ `hash_sha384(文字列)`：96 桁のハッシュ。
  `checksum_crc32(文字列)` / `checksum_adler32(文字列)`：
  壊れていないかを確認する短い数（0 以上の整数）
- ✅ `is_valid_base64(文字列)` / `is_valid_hex(文字列)` /
  `is_valid_url_encoded(文字列)`：形として読めるかの検証
- ✅ `encode_base64_url(文字列)` /
  `decode_base64_url(文字列)`：URL に置ける Base64。
  `base64_to_hex(文字列)` / `hex_to_base64(文字列)`：
  文字列に戻さない形の変換
- ✅ `encode_html(文字列)` / `decode_html(文字列)`：
  HTML の中で文字として表示される形との往復
- ✅ `hash_matches(文字列, ハッシュ値)`：長さから方式を
  決めた比較（大文字・小文字は区別しない）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 44: 統計の拡充 2

- ✅ `value_range(list)`：範囲（最大 - 最小）。
  `interquartile_range(list)`：四分位範囲
- ✅ `mean_absolute_deviation(list)` /
  `median_absolute_deviation(list)`：平均・中央値からの
  絶対偏差。`coefficient_of_variation(list)`：変動係数
  （標準偏差 ÷ 平均の絶対値。平均が 0 ならエラー）
- ✅ `geometric_mean(list)` / `harmonic_mean(list)`：
  幾何・調和平均（正の数値だけ）。
  `root_mean_square(list)`：二乗平均。
  `trimmed_mean(list, 割合)`：刈り込み平均
  （割合は 0 以上 50 未満、切り取る個数は切り捨て）
- ✅ `deciles(list)`：10% 刻みの十分位数 9 個
- ✅ `covariance(list, list)` /
  `sample_covariance(list, list)`：共分散（母集団と標本）。
  `correlation(list, list)`：相関（-1 から 1。一定の値
  だけのリストを含むとエラー）
- ✅ 対象は数値だけの空でないリストで、2 つのリストは
  同じ長さ。元のリストは並び替わらない。形の違う入力は
  行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）

## 🎲 Phase 45: 乱数の拡充 2

- ✅ `weighted_choice(list, 重み)`：重み付きの抽選
  （重み 0 の候補は選ばれない）。
  `random_choices(list, 個数)`：復元抽出。
  `random_chance(確率)`：確率判定
- ✅ `random_normal(平均, 標準偏差)`：正規分布。
  `random_triangular(下限, 上限[, 最頻値])`：三角分布。
  `random_exponential(平均)`：指数分布
- ✅ `random_poisson(平均)`：ポアソン分布（平均は 0 から
  100 まで）。`random_binomial(回数, 確率)`：二項分布。
  `random_geometric(確率)`：幾何分布
- ✅ `roll_dice(個数, 面数)`：サイコロの出目のリスト。
  `random_lottery(個数, 最大値)`：宝くじ式の抽選
  （小さい順）。`random_walk(歩数)`：ランダムウォーク
- ✅ どれも同じ生成器の並びを使い、`seed` で種を固定
  すれば再現できる。元のリストは変えない。形の違う入力は
  行番号付きの日本語エラー（`try` / `rescue` で
  受け止められる）

## 🔢 Phase 46: 数値の拡充 3

- ✅ `factorial(整数)`：階乗（0 から 1000 まで）。
  `is_prime(整数)`：素数判定（2 未満は `false`）
- ✅ `divisors(整数)`：正の約数の小さい順のリスト。
  `prime_factors(整数)`：重複も含めた素因数のリスト
  （どちらも 1000000000000 以下の整数が対象）
- ✅ `digit_sum(整数)` / `digit_count(整数)`：各桁の和と
  桁数（符号は見ない）。`is_multiple_of(a, b)`：倍数判定。
  `is_coprime(a, b)`：互いに素かの判定
- ✅ `percent_of(全体, 部分)`：割合。
  `percent_change(もと, あと)`：変化率。
  `increase_by_percent` / `decrease_by_percent(値, 割合)`：
  割合だけの増減
- ✅ 整数まわりは整数値の小数も受け付け、割合まわりは
  有限の数値だけを扱う。形の違う入力は行番号付きの
  日本語エラー（`try` / `rescue` で受け止められる）

## 🧺 Phase 47: リストの拡充 3

- ✅ `map_list(list, 変換)`：要素の変換（`"text"` / `"number"` /
  `"upper"` / `"lower"` / `"trim"` / `"abs"` / `"negate"`）。
  `filter_list_type(list, 型)`：型による絞り込み
- ✅ `partition_value(list, 値)`：合うものと合わないものへの分割。
  `split_at(list, 位置)`：位置での分割。
  `windows(list, 大きさ)`：1 つずつずらした窓
- ✅ `concat_lists(list, list, ...)`：2 個以上の結合。
  `interleave(list, list)`：交互の結合。
  `transpose(list)`：行と列の入れ替え。
  `unzip_lists(list)`：組のリストの逆向き
- ✅ `enumerate_list(list)`：0 始まりの番号付け。
  `cumulative_sum(list)`：累積和。
  `differences(list)`：隣との差
- ✅ どれも元のリストは変えず、中身の値は参照で受け渡す。
  形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 48: 辞書の拡充 3

- ✅ `sum_values(dict)` / `average_values(dict)`：値の合計と平均。
  `min_entry(dict)` / `max_entry(dict)`：最小・最大の組。
  `type_counts(dict)`：型別の件数
- ✅ `common_keys(dict, dict)` / `diff_keys(dict, dict)` /
  `changed_keys(dict, dict)`：共通・左だけ・値の違うキー
- ✅ `deep_merge(dict, dict)`：深い結合。
  `flatten_dict(dict[, 区切り])`：入れ子の平ら化。
  `prefix_keys(dict, 接頭辞)`：接頭辞付け。
  `scale_values(dict, 倍率)`：倍率変換
- ✅ 集計と倍率変換は有限の数値だけが対象。どれも元の
  辞書は変えず、中身の値は参照で受け渡す。形の違う入力は
  行番号付きの日本語エラー（`try` / `rescue` で受け止められる）

## 🔤 Phase 49: 文字列の拡充 4

- ✅ `is_blank(文字列)` / `is_digits(文字列)` /
  `is_letters(文字列)` / `is_palindrome(文字列)`：判定。
  数字は全角を含む十進数字、文字は仮名・漢字・
  アルファベットなど。空の文字列は空白だけ・回文だけ true
- ✅ `capitalize_text(文字列)` / `title_case(文字列)` /
  `swap_case(文字列)` / `reverse_text(文字列)`：変換
- ✅ `collapse_spaces(文字列)`：空白の整形。
  `truncate_text(文字列, 文字数[, 省略記号])`：切り詰め。
  `ensure_prefix(文字列, 部分)` /
  `ensure_suffix(文字列, 部分)`：先頭・末尾の保証
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 50: 日付と時刻の拡充 3

- ✅ `is_valid_date(文字列)` / `is_valid_datetime(文字列)`：日付だけの形・時刻つきの形の判定。存在しない日付・時刻は `false`、文字列でない引数はエラー
- ✅ `is_before(a, b)` / `is_after(a, b)`：時刻まで比べた前後（日付だけの入力は 0 時）。`is_same_day(a, b)`：同じ日かどうか
- ✅ `is_between_dates(値, 下限, 上限)`：両端を含む範囲の判定。`clamp_date(値, 下限, 上限)`：範囲への寄せ（選ばれた側の形のまま返す）。`date_range(開始, 終了)`：両端を含む日付の並び（逆向きは空、1000000 個まで）
- ✅ `nth_weekday_of_month(年, 月, 曜日番号, 何番目か)`：第何曜日（月曜が 1・日曜が 7、-1 から -5 は末尾から）。
  `start_of_quarter(日付)` / `end_of_quarter(日付)`：四半期の初めと終わり。`age_on(誕生日, 対象日)`：満年齢
- ✅ 形の違う入力は行番号付きの日本語エラー（`try` / `rescue` で受け止められる）

## 📁 Phase 51: ファイルとパスの拡充 3

- ✅ `path_ancestors(パス)`：近い順の親フォルダ。
  `path_depth(パス)`：ルートを除く部分の数
- ✅ `path_extensions(パス)`：点なしの拡張子のリスト。
  `strip_extensions(パス)`：拡張子をすべて取り除く
- ✅ `is_relative_path(パス)` / `is_hidden_path(パス)` /
  `has_extension(パス[, 拡張子])`：相対・隠し・拡張子の判定
- ✅ `is_same_path(a, b)`：整理後に同じ場所か。
  `is_path_inside(パス, フォルダ)`：フォルダの中か（自身は含まない）。
  `common_path(a, b)`：共通の置き場所
- ✅ `with_path_name(パス, 名前)`：最後の名前の付け替え。
  `add_path_suffix(パス, 部分)`：最後の拡張子の前への付け足し
- ✅ 実在は確かめず、リンク先や大文字・小文字の同一視はしない。
  形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）


## 🧾 Phase 52: データ形式の拡充 2

- ✅ `is_valid_json_lines(文字列)`：JSON Lines の検証。
  `sort_json(文字列[, 幅])` / `to_json_sorted(値[, 幅])`：
  キーを文字コード順に並び替えた JSON。
  `json_keys(文字列)`：辞書の JSON のキー一覧
- ✅ `csv_shape(文字列[, 区切り])`：見出し行も含めた行数と列数。
  `csv_to_json(文字列[, 区切り])` /
  `json_to_csv(文字列[, 区切り])`：JSON と CSV の相互変換
- ✅ `parse_query_string(文字列)` / `to_query_string(dict)`：
  クエリ文字列。`parse_key_values(文字列)` /
  `to_key_values(dict)`：キーと値の行
- ✅ `parse_markdown_table(文字列)` /
  `to_markdown_table(行のリスト)`：Markdown 表
- ✅ 重なったキーや列数の違いなど、情報が失われる形は知らせる。
  形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 53: 正規表現の拡充 2

- ✅ `pattern_starts_with(文字列, パターン)` /
  `pattern_ends_with(文字列, パターン)`：先頭・末尾の一致。
  `pattern_matches_empty(パターン)`：空の文字列への一致
- ✅ `pattern_find_from(文字列, パターン, 開始位置)`：
  位置を指定した抽出。`pattern_positions(文字列, パターン)` /
  `pattern_spans(文字列, パターン)`：位置と範囲の一覧
- ✅ `pattern_named_groups_all(文字列, パターン)`：
  名前付きグループの全件。
  `pattern_group(文字列, パターン, グループ)`：
  番号か名前で指定したグループ 1 件
- ✅ `pattern_lines_matching(文字列, パターン)`：一致する行。
  `pattern_split_keep(文字列, パターン)`：区切りを残す分割
- ✅ `pattern_replace_last(文字列, パターン, 置き換える文字列)`：
  最後の 1 件だけ置換。
  `pattern_replace_group(文字列, パターン, グループ,
  置き換える文字列)`：グループだけ置換。
  `pattern_mask(文字列, パターン[, 伏せる文字])`：伏せ字
- ✅ 指定や上限・重いパターンの拒否は Phase 27 と同じ。
  形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 54: 符号化とハッシュの拡充 2

- ✅ `hash_sha224(文字列)` / `hash_sha3_256(文字列)` /
  `hash_sha3_512(文字列)`：56 / 64 / 128 桁のハッシュ。
  方式は名前に含める
- ✅ `is_valid_base64_url(文字列)` /
  `is_valid_base32(文字列)`：形の検証
- ✅ `encode_base32(文字列)` / `decode_base32(文字列)`：
  Base32 との往復。復号では小文字と埋め無しも可で、
  埋めの個数が合わない形と余りビットが 0 でない形は拒否
- ✅ `base64_to_base64_url(文字列)` /
  `base64_url_to_base64(文字列)` /
  `hex_to_base64_url(文字列)` /
  `base64_url_to_hex(文字列)`：形同士の変換
- ✅ `encode_url_plus(文字列)` /
  `decode_url_plus(文字列)`：空白を `+` にする
  フォーム形式の URL 符号化
- ✅ `checksum_matches(文字列, 数[, 種類])`：
  チェックサムの照合（省略時は CRC32）。
  `hash_matches` の 3 つ目の引数で方式を指定できる
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 55: 統計の拡充 3

- ✅ `skewness(list)` / `excess_kurtosis(list)`：歪度と
  超過尖度。母集団のモーメントで、一定の値だけはエラー
- ✅ `midrange(list)` / `midhinge(list)` / `trimean(list)`：
  中点系の代表値。`quintiles(list)`：五分位数
- ✅ `ranks(list)`：順位（同じ値は占める順位の平均）。
  `percentile_rank(list, 値)`：百分位順位
- ✅ `z_scores(list)`：標準化（一定の値だけなら全部 0）
- ✅ `winsorized_mean(list, 割合)`：ウィンザー化平均。
  `weighted_mean(list, 重み)`：重み付き平均
- ✅ `histogram_counts(list, 区間数)`：区間ごとの個数。
  `iqr_outliers(list)`：四分位範囲による外れ値（元の順）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🎲 Phase 56: 乱数の拡充 3

- ✅ `weighted_choices(list, 重み, 個数)`：重み付きの復元抽出。
  `weighted_sample(list, 重み, 個数)`：重み付きの重複なし
  抽出（個数は重みのある候補の数まで、引いた順）
- ✅ `random_partition(list, グループ数)`：並び替えて順番に
  配るグループ分け（個数の差は最大でも 1）。
  `random_derangement(list)`：元の位置に残らない並び替え。
  `random_order(個数)`：位置の順列
- ✅ `random_lognormal(平均, 標準偏差)` /
  `random_beta(α, β)` / `random_gamma(形, 尺度)` /
  `random_weibull(形, 尺度)` / `random_cauchy(位置, 尺度)` /
  `random_laplace(位置, 尺度)` /
  `random_negative_binomial(成功回数, 確率)` /
  `random_hypergeometric(全体, 当たり, 引く個数)`：分布
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 57: 整数と割合の拡充 2

- ✅ `is_perfect_square(整数)` / `is_perfect_cube(整数)`：
  平方数・立方数の判定。`integer_sqrt(整数)`：
  平方根の切り捨て（0 以上）
- ✅ `next_prime(整数)` / `prev_prime(整数)`：
  次・前の素数（1000000000000 以下、前の素数が
  無ければ `None`）。`prime_count(整数)`：
  その数以下の素数の個数（10000000 まで）
- ✅ `to_base(整数, 進数)` / `from_base(文字列, 進数)`：
  2 から 36 進数との変換。`digits_of(整数[, 進数])` /
  `from_digits(list[, 進数])`：桁のリストとの往復
- ✅ `simplify_fraction(分子, 分母)`：分数の約分。
  `percent_to_fraction(割合)`：割合から分数への変換。
  `compound_percent(値, 割合, 回数)`：
  割合の増減を繰り返したあとの値
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

大きな変更は ADR とテストを先に作成します。

## 🧺 Phase 58: リストの拡充 4

- ✅ `dedupe_adjacent(list)`：隣り合う重複の圧縮。
  `runs_of(list)`：同じ値の連続を `[値, 個数]` の
  組のリストにする
- ✅ `split_by_value(list, 値)`：区切りの値での分割
  （空の組も残る）。`pair_up(list)`：2 個ずつの
  組分け（奇数個なら最後は 1 個だけ）
- ✅ `indices_of(list, 値)`：値が現れる位置をすべて
  返す。`starts_with_list(list, list)` /
  `ends_with_list(list, list)`：先頭・末尾の一致
- ✅ `common_prefix(list)` / `common_suffix(list)`：
  リストのリストに共通する先頭・末尾の部分
- ✅ `move_to_front(list, 位置)` /
  `move_to_back(list, 位置)`：位置の要素を
  先頭・末尾へ移す
- ✅ `is_sorted_list(list[, 向き])`：並びの確認。
  `insert_sorted(list, 値)`：小さい順に並んだ
  リストへの挿入（同じ値の後ろへ入る）
- ✅ 元のリストは変えない。値の比べ方は `==` と同じ。
  形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 59: 辞書の拡充 4

- ✅ `map_keys(dict, 変換)`：キーの変換
  （`"upper"` / `"lower"` / `"trim"`、空・重なりは
  エラー）。`suffix_keys(dict, 接尾辞)` /
  `strip_key_prefix(dict, 接頭辞)`：接尾辞付けと
  接頭辞外し
- ✅ `unflatten_dict(dict[, 区切り])`：平ら化した
  キーを入れ子に戻す（衝突はエラー）
- ✅ `value_counts(dict)`：文字列の値ごとの件数。
  `median_values(dict)` / `product_values(dict)`：
  値の中央値と積
- ✅ `top_entries(dict, 個数)` /
  `bottom_entries(dict, 個数)`：上位・下位の組
- ✅ `has_path(dict, パス)` / `set_path(dict, パス, 値)` /
  `remove_path(dict, パス)`：入れ子のパス操作
- ✅ `dict_diff(dict, dict)`：`added` / `removed` /
  `changed` のキー一覧
- ✅ 元の辞書は変えない。値の比べ方は `==` と同じ。
  形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 60: 文字列の拡充 5

- ✅ `snake_case(文字列)` / `camel_case(文字列)` /
  `kebab_case(文字列)`：識別子の形式への変換
  （区切りと大文字の境目で単語を分ける）
- ✅ `normalize_text(文字列[, 形式])`：Unicode 正規化
  （省略時は `"NFC"`）。`strip_accents(文字列)`：
  アクセント・濁点の除去
- ✅ `squeeze_chars(文字列[, 対象文字])`：同じ文字の
  連続の圧縮。`rotate_text(文字列, 文字数)`：回転
  （負の数は逆向き）
- ✅ `split_chunks(文字列, 文字数)`：塊への分割。
  `split_sentences(文字列)`：文への分割
  （小数点は区切りにしない）
- ✅ `partition_text(文字列, 区切り)` /
  `rpartition_text(文字列, 区切り)`：区切りでの
  3 分割
- ✅ `is_ascii(文字列)` / `is_alphanumeric(文字列)`：
  ASCII・英数字だけかの判定
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 61: 日付と時刻の拡充 4

- ✅ `month_calendar(年, 月)`：月曜始まりの週ごとの
  日付の並び（月の外の日は 0）。`days_in_year(日付)`：
  その年の日数
- ✅ `next_weekday(日付, 曜日番号)` /
  `prev_weekday(日付, 曜日番号)`：その日を含めない
  前後の同じ曜日
- ✅ `fiscal_year(日付)` / `fiscal_quarter(日付)`：
  4 月始まりの年度とその四半期
- ✅ `japanese_era(日付)`：元号（改元の日から切り替え、
  1 年目は元年）。`eto(日付)`：干支。
  `zodiac_sign(日付)`：星座。`season(日付)`：季節
- ✅ `relative_day_text(日付, 基準日)`：今日・明日・
  何日後などの言い方
- ✅ `overlap_days(開始, 終了, 開始, 終了)`：期間同士の
  重なりの日数。`month_range(開始, 終了)`：
  両端の月を含む「年-月」の並び
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 62: ファイルとパスの拡充 4

- ✅ `absolute_path(パス)`：作業フォルダ基準の絶対パス
  （リンク先の解決はしない）。`split_path(パス)`：
  `[フォルダ, 名前]` の 2 分割
- ✅ `with_path_folder(パス, フォルダ)`：置き場所の
  付け替え。`add_path_prefix(パス, 付け足す部分)`：
  名前の先頭への付け足し
- ✅ `is_path_root(パス)`：ルートそのものかの判定
- ✅ `list_folders([フォルダ])` /
  `list_regular_files([フォルダ])`：直下のフォルダ・
  通常ファイルの名前一覧（リンクは入れない）
- ✅ `is_empty_folder(パス)` / `is_empty_file(パス)` /
  `is_symlink_path(パス)`：空・リンクの判定。
  `read_link(パス)`：リンク先の文字列
- ✅ `newest_file(フォルダ)` / `largest_file(フォルダ)`：
  直下の通常ファイルから新しい・大きいものを選択
  （同点は名前の小さい方、無ければ `None`）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧾 Phase 63: データ形式の拡充 3

- ✅ `is_valid_query_string(文字列)` /
  `is_valid_key_values(文字列)` /
  `is_valid_markdown_table(文字列)` /
  `is_valid_ini(文字列)`：既存形式の検証
- ✅ `parse_ini(文字列)` / `to_ini(dict)`：INI の読み書き
  （セクションの外のキーや重なりは知らせる）
- ✅ `json_lines_to_json(文字列[, 幅])` /
  `json_to_json_lines(文字列)`：JSON Lines と JSON の変換
- ✅ `csv_to_markdown_table(文字列[, 区切り])` /
  `markdown_table_to_csv(文字列[, 区切り])`：
  CSV と Markdown 表の変換
- ✅ `format_csv(文字列[, 区切り])`：CSV の整形。
  `sort_csv(文字列, 列[, 区切り])`：見出しの列による
  並び替え（同じ値の行は元の順のまま）
- ✅ `json_depth(値)`：入れ子の深さ
  （数値・文字列・真偽値は 0、空のリスト・辞書は 1）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 64: 正規表現の拡充 3

- ✅ `pattern_matches_at(文字列, パターン, 位置)`：
  指定した位置から始まる一致の判定
- ✅ `pattern_any_line_matches(文字列, パターン)` /
  `pattern_all_lines_match(文字列, パターン)`：
  行ごとの判定（行が無ければどちらも `false`）
- ✅ `pattern_group_count(パターン)` /
  `pattern_group_names(パターン)`：
  グループの個数と名前（番号の順）
- ✅ `pattern_before(文字列, パターン)` /
  `pattern_after(文字列, パターン)`：最初の一致の前後
  （一致が無ければ前は全体、後ろは空の文字列）
- ✅ `pattern_group_all(文字列, パターン, グループ)`：
  全一致の指定グループ。`pattern_find_nth(文字列,
  パターン, 何番目か)`：n 番目の一致
- ✅ `pattern_replace_nth(文字列, パターン,
  置き換える文字列, 何番目か)`：n 番目の置換。
  `pattern_remove_first` / `pattern_remove_last`：
  最初・最後の一致の取り除き
- ✅ `pattern_wrap_matches(文字列, パターン,
  前に付ける文字列, 後ろに付ける文字列)`：
  一致を囲む置換（空の一致も囲む）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 65: 符号化とハッシュの拡充 3

- ✅ `hash_sha3_224(文字列)` / `hash_sha3_384(文字列)` /
  `hash_blake2s(文字列)` / `hash_blake2b(文字列)`：
  56 / 96 / 64 / 128 桁のハッシュ。方式は名前に含める
- ✅ `is_valid_hash(ハッシュ値[, 方式])`：ハッシュ値の
  形の検証（方式省略時は 56 / 64 / 96 / 128 桁）。
  `hash_matches` の方式にも追加
- ✅ `encode_base85(文字列)` / `decode_base85(文字列)` /
  `is_valid_base85(文字列)`：Base85 との往復と検証
  （複数の書き方がある形は受け付けない）
- ✅ `encode_base32_hex(文字列)` /
  `decode_base32_hex(文字列)` /
  `is_valid_base32_hex(文字列)`：Base32hex との往復と検証
- ✅ `base32_to_hex(文字列)` / `hex_to_base32(文字列)`：
  文字列に戻さない形同士の変換
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 66: 統計の拡充 4

- ✅ `moving_average(list, 窓の大きさ)`：移動平均
  （個数は要素数 - 窓の大きさ + 1）。
  `exponential_moving_average(list, 重み)`：指数移動平均
  （重みは 0 より大きく 1 以下）
- ✅ `linear_slope(list, list)` /
  `linear_intercept(list, list)`：回帰直線の傾きと切片。
  `r_squared(list, list)`：当てはまりの割合
  （縦軸が一定なら 1）
- ✅ `spearman_correlation(list, list)`：順位相関
  （同点は占める順位の平均）
- ✅ `gini_coefficient(list)`：分布の偏り。
  `shannon_entropy(list)`：散らばり（ビット）。
  `standard_error(list)`：平均の標準誤差
- ✅ `pooled_standard_deviation(list, list)` /
  `cohens_d(list, list)`：まとめた標準偏差と平均の差の
  効果量（長さは違っていてもよい）
- ✅ `dense_ranks(list)` / `competition_ranks(list)`：
  同点の順位（1、2、2、3 と 1、2、2、4）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🎲 Phase 67: 乱数の拡充 4

- ✅ `random_student_t(自由度)` /
  `random_chi_squared(自由度)` /
  `random_f_distribution(自由度, 自由度)`：t・カイ二乗・
  F の分布（自由度は正）
- ✅ `random_pareto(形, 尺度)` /
  `random_rayleigh(尺度)` /
  `random_gumbel(位置, 尺度)` /
  `random_logistic(位置, 尺度)`：パレート・レイリー・
  ガンベル・ロジスティックの分布（尺度は 0 以上）
- ✅ `random_multinomial(回数, 確率)`：候補ごとの回数
  （合計は回数と一致。確率は合計が 1 でなくても
  割合に直す）。`random_dirichlet(α)`：合計が 1 の割合
- ✅ `weighted_order(list, 重み)`：全候補の重み付き順列
  （重み 0 の候補は元の順のまま最後）
- ✅ `random_pairs(list)`：2 つずつの組分け。
  `random_rotation(list)`：開始位置の回転。
  `random_interleave(list, list)`：順序を保った
  混ぜ合わせ
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 68: 整数と割合の拡充 3

- ✅ `is_triangular_number(整数)` /
  `triangular_number(整数)`：三角数の判定と計算
  （負の数は `false`、計算は 0 から 1000000 まで）
- ✅ `combinations(全体, 選ぶ個数)` /
  `permutations(全体, 選ぶ個数)`：組み合わせと順列
  （全体は 0 から 1000 まで、選ぶ個数は 0 から全体まで）
- ✅ `totient(整数)`：互いに素な数の個数
  （1 から 1000000000000 まで）。
  `divisor_count(整数)` / `divisor_sum(整数)`：
  約数の個数と合計（負の数は絶対値）。
  `is_perfect_number(整数)`：完全数の判定
  （0 以下は `false`）
- ✅ `digital_root(整数)`：桁の和の繰り返し（符号は
  見ない）。`reverse_digits(整数)`：桁の逆転
  （符号は保つ）。`is_palindrome_number(整数)`：
  回文数の判定（負の数は `false`）
- ✅ `fraction_to_percent(分子, 分母)`：分数から割合への
  変換（分母に 0 は渡せない）。
  `percent_difference(a, b)`：2 つの値の割合の差
  （絶対値の平均で割る。どちらも 0 なら 0）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧺 Phase 69: リストの拡充 5

- ✅ `take_while_value(list, 値)` /
  `drop_while_value(list, 値)`：先頭から同じ値が
  続く分の取り出しと落とし
- ✅ `every_nth(list, 間隔[, 開始位置])`：間隔を
  空けた抽出（間隔は 1 以上、開始位置は省略時 0）
- ✅ `pad_start_list(list, 長さ, 値)` /
  `pad_end_list(list, 長さ, 値)`：指定の長さまで
  前後を埋める（切り詰めない）
- ✅ `remove_range(list, 開始位置, 終了位置)`：
  範囲の削除（終了位置の要素は残る）。
  `insert_list_at(list, 位置, list)`：位置への
  リストの挿入（末尾も可）
- ✅ `arg_min(list)` / `arg_max(list)`：最小・最大の
  位置（同点は最初）。`longest_run(list)`：最長の
  連続。`all_equal(list)`：全部同じかの判定
- ✅ `prefixes(list)`：先頭からの部分リスト
  （空から全体まで）。`flatten_deep(list)`：深い
  平ら化（自分自身を含むリストはエラー）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 70: 辞書の拡充 5

- ✅ `reverse_dict(dict)`：並びの逆転。
  `strip_key_suffix(dict, 接尾辞)`：接尾辞で終わる
  キーだけを短くする（空になるキーと重なりはエラー）
- ✅ `take_entries(dict, 個数)` /
  `drop_entries(dict, 個数)`：先頭からの抽出
  （個数は 0 以上、要素数より多ければある分だけ）
- ✅ `filter_key_prefix(dict, 接頭辞)` /
  `filter_key_suffix(dict, 接尾辞)`：キーの
  始まり・終わりでの絞り込み
- ✅ `keys_by_value(dict)`：文字列の値ごとの
  キー集め。`add_dicts(dict, dict)` /
  `subtract_dicts(dict, dict)`：数値辞書の加減
  （片方にしかないキーは 0 として計算）
- ✅ `normalize_values(dict)`：合計が 1 になる
  割合化。`range_values(dict)` /
  `variance_values(dict)` / `stddev_values(dict)`：
  値の幅・母分散・標準偏差
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 71: 文字列の拡充 6

- ✅ `pascal_case(文字列)` / `constant_case(文字列)`：
  識別子形式への変換（単語分けは `snake_case` と同じ）。
  `sentence_case(文字列)`：文頭形式への変換
  （前後の空白を取り除く）
- ✅ `initials(文字列[, 区切り])`：頭文字の抽出。
  `first_word(文字列)` / `last_word(文字列)` /
  `longest_word(文字列)` / `shortest_word(文字列)`：
  単語の抽出（同点は先に現れた単語）
- ✅ `char_counts(文字列)`：文字ごとの出現回数。
  `most_common_char(文字列)`：最も多く現れる文字
  （空の文字列はエラー）
- ✅ `edit_distance(文字列, 文字列)`：編集距離
  （長さの積は 1000000 まで）。
  `contains_any(文字列, 候補)` /
  `contains_all(文字列, 候補)`：候補の包含判定
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 72: 日付と時刻の拡充 5

- ✅ `is_valid_time(文字列)`：時刻だけの形の判定
  （時:分、または時:分:秒）。`time_of_day(日時)` /
  `seconds_since_midnight(日時)`：時刻の抽出
  （日付だけの入力は 0 時）
- ✅ `is_same_month(日付, 日付)` /
  `is_same_year(日付, 日付)`：同月・同年の判定。
  `half_year(日付)`：半期（1〜6 月が 1、7〜12 月が 2）
- ✅ `start_of_fiscal_year(日付)` /
  `end_of_fiscal_year(日付)`：年度（4 月始まり）の
  初めと終わり（日時入力は時刻を保つ）
- ✅ `weekday_count_in_month(年, 月, 曜日番号)`：
  月の曜日の回数。`business_days_in_month(年, 月)`：
  土日を除く営業日の数（祝日は見ない）
- ✅ `days_remaining_in_month(日付)` /
  `days_remaining_in_year(日付)`：月末・年末までの
  残り日数（その日自身は数えない）。
  `iso_week_text(日付)`：ISO 週表記
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 73: ファイルとパスの拡充 5

- ✅ `is_valid_file_name(名前)`：1 つの名前として
  使えるかの判定（使えない文字・末尾の点や空白・
  予約名は `false`）。`is_readable_path(パス)` /
  `is_writable_path(パス)`：読み書き可否の判定
  （無いものは `false`）
- ✅ `ensure_extension(パス, 拡張子)`：拡張子の保証。
  `remove_extension(パス)`：最後の拡張子の取り除き。
  `with_path_stem(パス, 名前)`：拡張子を保つ付け替え
- ✅ `expand_home_path(パス)`：先頭の `~` の展開
  （`~名前` の形はエラー）。`current_folder()` /
  `home_folder()`：作業・ホームフォルダの取得
- ✅ `list_files_with_extension(フォルダ, 拡張子)`：
  拡張子別の一覧（リンクは入れない）。
  `count_entries([フォルダ])`：直下の件数
  （リンクや隠しものも含める）
- ✅ `oldest_file(フォルダ)` / `smallest_file(フォルダ)`：
  直下の通常ファイルから古い・小さいものを選択
  （同点は名前の小さい方、無ければ `None`）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧾 Phase 74: データ形式の拡充 4

- ✅ `parse_toml(文字列)` / `to_toml(dict)`：
  TOML の読み書き（日付・時刻は ISO 形式の文字列。
  辞書は `[表]`、辞書のリストは `[[表]]`）。
  `is_valid_toml(文字列)`：TOML の検証
- ✅ `ini_to_json(文字列[, 幅])` / `json_to_ini(文字列)`：
  INI と JSON の変換。`key_values_to_json(文字列[, 幅])` /
  `json_to_key_values(文字列)`：キーと値の行と JSON の変換
  （JSON 側は辞書だけ）
- ✅ `format_ini(文字列)`：INI の整形。
  `sort_ini(文字列)`：セクションとキーの並び替え。
  `sort_key_values(文字列)`：キー順の並び替え。
  `format_query_string(文字列)`：キー順への整形
- ✅ `csv_column(文字列, 列[, 区切り])`：CSV の列の
  取り出し（名前か 0 始まりの位置）。
  `markdown_table_shape(文字列)`：Markdown 表の
  行数と列数（行数は見出し行も含める）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 75: 正規表現の拡充 4

- ✅ `pattern_longest_match(文字列, パターン)` /
  `pattern_shortest_match(文字列, パターン)`：
  最長・最短の一致（同点は先に現れた一致）。
  `pattern_unique_matches(文字列, パターン)`：
  重複を除いた一致
- ✅ `pattern_match_lengths(文字列, パターン)` /
  `pattern_total_match_length(文字列, パターン)` /
  `pattern_match_ratio(文字列, パターン)`：
  一致ごとの文字数、その合計、文字列に占める割合
- ✅ `pattern_lines_without_matching(文字列, パターン)`：
  一致しない行。`pattern_join_matches(文字列, パターン, 区切り)`：
  一致同士をつないだ文字列
- ✅ `pattern_remove_nth(文字列, パターン, 何番目か)`：
  n 番目の一致だけの取り除き
- ✅ `pattern_find_all_from(文字列, パターン, 開始位置)` /
  `pattern_count_from(文字列, パターン, 開始位置)`：
  位置から探した一致の全件と件数
- ✅ `pattern_group_span(文字列, パターン, グループ)`：
  グループの開始・終了位置。
  `pattern_has_group(パターン, グループ)`：グループの有無
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 76: 符号化とハッシュの拡充 4

- ✅ `hash_sha512_224(文字列)` / `hash_sha512_256(文字列)`：
  SHA-512 を切り詰めた方式のハッシュ（56 / 64 桁。
  `hash_matches` / `is_valid_hash` の方式にも追加）
- ✅ `encode_ascii85(文字列)` / `decode_ascii85(文字列)` /
  `is_valid_ascii85(文字列)`：Ascii85 との往復と形の検証
  （z の略記など複数の書き方がある形は受け付けない）
- ✅ `base32_hex_to_hex(文字列)` / `hex_to_base32_hex(文字列)` /
  `base85_to_hex(文字列)` / `hex_to_base85(文字列)`：
  文字列に戻さない形同士の変換
- ✅ `encode_quoted_printable(文字列)` /
  `decode_quoted_printable(文字列)`：メール向けの符号化との往復
  （行の折り返しは入れない）
- ✅ `hmac_sha256(文字列, 鍵)` / `hmac_sha512(文字列, 鍵)`：
  鍵付きハッシュ（空の鍵はエラー）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 77: 統計の拡充 5

- ✅ `cumulative_average(list)`：累積平均（最後は全体の
  平均）。`five_number_summary(list)`：五数要約。
  `quartile_deviation(list)`：四分位偏差
- ✅ `bowley_skewness(list)` / `median_skewness(list)`：
  四分位数・中央値から求める歪み
  （四分位範囲 0・一定の値だけはエラー）
- ✅ `herfindahl_index(list)` / `simpson_diversity(list)`：
  集中度と多様さ（0 以上の数値だけ、合計は正）。
  `top_share(list, 個数)`：上位の割合
- ✅ `kendall_tau(list, list)`：組ごとの大小から求める
  順位相関（同点は分母で割り引く）
- ✅ `mann_whitney_u(list, list)` /
  `cliffs_delta(list, list)`：2 つの集まりの大小。
  `hedges_g(list, list)`：補正した効果量
- ✅ `linear_predict(list, list, 値)`：回帰直線による予測
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🎲 Phase 78: 乱数の拡充 5

- ✅ `random_beta_prime(α, β)` / `random_burr(形, 指数)` /
  `random_frechet(形, 尺度)` / `random_gompertz(形, 尺度)`：
  ベータプライム・バー・フレシェ・ゴンペルツの分布
  （0 以上。フレシェの尺度だけ 0 以上、他は正）
- ✅ `random_power(形)`：0 以上 1 未満のべき分布。
  `random_von_mises(平均の角度, 集中度)`：円の上の角度
  （-π より大きく π 以下。集中度は 0 から 1000000 まで）。
  `random_inverse_gaussian(平均, 形)`：逆ガウス分布
- ✅ `random_bernoulli(確率)`：成功 1・失敗 0。
  `random_rademacher()`：-1 / 1
- ✅ `random_subset(list[, 確率])`：各要素を残すか決めた
  部分集合。`random_cut(list)`：前後への切り分け
- ✅ `random_adjacent_swap(list)`：隣り合う 1 組の入れ替え。
  `random_reverse_segment(list)`：連続した部分の逆順
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 79: 整数と割合の拡充 4

- ✅ `is_abundant_number(整数)` / `is_deficient_number(整数)`：
  過剰数・不足数の判定（完全数はどちらでもない）。
  `aliquot_sum(整数)`：自分を除く約数の合計
- ✅ `mobius_function(整数)` / `liouville_function(整数)`：
  素因数の個数から決まる -1 / 0 / 1（1 以上、
  1000000000000 以下）
- ✅ `integer_log2(整数)`：2 の何乗まで収まるか。
  `bit_count(整数)` / `bit_length(整数)`：2 進数の
  1 の個数と桁数。`trailing_zeros(整数)`：末尾の
  0 の個数。`one_bit_ratio(整数)`：1 の割合
- ✅ `percent_point_change(もと, あと)`：割合の
  ポイントの差。`percent_to_ratio(割合)`：比への変換。
  `remaining_percent(使った分, 全体)`：残りの割合
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧺 Phase 80: リストの拡充 6

- ✅ `suffixes(list)`：全体から空のリストまで
  末尾からの部分リスト（長い順）
- ✅ `take_last(list, 個数)` / `drop_last(list, 個数)`：
  末尾の取り出しと落とし（個数は 0 以上、
  要素数より多ければある分だけ）
- ✅ `take_until_value(list, 値)` /
  `drop_until_value(list, 値)`：最初にその値が
  現れる場所での分割（手前は値を含めず、
  その場所からは値を含む。無ければ手前は全部、
  その場所からは空のリスト）
- ✅ `repeat_list(list, 回数)`：リスト全体の繰り返し。
  `replace_range(list, 開始位置, 終了位置, list)`：
  範囲の置き換え（終了位置の要素は残る）
- ✅ `count_distinct(list)`：重複を除いた種類数。
  `mode_value(list)` / `least_common_value(list)`：
  最も多い・少ない値（同点は先に現れた値。
  空のリストはエラー）。`value_ratio(list, 値)`：
  その値が占める割合（空のリストはエラー）
- ✅ `is_palindrome_list(list)`：回文の判定。
  `contains_sublist(list, list)`：連続した部分の
  包含判定（空のリストはどこにでも現れる）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 81: 辞書の拡充 6

- ✅ `take_last_entries(dict, 個数)` /
  `drop_last_entries(dict, 個数)`：末尾からの抽出
  （個数は 0 以上、要素数より多ければある分だけ）
- ✅ `first_entry(dict)` / `last_entry(dict)` /
  `entry_at(dict, 位置)`：先頭・末尾・指定位置の組
  （位置は 0 始まり。空の辞書と範囲外はエラー）
- ✅ `filter_key_contains(dict, 部分)`：
  その部分を含むキーだけへの絞り込み
  （空の部分は全部残る）。
  `dict_from_keys(キー, 既定値)`：
  キー一覧からの辞書の作成（重なりはエラー）
- ✅ `multiply_dicts(dict, dict)`：
  両方にあるキーだけの乗算。
  `clamp_values(dict, 下限, 上限)`：
  値を範囲の中に収める。
  `round_values(dict[, 桁数])`：四捨五入
  （桁数は省略時 0、-100 から 100 まで）
- ✅ `cumulative_values(dict)`：先頭からの累積。
  `rank_values(dict)`：大きい値からの順位
  （同点は同じ順位、次の順位は飛ばす）。
  `distinct_values(dict)`：重複を除いた値
  （最初に現れた順、比べ方は `==` と同じ）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 82: 文字列の拡充 7

- ✅ `dot_case(文字列)` / `train_case(文字列)`：
  識別子形式への変換（単語分けは `snake_case` と同じ、
  単語が無ければ空の文字列）
- ✅ `reverse_words(文字列)` / `sort_words(文字列)`：
  単語の逆順での結合と文字コード順のリスト
  （単語分けは `split_words` と同じ）
- ✅ `nth_word(文字列, 何番目か)`：n 番目の単語
  （1 始まり。範囲外はエラー）。
  `first_line(文字列)` / `last_line(文字列)`：
  最初・最後の行（分け方は `split_lines` と同じ）
- ✅ `word_counts(文字列)` / `most_common_word(文字列)`：
  単語の集計（同点は先に現れた単語）。
  `least_common_char(文字列)`：最も少ない文字。
  `average_word_length(文字列)`：平均単語長
- ✅ `is_anagram(文字列, 文字列)`：
  並び替えだけで相手になるか
  （大文字小文字と空白もそのまま比べる）。
  `hamming_distance(文字列, 文字列)`：
  同じ文字数同士の違う位置の数
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 83: 日付と時刻の拡充 6

- ✅ `is_same_week(日付, 日付)` /
  `is_same_quarter(日付, 日付)` /
  `is_same_fiscal_year(日付, 日付)`：
  同週・同四半期・同年度の判定（時刻は見ない。
  週は月曜始まり、年度は 4 月始まり）
- ✅ `start_of_half_year(日付)` /
  `end_of_half_year(日付)`：半期の初めと終わり
  （1〜6 月・7〜12 月。日時入力は時刻を保つ）
- ✅ `days_in_quarter(日付)`：四半期の日数。
  `days_remaining_in_quarter(日付)` /
  `days_remaining_in_fiscal_year(日付)`：
  四半期・年度の残り日数
  （その日自身は数えず、終わりの日は 0）
- ✅ `business_days_in_year(年)`：年の営業日の数。
  `weekend_days_in_month(年, 月)` /
  `weekend_days_in_year(年)`：土日の日数
  （祝日は見ない）
- ✅ `date_from_day_of_year(年, 通日)`：
  年内の通日からの日付（1 月 1 日が 1）。
  `time_from_seconds(秒数)`：0 時からの秒数からの
  時刻（0 から 86399 まで）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 84: ファイルとパスの拡充 6

- ✅ `is_executable_path(パス)` /
  `is_broken_symlink(パス)` /
  `is_same_entry(パス, パス)`：
  実行可否・壊れたリンク・同一実体の判定
  （無いものや壊れたリンクは `false`）
- ✅ `sanitize_file_name(名前)`：
  使えない文字を `_` に置き換えた名前
  （空や `.` / `..` は `_`、予約名は本体に `_`）
- ✅ `contract_home_path(パス)`：
  ホームフォルダの中だけを `~` の形に短縮。
  `lower_path_extension(パス)` /
  `upper_path_extension(パス)`：
  最後の拡張子の大小変換。
  `unique_path(パス)`：重ならない名前
  （`-1`、`-2` の順。作りはしない）
- ✅ `list_hidden_entries([フォルダ])` /
  `list_symlinks([フォルダ])`：
  直下の隠しものとリンクの一覧
  （引数なしは作業フォルダ）
- ✅ `count_files([フォルダ])` /
  `count_folders([フォルダ])` /
  `extension_counts([フォルダ])`：
  種類別・拡張子別の件数（リンクは数えない）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧾 Phase 85: データ形式の拡充 5

- ✅ `toml_to_json(文字列[, 幅])` / `json_to_toml(文字列)`：
  TOML と JSON の変換（JSON 側は辞書だけ）
- ✅ `query_string_to_json(文字列[, 幅])` /
  `json_to_query_string(文字列)`：
  クエリ文字列と JSON の変換（JSON 側は辞書だけ）
- ✅ `markdown_table_to_json(文字列[, 幅])` /
  `json_to_markdown_table(文字列)`：
  Markdown 表と JSON の変換（見出し行を使う辞書のリスト。
  逆向きは辞書のリストか行のリスト）
- ✅ `format_toml(文字列)` / `sort_toml(文字列)`：
  TOML の整形と、入れ子も含めたキーの並び替え
  （リスト自体の順は変えない）
- ✅ `format_markdown_table(文字列)` /
  `sort_markdown_table(文字列, 列)` /
  `markdown_table_column(文字列, 列)`：
  Markdown 表の整形・並び替え・列の取り出し
  （列は見出しの名前か 0 始まりの位置）
- ✅ `transpose_csv(文字列[, 区切り])` /
  `reverse_csv_rows(文字列[, 区切り])`：
  CSV の転置と、見出しを残した行の逆順
  （空の CSV は空の文字列）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 86: 正規表現の拡充 5

- ✅ `pattern_take_matches(文字列, パターン, 件数)` /
  `pattern_drop_matches(文字列, パターン, 件数)`：
  先頭の件数分と、それを除いた残りの一致
  （件数は 0 以上で、一致より多くてもある分だけ）
- ✅ `pattern_matches_between(文字列, パターン, 開始, 終了)` /
  `pattern_remove_between(文字列, パターン, 開始, 終了)` /
  `pattern_replace_between(文字列, パターン, 置き換える文字列,
  開始, 終了)`：n 番目から m 番目まで（両端を含む）の
  抽出・取り除き・置換
- ✅ `pattern_match_frequencies(文字列, パターン)` /
  `pattern_most_common_match(文字列, パターン)` /
  `pattern_least_common_match(文字列, パターン)`：
  出現回数の辞書（最初に現れた順）と最頻・最少の一致
  （同点は先に現れた一致、無ければ空の文字列）
- ✅ `pattern_count_lines_matching(文字列, パターン)` /
  `pattern_count_lines_without_matching(文字列, パターン)` /
  `pattern_first_line_matching(文字列, パターン)` /
  `pattern_last_line_matching(文字列, パターン)`：
  一致する行・しない行の件数と最初・最後の行
  （分け方は `split_lines` と同じ）
- ✅ `pattern_group_spans_all(文字列, パターン, グループ)`：
  全ての一致のグループの開始・終了位置の組
  （一致しなかった任意のグループは空のリスト）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 87: 符号化とハッシュの拡充 5

- ✅ `hmac_sha224(文字列, 鍵)` / `hmac_sha384(文字列, 鍵)` /
  `hmac_sha3_256(文字列, 鍵)` / `hmac_sha3_512(文字列, 鍵)`：
  別の方式の鍵付きハッシュ（56 / 96 / 64 / 128 桁。
  空の鍵はエラー）
- ✅ `hmac_matches(文字列, 鍵, 値[, 方式])`：
  鍵付きハッシュの照合（方式の省略時は SHA-256。
  大文字・小文字は区別しない）
- ✅ `ascii85_to_hex(文字列)` / `hex_to_ascii85(文字列)` /
  `quoted_printable_to_hex(文字列)` /
  `hex_to_quoted_printable(文字列)`：
  文字列に戻さない形同士の変換
- ✅ `is_valid_quoted_printable(文字列)`：
  Quoted-Printable の形の検証
  （中身が文字列として読めるかは見ない）
- ✅ `encode_punycode(文字列)` / `decode_punycode(文字列)` /
  `is_valid_punycode(文字列)`：
  Punycode との往復と検証（文字列全体が対象で、
  ドメイン名としての検証はしない。符号化し直して
  元の形と一致しない形は受け付けない）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 88: 統計の拡充 6

- ✅ `cumulative_product(list)` / `cumulative_maximum(list)` /
  `cumulative_minimum(list)`：先頭からその位置までの
  積・最大・最小（最後は全体の積・最大・最小）
- ✅ `successive_differences(list)`：隣り合う値の差
  （後ろから前を引く。要素が 1 個なら空のリスト）
- ✅ `bottom_share(list, 個数)`：下位の合計が全体に
  占める割合（0 以上の数値だけ。個数は 1 以上で
  要素数以下）
- ✅ `relative_frequencies(list)`：値ごとの割合を
  値の小さい順の [値, 割合] の組で返す（合計は 1）
- ✅ `dot_product(list, list)` /
  `euclidean_distance(list, list)` /
  `manhattan_distance(list, list)` /
  `cosine_similarity(list, list)`：内積・距離・向きの
  近さ（同じ長さが必要。向きの近さは -1 から 1 で、
  全部 0 のリストを含むとエラー）
- ✅ `weighted_variance(list, 重み)` /
  `weighted_standard_deviation(list, 重み)`：
  重み付きの母集団の分散と標準偏差（重みは 0 以上・
  合計は正・値と同じ長さ）
- ✅ `glass_delta(list, list)`：平均の差を対照群の
  標本標準偏差で割る効果量（長さは違っていてもよく、
  対照群は 2 個以上が必要）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🎲 Phase 89: 乱数の拡充 6

- ✅ `random_half_normal(尺度)` / `random_half_cauchy(尺度)` /
  `random_maxwell(尺度)`：0 以上の分布（尺度は 0 以上で、
  尺度 0 でも生成器は進める）
- ✅ `random_nakagami(形, 尺度)` / `random_rice(ずれ, 尺度)` /
  `random_levy(位置, 尺度)`：2 乗するとガンマ分布になる分布・
  中心がずれた 2 方向の大きさ・位置以上でまれに大きな値が
  出る分布（形は正、ずれ・尺度は 0 以上）
- ✅ `random_log_series(確率)` / `random_zipf(指数)`：
  1 以上の整数の分布（確率は 0 以上 1 未満で 0 なら常に 1。
  指数は 1 より大きい数値で、小さい値ほど出やすい）
- ✅ `random_swap(list)` / `random_move(list)`：
  2 か所の入れ替えと 1 つの要素の移動（残りの順序は保たれ、
  要素が 2 個未満なら写しをそのまま返す）
- ✅ `random_insert(list, 値)` / `random_remove(list)`：
  どこかへの差し込みと 1 つの取り除き（空のリストからの
  取り除きはエラー）
- ✅ `random_groups(list, グループ数)`：要素ごとに行き先を
  選ぶ個数のそろわないグループ分け（空のグループもあり得る。
  グループの中では元の順序を保ち、グループ数は 1 から
  10000 まで）
- ✅ 元のリストは変えない
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 90: 整数と割合の拡充 5

- ✅ `is_fibonacci_number(整数)` / `is_harshad_number(整数)` /
  `is_armstrong_number(整数)` / `is_squarefree(整数)`：
  フィボナッチ数・ハーシャッド数・アームストロング数・
  平方因子を持たない数の判定（負の数や 0 の扱いは
  それぞれの決まりどおり。平方因子は絶対値が
  1000000000000 以下）
- ✅ `fibonacci_number(整数)` / `catalan_number(整数)` /
  `double_factorial(整数)` / `primorial(整数)` /
  `partition_count(整数)`：数列の値（範囲はそれぞれ
  0 から 10000 / 1000 / 1000 / 100 / 500 まで）
- ✅ `ratio_to_percent(比)` / `percent_of_percent(割合, 割合)`：
  比から割合への変換と割合の割合
- ✅ `add_fractions(分子, 分母, 分子, 分母)` /
  `multiply_fractions(分子, 分母, 分子, 分母)`：
  分数の和と積（約分し、分母は正にそろえる。分母に 0 は
  渡せない）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧺 Phase 91: リストの拡充 7

- ✅ `index_of_sublist(list, list)` /
  `last_index_of_sublist(list, list)` /
  `count_sublist(list, list)`：連続した部分の最初・最後の
  位置（無ければ -1）と、重なりも含めた件数。空の並びは
  最初が 0、最後が要素数、件数が要素数 + 1
- ✅ `replace_sublist(list, list, list)` /
  `remove_sublist(list, list)`：連続した部分の置換と
  取り除き（左から順に重ならない場所だけ。探す並びは
  空にできず、結果は 1000000 個まで）
- ✅ `duplicate_values(list)` / `singleton_values(list)` /
  `values_with_count(list, 個数)`：2 回以上・1 回だけ・
  指定の個数だけ現れる値（最初に現れた順。個数は 1 以上）
- ✅ `has_duplicates(list)` / `all_distinct(list)`：
  重複があるか・全部別々の値かの判定（空のリストは
  重複なし・全部別々）
- ✅ `adjacent_pairs(list)`：隣り合う要素の組のリスト
  （要素が 2 個未満なら空のリスト）。`expand_runs(list)`：
  `[値, 個数]` の組の展開（`runs_of` の逆向き。個数は
  0 以上、結果は 1000000 個まで）
- ✅ `nth_from_end(list, 位置)`：末尾からの取り出し
  （位置は 0 始まりで 0 が末尾。範囲外はエラー）
- ✅ 元のリストは変えない。値の比べ方は `==` と同じ
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 92: 辞書の拡充 7

- ✅ `keys_with_type(dict, 型)`：型の合うキー
  （型は `type_of` と同じ日本語の名前）
- ✅ `entry_with_value(dict, 値)` /
  `last_entry_with_value(dict, 値)` /
  `count_entries_with_value(dict, 値)`：値の合う
  最初・最後の組（見つからなければ空の辞書）と件数
- ✅ `has_duplicate_values(dict)`：値の重複の判定
  （空の辞書は重複なし）
- ✅ `swap_keys(dict, キー, キー)`：2 つのキーの値の
  入れ替え（同じキーの指定は写しのまま）
- ✅ `move_key(dict, キー, 位置)`：組の移動
  （位置は 0 始まり、範囲外はエラー）
- ✅ `rotate_entries(dict, 個数)`：組の回転
  （正の数は末尾の組を先頭へ、負の数はその逆）
- ✅ `sort_dict_by_key_length(dict[, 向き])`：キー長での
  並び替え（省略・`"asc"` が短い順、`"desc"` が長い順。
  同じ長さは元の順）
- ✅ `divide_dicts(dict, dict)`：有限の数値だけの辞書同士の
  除算（両方にあるキーだけ。0 で割るキーはエラー）
- ✅ `filter_value_range(dict, 下限, 上限)`：値の範囲での
  絞り込み（下限と上限は両方とも有限の数値か両方とも
  文字列。対象は数値だけ・文字列だけの辞書、両端を含む）
- ✅ `geometric_mean_values(dict)` /
  `harmonic_mean_values(dict)`：幾何平均と調和平均
  （対象は正の有限の数値だけの空でない辞書）
- ✅ 元の辞書は変えない。値の比べ方は `==` と同じ
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 93: 文字列の拡充 8

- ✅ `starts_with_any(文字列, 候補)` /
  `ends_with_any(文字列, 候補)`：候補のどれかで
  始まるか・終わるか（候補は空でない文字列の
  リスト。空のリストは `false`）
- ✅ `first_unique_char(文字列)` /
  `last_unique_char(文字列)`：1 回だけ現れる
  最初・最後の文字（大文字小文字と空白もそのまま
  数え、無ければ空の文字列）
- ✅ `alternating_case(文字列)`：文字だけを
  小文字・大文字の順に交互にそろえる
  （文字でないものはそのまま残し、順番も進めない）
- ✅ `rot13_text(文字列)` /
  `caesar_shift(文字列, ずらす数)`：ASCII の
  アルファベットだけをずらす（大文字小文字は保ち、
  それ以外はそのまま。ずらす数は 26 で割った余りで
  考え、負の数も可）
- ✅ `mask_text(文字列[, 残す文字数])`：先頭と末尾を
  残して間を `*` で伏せる（残す文字数は省略時 1、
  0 以上。残す分で全体が覆われる短さなら全部を伏せる）
- ✅ `remove_empty_lines(文字列)` / `sort_lines(文字列)` /
  `unique_lines(文字列)`：空行の除去（空白だけの行も
  含む）、文字コード順の並び替え、最初に現れた行を
  残した重複の除去（`split_lines` と同じ分け方で
  改行でつなぎ直す）
- ✅ `is_pangram(文字列)`：ASCII のアルファベット
  26 文字が全部現れるか（大文字小文字は区別しない）
- ✅ `is_isogram(文字列)`：文字が重なっていないか
  （大文字小文字は区別せず、文字でないものは
  数えない。文字が無ければ `true`）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 94: 日付と時刻の拡充 7

- ✅ `is_same_half_year(日付, 日付)` /
  `is_same_fiscal_quarter(日付, 日付)`：同じ半期か、
  4 月始まりの同じ年度の四半期か（時刻は見ない）
- ✅ `is_first_day_of_month(日付)` /
  `is_last_day_of_month(日付)`：月初め・月終わりか
  （時刻は見ない）
- ✅ `add_quarters(日付, 足す数)`：四半期（3 か月）の
  加減（足した先にその日が無ければ月末へ寄せ、
  日時入力は時刻を保つ。日付の範囲を超える場合は
  エラー）
- ✅ `quarters_between(日付, 日付)`：まるごとの
  四半期の差（日付部分だけを見て、まるごとでない分は
  0 の側へ切り捨てる）
- ✅ `days_in_half_year(日付)` /
  `days_remaining_in_half_year(日付)` /
  `days_in_fiscal_year(日付)`：半期・年度の日数と
  半期の残り日数（その日自身は数えず、終わりの日は
  0。年度は 4 月始まりで、含む 2 月は翌年のもの）
- ✅ `business_days_in_quarter(日付)` /
  `weekend_days_in_quarter(日付)`：四半期の土日を
  除く営業日と土日の日数（祝日は見ない）
- ✅ `weekday_count_in_year(年, 曜日番号)`：その年の
  その曜日の数（曜日番号は月曜が 1・日曜が 7）
- ✅ `date_from_iso_week(ISO の年, ISO 週, 曜日番号)`：
  ISO 週表記から日付（`iso_week_text` の逆向きで、
  年の境目では暦の年が前後することがある。無い週や
  日付の範囲を超える場合はエラー）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 95: ファイルとパスの拡充 7

- ✅ `is_regular_file(パス)` / `is_regular_folder(パス)`：
  リンクでない通常のファイル・フォルダか
  （無いものや種類の違うものは `false`）
- ✅ `is_newer_file(パス, パス)` /
  `is_larger_file(パス, パス)`：1 つ目が 2 つ目より
  新しい・大きいか（リンク先のファイル同士で比べ、
  同じなら `false`。無いものやフォルダはエラー）
- ✅ `has_same_extension(パス, パス)` /
  `has_same_folder(パス, パス)`：拡張子・置き場所が
  同じか（実在は確かめず `.` や `..` を整理して比べ、
  大文字・小文字は区別する。絶対パスと相対パスの
  置き場所は `false`）
- ✅ `parent_path(パス)`：整理後の親フォルダ
  （名前だけのパスや `.` は `.`、ルートはルートそのもの）
- ✅ `insert_path_part(パス, 位置, 部分)` /
  `remove_path_part(パス, 位置)` /
  `replace_path_part(パス, 位置, 部分)`：ルートを除く
  0 始まりの位置の部分の差し込み・取り除き・付け替え
  （差し込みは末尾の次の位置まで、取り除きと付け替えは
  既存の位置だけ。部分は区切りを含まない 1 つの名前で
  `.` や `..` は書けず、範囲外はエラー。唯一の部分を
  取り除くと `.`、ルート直下の部分を取り除くと
  ルートになる）
- ✅ `count_hidden_entries([フォルダ])` /
  `count_symlinks([フォルダ])`：直下の隠しもの・
  リンクの件数（引数なしは作業フォルダ）
- ✅ `total_file_size([フォルダ])`：直下の通常ファイルの
  大きさの合計（隠しファイルも含み、リンクと入れ子は
  数えず、空のフォルダは 0。引数なしは作業フォルダ）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧾 Phase 96: データ形式の拡充 6

- ✅ `ini_to_toml(文字列)` / `toml_to_ini(文字列)`：
  INI と TOML の変換（INI の値は文字列のまま。
  TOML から INI は表だけを受け付け、値は文字列・
  数値・真偽値だけで、入れ子・リスト・表の外の
  値はエラー）
- ✅ `query_string_to_key_values(文字列)` /
  `key_values_to_query_string(文字列)`：クエリ文字列と
  キーと値の行の変換（値の前後の空白が失われる形は
  エラー）
- ✅ `format_key_values(文字列)`：順序を保った整形
  （コメントと空行を取り除く）
- ✅ `format_json_lines(文字列)` /
  `sort_json_lines(文字列)`：JSON Lines の整形と
  整形後の文字列の文字コード順の並び替え
  （空行を取り除く）
- ✅ `transpose_markdown_table(文字列)` /
  `reverse_markdown_table_rows(文字列)` /
  `reverse_csv_columns(文字列[, 区切り])`：Markdown 表の
  転置、見出しを固定した行の逆順、CSV の列の逆順
  （空の CSV は空の文字列）
- ✅ `count_csv_rows(文字列[, 区切り])` /
  `count_markdown_table_rows(文字列)` /
  `ini_sections(文字列)`：見出しを除く行数
  （空の CSV と見出しだけは 0）と、セクション名を
  現れた順に取り出す
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 97: 正規表現の拡充 6

- ✅ `pattern_has_at_least(文字列, パターン, 件数)` /
  `pattern_has_at_most(文字列, パターン, 件数)` /
  `pattern_has_exactly(文字列, パターン, 件数)`：一致の
  件数の判定（件数は 0 以上）
- ✅ `pattern_sort_matches(文字列, パターン)` /
  `pattern_reverse_matches(文字列, パターン)`：一致の
  文字コード順の並び替えと、現れた順の逆順
- ✅ `pattern_matches_min_length(文字列, パターン, 長さ)` /
  `pattern_matches_max_length(文字列, パターン, 長さ)`：
  長さが指定以上・以下の一致の抽出（両端を含む）
- ✅ `pattern_gaps(文字列, パターン)` /
  `pattern_gap_lengths(文字列, パターン)`：一致と一致の
  間の部分とその長さ（外側は含めない）
- ✅ `pattern_before_last(文字列, パターン)` /
  `pattern_after_last(文字列, パターン)`：最後の一致の
  前・後ろ（一致が無ければ前は全体、後ろは空）
- ✅ `pattern_named_group_all(文字列, パターン, 名前)`：
  全ての一致の名前付きグループ（無い名前はエラー）
- ✅ `pattern_remove_lines_matching(文字列, パターン)`：
  一致する行の取り除き（分け方は `split_lines` と同じ）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 98: 符号化とハッシュの拡充 6

- ✅ `hmac_sha3_224(文字列, 鍵)` /
  `hmac_sha3_384(文字列, 鍵)` /
  `hmac_sha512_224(文字列, 鍵)` /
  `hmac_sha512_256(文字列, 鍵)`：56 / 96 / 56 / 64 桁の
  鍵付きハッシュ（`hmac_matches` の方式にも追加。
  空の鍵はエラー）
- ✅ `encode_base58(文字列)` / `decode_base58(文字列)` /
  `is_valid_base58(文字列)`：Base58 との往復と判定
  （0・O・I・l を除いた 58 文字。先頭の 0 バイトは
  1 の並びとして残し、対象は 4096 バイトまで）
- ✅ `encode_z85(文字列)` / `decode_z85(文字列)` /
  `is_valid_z85(文字列)`：Z85 との往復と判定
  （4 バイトを 5 文字にし、対象のバイト列は 4 の倍数。
  復号では値が 4 バイトに収まる形だけを受け付ける）
- ✅ `base58_to_hex(文字列)` / `hex_to_base58(文字列)` /
  `z85_to_hex(文字列)` / `hex_to_z85(文字列)`：
  文字列に戻さない形同士の変換
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 99: 統計の拡充 7

- ✅ `rolling_sum(list, 窓の大きさ)` /
  `rolling_minimum(list, 窓の大きさ)` /
  `rolling_maximum(list, 窓の大きさ)` /
  `rolling_median(list, 窓の大きさ)`：窓を 1 つずつ
  ずらした合計・最小・最大・中央値（窓は 1 以上で
  要素数以下）
- ✅ `quantiles(list, 分ける数)`：小さい順に等分する
  境目の値（分ける数は 2 から 10000 まで。2 なら
  中央値だけ、4 なら四分位数と同じ）
- ✅ `min_max_normalize(list)` /
  `robust_z_scores(list)`：最小 0・最大 1 への正規化と、
  中央値と中央絶対偏差による外れ値に強い標準化
  （一定の値だけなら全部 0）
- ✅ `quartile_coefficient_of_dispersion(list)` /
  `mean_difference(list)`：四分位数の散らばり
  （0 以上の数値だけ）と、全ての組の差の平均
  （組の数は 1000000 まで）
- ✅ `weighted_median(list, 重み)`：重みの半分へ初めて
  届いた値（重みは 0 以上・合計は正・同じ長さ）
- ✅ `chebyshev_distance(list, list)` /
  `minkowski_distance(list, list, 指数)`：差の最大と、
  指数で形の変わる距離（指数は 1 以上。同じ長さが必要）
- ✅ `theil_sen_slope(list, list)` /
  `gamma_correlation(list, list)`：2 点ずつの傾きの
  中央値と、同点を数えない順位相関
  （組の数は 1000000 まで）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🎲 Phase 100: 乱数の拡充 7

- ✅ `random_kumaraswamy(α, β)` /
  `random_arcsine(下限, 上限)` /
  `random_wigner_semicircle(半径)` /
  `random_truncated_normal(平均, 標準偏差, 下限, 上限)`：
  0 以上 1 未満・両端に寄る・中央に寄る半円・範囲を
  切り取った正規分布（α・β・標準偏差は正、半径は
  0 以上、下限は上限より小さい数値）
- ✅ `random_yule_simon(形)` / `random_borel(平均)`：
  1 以上の整数（形は正、平均は 0 以上 1 未満）
- ✅ `random_beta_binomial(回数, α, β)` /
  `random_zero_inflated_poisson(確率, 平均)`：
  成功確率をベータ分布で決める回数と、余分に 0 が
  出るポアソン分布の回数
- ✅ `random_window(list, 大きさ)` /
  `random_chunks(list, 個数)`：連続した部分の抽出と、
  順序を保った切り分け（空のかたまりもあり得る）
- ✅ `random_replace(list, 値)` /
  `random_duplicate(list)` /
  `random_shuffle_segment(list)`：1 つの置き換え・
  複製と、連続した部分だけの並び替え
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 101: 整数と割合の拡充 6

- ✅ `is_pentagonal_number(整数)` /
  `is_hexagonal_number(整数)` /
  `is_pronic_number(整数)`：五角数・六角数・
  連続する 2 整数の積の判定（0 も `true`、
  負の数は `false`）
- ✅ `pentagonal_number(整数)` /
  `hexagonal_number(整数)`：五角数と六角数
  （0 から 1000000 まで）
- ✅ `lucas_number(整数)` / `bell_number(整数)` /
  `derangement_count(整数)`：リュカ数・ベル数・
  完全順列の個数
- ✅ `subtract_fractions(分子, 分母, 分子, 分母)` /
  `divide_fractions(分子, 分母, 分子, 分母)` /
  `compare_fractions(分子, 分母, 分子, 分母)`：
  分数の差と商と比較
- ✅ `percent_to_per_mille(割合)` /
  `per_mille_to_percent(パーミル)`：割合と
  パーミル（1000 分率）の変換
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧺 Phase 102: リストの拡充 8

- ✅ `remove_last_value(list, 値)` /
  `replace_first_value(list, 値, 新しい値)` /
  `replace_last_value(list, 値, 新しい値)`：
  最後の値の取り除きと最初・最後の値だけの
  置き換え（値が無ければエラー）
- ✅ `trim_start_value(list, 値)` /
  `trim_end_value(list, 値)`：先頭・末尾に
  続く同じ値の取り除き
- ✅ `group_consecutive(list)` /
  `split_into(list, 個数)` /
  `windows_with_step(list, 大きさ, 間隔)`：
  連続した同じ値の組分け、均等な切り分け、
  間隔を空けた窓
- ✅ `run_lengths(list)` / `run_values(list)` /
  `count_common(list, list)`：連続の長さと値、
  共通する種類の件数
- ✅ `is_subset(list, list)` /
  `is_disjoint(list, list)`：包含と
  共通なしの判定
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 103: 辞書の拡充 8

- ✅ `keys_starting_with(dict, 接頭辞)` /
  `keys_ending_with(dict, 接尾辞)` /
  `keys_containing(dict, 部分)`：合うキーの検索
  （空の文字列なら全てのキー）
- ✅ `rename_key(dict, キー, 新しい名前)` /
  `put_if_absent(dict, キー, 値)`：1 キーの改名と、
  無いキーだけの追加
- ✅ `replace_dict_value(dict, 値, 新しい値)` /
  `drop_type(dict, 型)`：値の置き換えと型の除外
- ✅ `sort_dict_by_value_length(dict[, 向き])`：
  値の長さでの並び替え
  （対象は文字列・リスト・辞書の値だけ）
- ✅ `key_length_counts(dict)` /
  `longest_key(dict)` / `shortest_key(dict)`：
  キー長の件数と最長・最短のキー
- ✅ `sum_squares_values(dict)` /
  `root_mean_square_values(dict)`：二乗和と
  二乗平均平方根
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 104: 文字列の拡充 9

- ✅ `find_any(文字列, 候補)` /
  `find_last_any(文字列, 候補)` /
  `count_any(文字列, 候補)`：候補の検索
  （同じ位置では一番長い候補を優先）
- ✅ `replace_any(文字列, 候補, 置き換え)` /
  `remove_any(文字列, 候補)` /
  `split_any(文字列, 候補)`：候補による
  置き換え・取り除き・分割
- ✅ `trim_chars(文字列, 文字)` /
  `trim_left_chars(文字列, 文字)` /
  `trim_right_chars(文字列, 文字)`：
  指定した文字の取り除き
- ✅ `hiragana_to_katakana(文字列)` /
  `katakana_to_hiragana(文字列)`：
  ひらがなとカタカナの変換
- ✅ `is_hiragana(文字列)` /
  `is_katakana(文字列)`：かなの判定
  （長音符と中黒はどちらでもない）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 105: 日付と時刻の拡充 8

- ✅ `is_first_day_of_year(日付)` /
  `is_last_day_of_year(日付)` /
  `is_same_time(日時, 日時)`：年の初めと
  終わり、同じ時刻の判定
- ✅ `add_half_years(日付, 足す数)` /
  `half_years_between(日付, 日付)` /
  `days_remaining_in_week(日付)`：半期の
  加減と差、週の残り日数
- ✅ `business_days_in_half_year(日付)` /
  `weekend_days_in_half_year(日付)` /
  `business_days_in_fiscal_year(日付)` /
  `weekend_days_in_fiscal_year(日付)`：半期と
  年度の営業日と週末の日数（祝日は見ない）
- ✅ `weekday_count_in_quarter(日付, 曜日番号)`：
  四半期の曜日の数
- ✅ `start_of_fiscal_quarter(日付)` /
  `end_of_fiscal_quarter(日付)`：年度の
  四半期の初めと終わり
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 106: ファイルとパスの拡充 8

- ✅ `is_older_file(パス, パス)` /
  `is_smaller_file(パス, パス)`：古い・小さい
  ファイルかの比較
- ✅ `has_same_name(パス, パス)` /
  `is_path_ancestor(パス, パス)`：名前の一致と
  祖先関係の判定
- ✅ `path_part(パス, 位置)` /
  `drop_first_path_part(パス)` /
  `drop_last_path_part(パス)` /
  `reverse_path_parts(パス)` /
  `take_path_parts(パス, 個数)`：部分の取り出しと
  先頭・末尾の取り除き、逆順、先頭からの抽出
- ✅ `list_empty_files([フォルダ])` /
  `count_empty_files([フォルダ])` /
  `average_file_size([フォルダ])` /
  `extension_total_sizes([フォルダ])`：空ファイルの
  一覧と件数、直下の大きさの平均と拡張子別の合計
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧾 Phase 107: データ形式の拡充 7

- ✅ `csv_to_json_lines(文字列[, 区切り])` /
  `json_lines_to_csv(文字列[, 区切り])` /
  `markdown_table_to_json_lines(文字列)` /
  `json_lines_to_markdown_table(文字列)`：表と
  JSON Lines の変換（表からは見出し行を使う辞書に
  なり値は文字列のまま。JSON Lines からは辞書だけか
  行のリストだけを受け付け、空の入力は空の文字列）
- ✅ `ini_to_csv(文字列[, 区切り])` /
  `csv_to_ini(文字列[, 区切り])`：INI と CSV の変換
  （見出しは `section,key,value`。キーが無い
  セクションはキーと値が空の行として残る）
- ✅ `reverse_json_lines(文字列)` /
  `reverse_key_values(文字列)` /
  `reverse_query_string(文字列)`：件・組の逆順
- ✅ `count_json_lines(文字列)` /
  `count_ini_keys(文字列)` /
  `ini_key_counts(文字列)` /
  `toml_keys(文字列)`：件数の集計と一番上のキー
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 108: 正規表現の拡充 7

- ✅ `pattern_matches_are_unique(文字列, パターン)` /
  `pattern_all_matches_same(文字列, パターン)`：
  一致の重複と同一の判定
  （一致が 0 件・1 件でもどちらも `true`）
- ✅ `pattern_longest_matches(文字列, パターン)` /
  `pattern_shortest_matches(文字列, パターン)`：
  最長・最短の一致の全件
  （同点は現れた順で重複も残す）
- ✅ `pattern_matches_of_length(文字列, パターン, 長さ)` /
  `pattern_matches_containing(文字列, パターン, 部分)` /
  `pattern_matches_starting_with(文字列, パターン, 接頭辞)` /
  `pattern_matches_ending_with(文字列, パターン, 接尾辞)`：
  長さ・部分・接頭辞・接尾辞での抽出
- ✅ `pattern_mask_first(文字列, パターン[, 伏せる文字])` /
  `pattern_mask_last(文字列, パターン[, 伏せる文字])`：
  最初・最後の一致だけのマスク
- ✅ `pattern_remove_lines_without_matching(文字列, パターン)` /
  `pattern_line_numbers_matching(文字列, パターン)`：
  一致しない行の取り除きと一致する行番号（1 始まり）
- ✅ `pattern_average_match_length(文字列, パターン)`：
  一致の長さの平均（一致が無ければ 0.0）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 109: 符号化とハッシュの拡充 7

- ✅ `hash_shake128(文字列[, バイト数])` /
  `hash_shake256(文字列[, バイト数])`：
  出力の長さを指定できるハッシュ
  （バイト数は 1 から 512 まで、省略時は 32）
- ✅ `hmac_blake2s(文字列, 鍵)` /
  `hmac_blake2b(文字列, 鍵)`：
  BLAKE2 の鍵付きハッシュ
  （`hmac_matches` の方式にも追加）
- ✅ `encode_base45(文字列)` / `decode_base45(文字列)` /
  `is_valid_base45(文字列)`：Base45 との往復と判定
  （空白も使う文字の 1 つなので取り除かない）
- ✅ `encode_base62(文字列)` / `decode_base62(文字列)` /
  `is_valid_base62(文字列)`：Base62 との往復と判定
- ✅ `base45_to_hex(文字列)` / `hex_to_base45(文字列)` /
  `base62_to_hex(文字列)` / `hex_to_base62(文字列)`：
  文字列に戻さない形同士の変換
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 110: 統計の拡充 8

- ✅ `power_mean(list, 指数)` / `contraharmonic_mean(list)`：
  べき平均と二乗和を合計で割る平均
  （0 以上の数値だけ。指数 0 は幾何平均）
- ✅ `interquartile_mean(list)` / `olympic_mean(list)`：
  両端を取り除いた中央の平均
- ✅ `octiles(list)` / `interdecile_range(list)`：
  八分位数と中央 80% の幅
- ✅ `kelly_skewness(list)` / `moors_kurtosis(list)`：
  百分位数から求める歪みと尖り
- ✅ `cumulative_frequencies(list)` / `lorenz_curve(list)`：
  値ごとの累積割合と偏りの曲線
- ✅ `kolmogorov_smirnov_statistic(list, list)` /
  `wasserstein_distance(list, list)` /
  `common_language_effect_size(list, list)`：
  2 つの分布の距離と大小の割合
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🎲 Phase 111: 乱数の拡充 8

- ✅ `random_erlang(形, 尺度)` / `random_inverse_gamma(形, 尺度)` /
  `random_lomax(形, 尺度)`：待ち時間・逆数・裾の重い分布
- ✅ `random_hypsecant(位置, 尺度)` /
  `random_half_logistic(尺度)` /
  `random_reciprocal(下限, 上限)`：対称・絶対値・対数一様の分布
- ✅ `random_skellam(平均, 平均)` / `random_sibuya(θ)`：
  ポアソン分布の差と 1 以上の整数
- ✅ `random_prefix(list)` / `random_suffix(list)`：
  先頭・末尾からランダムな長さの抽出
- ✅ `random_extract(list, 個数)` /
  `random_remove_many(list, 個数)`：
  取り出した分と残りの組、取り除いた残り
- ✅ `random_rotate_segment(list)`：連続した部分だけの回転
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 112: 整数と割合の拡充 7

- ✅ `is_heptagonal_number(整数)` / `is_octagonal_number(整数)` /
  `is_sphenic_number(整数)`：七角数・八角数・楔数の判定
- ✅ `heptagonal_number(整数)` / `octagonal_number(整数)` /
  `tetrahedral_number(整数)`：七角数・八角数・四面体数
- ✅ `lazy_caterer_number(整数)` / `cake_number(整数)`：
  円と球を切ったときの最大の分け数
- ✅ `percent_to_basis_points(割合)` /
  `basis_points_to_percent(ベーシスポイント)`：
  割合とベーシスポイントの変換
- ✅ `ratio_to_per_mille(比)` / `per_mille_to_ratio(パーミル)` /
  `per_mille_to_fraction(パーミル)`：
  比とパーミルの変換、パーミルから分数への変換
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧺 Phase 113: リストの拡充 9

- ✅ `take_at_indices(list, 位置)` /
  `drop_at_indices(list, 位置)` /
  `replace_at_indices(list, 位置, 値)`：
  位置の並びでの抽出・取り除き・置き換え
  （抽出は書いた順で重なりもその回数だけ）
- ✅ `move_element(list, 位置, 位置)` /
  `remove_values(list, 値)` /
  `keep_values(list, 値)`：要素の移動と、
  値の並びでの取り除き・残し
- ✅ `count_runs(list)` /
  `longest_run_length(list)` /
  `shortest_run_length(list)`：
  連続した同じ値の件数と最長・最短
- ✅ `most_common_values(list)` /
  `least_common_values(list)`：
  最も多い・少ない個数の値（同点も全部）
- ✅ `zip_longest_lists(list, list, 値)` /
  `transpose_padded(list, 値)`：
  長さの違うリストの対応付けと埋めた転置
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 114: 辞書の拡充 9

- ✅ `slice_entries(dict, 開始位置, 終了位置)` /
  `split_entries(dict, 位置)` /
  `chunk_entries(dict, 大きさ)`：
  範囲の抽出、2 つへの分割、大きさずつの分割
  （位置は 0 始まりで範囲外はエラー）
- ✅ `keys_above_value(dict, しきい値)` /
  `keys_below_value(dict, しきい値)`：
  値がしきい値より大きい・小さいキーの一覧
  （同じ値のキーは含めない）
- ✅ `remove_empty_values(dict)` /
  `fill_missing_keys(dict, キー, 値)` /
  `group_keys_by_type(dict)` /
  `increment_values(dict, 足す数)`：
  空の値の取り除き、不足キーの補充、
  型ごとのキー集め、数値への加算
- ✅ `value_length_counts(dict)` /
  `total_value_length(dict)` /
  `longest_value_key(dict)` /
  `shortest_value_key(dict)`：
  値の長さごとの件数、合計、最長・最短のキー
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 115: 文字列の拡充 10

- ✅ `take_words(文字列, 単語数)` /
  `drop_words(文字列, 単語数)` /
  `take_lines(文字列, 行数)` /
  `drop_lines(文字列, 行数)`：
  先頭の単語・行の取り出しと取り除き
  （個数は 0 以上で、ある分だけを返す）
- ✅ `reverse_lines(文字列)` / `sort_chars(文字列)` /
  `unique_words(文字列)` / `unique_chars(文字列)`：
  行の逆順、文字の並び替え、重複の除去
- ✅ `longest_line(文字列)` / `shortest_line(文字列)` /
  `line_lengths(文字列)` / `word_lengths(文字列)` /
  `count_unique_words(文字列)`：
  最長・最短の行、長さのリスト、単語の種類数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 116: 日付と時刻の拡充 9

- ✅ `is_first_day_of_quarter(日付)` /
  `is_last_day_of_quarter(日付)` / `is_leap_day(日付)`：
  四半期の初め・終わりと、うるう日の判定
- ✅ `add_decades(日付, 足す数)` /
  `decades_between(日付, 日付)`：
  年代（10 年）の加減と、まるごとの年代の差
- ✅ `days_in_fiscal_quarter(日付)` /
  `days_remaining_in_fiscal_quarter(日付)` /
  `business_days_in_fiscal_quarter(日付)` /
  `weekend_days_in_fiscal_quarter(日付)`：
  年度の四半期の日数・残り日数・営業日と週末の日数
- ✅ `weekday_count_in_half_year(日付, 曜日番号)` /
  `weekday_count_in_fiscal_year(日付, 曜日番号)`：
  半期と年度の曜日の数
- ✅ `start_of_fiscal_half_year(日付)` /
  `end_of_fiscal_half_year(日付)`：
  年度の半期の初めと終わり
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 117: ファイルとパスの拡充 9

- ✅ `has_same_stem(パス, パス)` /
  `is_path_descendant(パス, パス)`：名前の芯の一致と
  子孫関係の判定
- ✅ `is_same_size_file(パス, パス)` /
  `is_same_age_file(パス, パス)`：大きさと更新日時の
  一致の判定
- ✅ `take_last_path_parts(パス, 個数)` /
  `drop_path_parts(パス, 個数)` /
  `drop_last_path_parts(パス, 個数)` /
  `slice_path_parts(パス, 開始位置, 終了位置)` /
  `move_path_part(パス, 位置, 位置)` /
  `swap_path_parts(パス, 位置, 位置)`：末尾からの抽出と
  先頭・末尾からの取り除き、範囲の抽出、移動と入れ替え
- ✅ `list_nonempty_files([フォルダ])` /
  `count_nonempty_files([フォルダ])` /
  `median_file_size([フォルダ])`：空でないファイルの
  一覧と件数、直下の大きさの中央値
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧾 Phase 118: データ形式の拡充 8

- ✅ `key_values_to_csv(文字列[, 区切り])` /
  `csv_to_key_values(文字列[, 区切り])` /
  `query_string_to_csv(文字列[, 区切り])` /
  `csv_to_query_string(文字列[, 区切り])`：キーと値の行・
  クエリ文字列と CSV の変換（見出しは `key,value`）
- ✅ `ini_to_json_lines(文字列)` /
  `json_lines_to_ini(文字列)`：INI と JSON Lines の変換
  （空のセクションも残る）
- ✅ `json_lines_keys(文字列)` /
  `markdown_table_header(文字列)`：キーと見出しの抽出
- ✅ `count_csv_columns(文字列[, 区切り])` /
  `count_markdown_table_columns(文字列)` /
  `count_ini_sections(文字列)` /
  `count_toml_keys(文字列)` / `toml_sections(文字列)`：
  列数・セクション数・キー数と表の名前の集計
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 119: 正規表現の拡充 8

- ✅ `pattern_has_empty_match(文字列, パターン)` /
  `pattern_has_nonempty_match(文字列, パターン)`：
  空の部分への一致と空でない一致の判定
- ✅ `pattern_matches_not_containing(文字列, パターン, 部分)` /
  `pattern_matches_not_starting_with(文字列, パターン, 接頭辞)` /
  `pattern_matches_not_ending_with(文字列, パターン, 接尾辞)`：
  合わない一致の抽出
- ✅ `pattern_count_unique_matches(文字列, パターン)` /
  `pattern_median_match_length(文字列, パターン)` /
  `pattern_first_match_length(文字列, パターン)` /
  `pattern_last_match_length(文字列, パターン)`：
  種類数と長さの中央値・最初と最後の長さ
- ✅ `pattern_line_numbers_without_matching(文字列, パターン)`：
  一致しない行番号
- ✅ `pattern_mask_nth(文字列, パターン, 何番目か[, 伏せる文字])` /
  `pattern_wrap_first_match(文字列, パターン, 前, 後ろ)` /
  `pattern_wrap_last_match(文字列, パターン, 前, 後ろ)`：
  n 番目のマスクと最初・最後の囲み
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 120: 符号化とハッシュの拡充 8

- ✅ `checksum_fnv1a_32(文字列)` /
  `checksum_fnv1a_64(文字列)` / `checksum_djb2(文字列)`：
  FNV-1a（32 / 64 ビット）と djb2 のチェックサム
- ✅ `checksum_matches(文字列, 数[, 種類])` の種類に
  `"fnv1a32"` / `"fnv1a64"` / `"djb2"` を追加
- ✅ `encode_base32_crockford(文字列)` /
  `decode_base32_crockford(文字列)` /
  `is_valid_base32_crockford(文字列)`：
  見間違えにくい Crockford Base32 との往復と判定
- ✅ `encode_base36(文字列)` / `decode_base36(文字列)` /
  `is_valid_base36(文字列)`：数字と小文字だけの
  Base36 との往復と判定
- ✅ `base32_crockford_to_hex(文字列)` /
  `hex_to_base32_crockford(文字列)` /
  `base36_to_hex(文字列)` / `hex_to_base36(文字列)`：
  文字列に戻さない形同士の変換
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 121: 統計の拡充 9

- ✅ `frequency_table(list)` / `mode_count(list)`：
  値ごとの個数と最頻値の個数
- ✅ `percentage_below(list, 境界)` /
  `percentage_above(list, 境界)` /
  `percentage_between(list, 下限, 上限)`：
  境界に対する割合（範囲は両端を含む）
- ✅ `trimmed_values(list, 割合)` /
  `winsorized_values(list, 割合)`：
  両端を取り除いた値と残る端へ寄せた値
- ✅ `rolling_variance(list, 窓の大きさ)` /
  `rolling_standard_deviation(list, 窓の大きさ)` /
  `rolling_range(list, 窓の大きさ)`：
  窓をずらした分散・標準偏差・範囲
- ✅ `cumulative_variance(list)` /
  `cumulative_standard_deviation(list)`：
  先頭からの累積の分散・標準偏差
- ✅ `hoover_index(list)`：
  均等にするために移す割合
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🎲 Phase 122: 乱数の拡充 9

- ✅ `random_chi(自由度)` / `random_log_logistic(形, 尺度)` /
  `random_birnbaum_saunders(形, 尺度)`：
  カイ分布・対数ロジスティック分布・疲労寿命の分布
- ✅ `random_raised_cosine(位置, 尺度)` /
  `random_continuous_bernoulli(確率)`：
  範囲の決まった山の形の分布と 0 から 1 までの連続値
- ✅ `random_irwin_hall(個数)` / `random_bates(個数)` /
  `random_poisson_binomial(確率のリスト)`：
  一様な乱数の合計・平均と成功回数
- ✅ `random_segment(list)` / `random_drop_segment(list)` /
  `random_stride(list)`：
  連続した部分の取り出し・取り除きと間隔ごとの取り出し
- ✅ `random_reverse_prefix(list)` /
  `random_reverse_suffix(list)`：
  先頭・末尾だけの逆順
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 123: 整数と割合の拡充 8

- ✅ `is_nonagonal_number(整数)` / `is_decagonal_number(整数)` /
  `is_semiprime_number(整数)`：
  九角数・十角数・半素数の判定
- ✅ `nonagonal_number(整数)` / `decagonal_number(整数)` /
  `square_pyramidal_number(整数)`：
  九角数・十角数・四角錐数
- ✅ `jacobsthal_number(整数)` / `pell_number(整数)`：
  ヤコブスタール数・ペル数
- ✅ `ratio_to_basis_points(比)` /
  `basis_points_to_ratio(ベーシスポイント)` /
  `basis_points_to_fraction(ベーシスポイント)`：
  比とベーシスポイントの変換と分数への変換
- ✅ `fraction_to_per_mille(分子, 分母)` /
  `fraction_to_basis_points(分子, 分母)`：
  分数からパーミル・ベーシスポイントへの変換
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧺 Phase 124: リストの拡充 10

- ✅ `swap_elements(list, 位置, 位置)` /
  `reverse_range(list, 開始位置, 終了位置)`：
  要素の入れ替えと範囲の逆順
- ✅ `center_elements(list)`：中央の要素
- ✅ `count_inversions(list)`：逆転の件数
- ✅ `longest_ascending_run(list)` /
  `longest_descending_run(list)` /
  `split_ascending_runs(list)` /
  `split_descending_runs(list)`：
  単調な連続の抽出と切り分け
- ✅ `count_ascending_pairs(list)` /
  `count_descending_pairs(list)` /
  `count_equal_pairs(list)`：隣り合う組の件数
- ✅ `adjacent_sums(list)` / `adjacent_products(list)`：
  隣り合う数値の和・積
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 125: 辞書の拡充 10

- ✅ `keys_at_least_value(dict, しきい値)` /
  `keys_at_most_value(dict, しきい値)`：
  値がしきい値以上・以下のキーの一覧
  （同じ値のキーも含める）
- ✅ `center_entries(dict)` / `every_nth_entry(dict, 間隔)`：
  中央の組と間隔ごとの組の抽出
- ✅ `reverse_range_entries(dict, 開始位置, 終了位置)` /
  `wrap_values(dict, 前, 後ろ)`：
  範囲の逆順と文字列値の囲み
- ✅ `negate_values(dict)` / `absolute_values(dict)` /
  `reciprocal_values(dict)`：
  符号の反転・絶対値・逆数への変換
- ✅ `count_positive_values(dict)` /
  `count_negative_values(dict)` / `count_zero_values(dict)` /
  `average_value_length(dict)`：
  正・負・0 の件数と値の長さの平均
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 126: 文字列の拡充 11

- ✅ `center_chars(文字列)` / `center_words(文字列)`：
  中央の文字と単語の抽出
  （奇数個なら 1 つ、偶数個なら 2 つ）
- ✅ `every_nth_word(文字列, 間隔)` /
  `every_nth_char(文字列, 間隔)`：
  先頭から間隔ごとの単語・文字の抽出
- ✅ `words_at_least_length(文字列, 長さ)` /
  `words_at_most_length(文字列, 長さ)`：
  長さが指定以上・以下の単語の絞り込み
  （同じ長さの単語も含める）
- ✅ `reverse_range_chars(文字列, 開始位置, 終了位置)` /
  `reverse_each_word(文字列)` /
  `sort_words_by_length(文字列)` /
  `wrap_words(文字列, 前, 後ろ)`：
  範囲の逆順、単語ごとの逆順、長さ順の並び替え、
  単語の前後への文字列の追加
- ✅ `count_vowels(文字列)` / `count_consonants(文字列)` /
  `is_all_same_char(文字列)`：
  英字の母音・子音の件数と同じ文字だけかの判定
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 127: 日付と時刻の拡充 10

- ✅ `is_first_day_of_fiscal_year(日付)` /
  `is_last_day_of_fiscal_year(日付)` /
  `is_first_day_of_fiscal_half_year(日付)` /
  `is_last_day_of_fiscal_half_year(日付)`：
  年度と年度の半期の初め・終わりの判定
- ✅ `add_centuries(日付, 足す数)` /
  `centuries_between(日付, 日付)`：
  世紀（100 年）の加減とまるごとの世紀の差
- ✅ `days_in_fiscal_half_year(日付)` /
  `days_remaining_in_fiscal_half_year(日付)` /
  `business_days_in_fiscal_half_year(日付)` /
  `weekend_days_in_fiscal_half_year(日付)`：
  年度の半期の日数・残り日数・営業日と週末の日数
- ✅ `weekday_count_in_fiscal_quarter(日付, 曜日番号)` /
  `weekday_count_in_fiscal_half_year(日付, 曜日番号)` /
  `fiscal_half_year(日付)`：
  年度の四半期と半期の曜日の数と、年度の半期の番号
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 128: ファイルとパスの拡充 10

- ✅ `is_path_child(パス, 親パス)` /
  `is_path_parent(パス, 子パス)` /
  `is_same_path_depth(パス, パス)`：
  直下の子・直接の親・深さの一致の判定
- ✅ `first_path_part(パス)` / `last_path_part(パス)` /
  `center_path_parts(パス)`：
  最初・最後・中央の部分の抽出
- ✅ `duplicate_path_part(パス, 位置)` /
  `rotate_path_parts(パス, ずらす数)` /
  `sort_path_parts(パス)` / `unique_path_parts(パス)`：
  部分の複製・回転・並び替え・重複取り除き
- ✅ `list_larger_files(フォルダ, 大きさ)` /
  `count_larger_files(フォルダ, 大きさ)` /
  `extension_average_sizes([フォルダ])`：
  指定より大きいファイルの一覧と件数、拡張子別の平均
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧾 Phase 129: データ形式の拡充 9

- ✅ `key_values_to_json_lines(文字列)` /
  `json_lines_to_key_values(文字列)` /
  `query_string_to_json_lines(文字列)` /
  `json_lines_to_query_string(文字列)`：
  キーと値の行・クエリ文字列と JSON Lines の変換
- ✅ `toml_to_csv(文字列[, 区切り])` /
  `csv_to_toml(文字列[, 区切り])`：
  TOML と CSV の変換
- ✅ `query_string_keys(文字列)` /
  `key_values_keys(文字列)` /
  `toml_section_keys(文字列, 表)` /
  `json_lines_values(文字列, キー)`：
  キーと値の抽出
- ✅ `count_query_string_pairs(文字列)` /
  `count_key_values(文字列)` /
  `count_toml_sections(文字列)`：
  組と表の件数の集計
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 130: 正規表現の拡充 9

- ✅ `pattern_center_matches(文字列, パターン)` /
  `pattern_every_nth_match(文字列, パターン, 間隔)` /
  `pattern_matches_length_between(文字列, パターン, 短い側, 長い側)` /
  `pattern_nth_from_end_match(文字列, パターン, 何番目か)`：
  中央・n 個おき・長さの範囲・後ろからの抽出
- ✅ `pattern_reverse_each_match(文字列, パターン)` /
  `pattern_sort_matches_by_length(文字列, パターン)`：
  一致ごとの反転と長さ順の並び替え
- ✅ `pattern_wrap_nth_match(文字列, パターン, 何番目か, 前, 後ろ)` /
  `pattern_mask_between(文字列, パターン, 開始, 終了[, 伏せる文字])`：
  n 番目の囲みと範囲のマスク
- ✅ `pattern_count_empty_matches(文字列, パターン)` /
  `pattern_count_nonempty_matches(文字列, パターン)` /
  `pattern_max_match_length(文字列, パターン)` /
  `pattern_min_match_length(文字列, パターン)` /
  `pattern_total_gap_length(文字列, パターン)`：
  空・空でない一致の件数、長さの最大・最小、間の部分の合計
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 131: 符号化とハッシュの拡充 9

- ✅ `hash_md5(文字列)` / `hash_sha1(文字列)`：
  古い方式のハッシュ（32 / 40 桁。改ざん防止には
  使えず、古い値との照合用。`hash_matches` /
  `is_valid_hash` の方式にも追加）
- ✅ `checksum_fnv1_32(文字列)` /
  `checksum_fnv1_64(文字列)` / `checksum_sdbm(文字列)`：
  FNV-1（掛け算が先）と sdbm のチェックサム
  （`checksum_matches` の種類にも追加）
- ✅ `encode_base91(文字列)` / `decode_base91(文字列)` /
  `is_valid_base91(文字列)`：Base91 との往復と判定
- ✅ `base91_to_hex(文字列)` / `hex_to_base91(文字列)`：
  文字列に戻さない形同士の変換
- ✅ `encode_uu(文字列)` / `decode_uu(文字列)` /
  `is_valid_uu(文字列)`：uuencode との往復と判定
  （45 バイトごとに 1 行、0 の文字は `` ` ``）
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 132: 統計の拡充 10

- ✅ `atkinson_index(list, 不平等回避度)` /
  `theil_index(list)` / `palma_ratio(list)`：
  不平等の指数と上位・下位の合計の比
- ✅ `percentile_ratio(list, 高い側, 低い側)` /
  `relative_mean_deviation(list)` /
  `index_of_dispersion(list)`：
  百分位数の比と相対的なばらつき
- ✅ `pearson_mode_skewness(list)` /
  `hodges_lehmann_estimator(list)` /
  `shorth_mean(list)`：
  平均と最頻値の差による歪みと外れ値に強い代表値
- ✅ `autocorrelation(list, ずらす数)` /
  `durbin_watson_statistic(list)`：
  並びの関係
- ✅ `weighted_moving_average(list, 窓の大きさ)` /
  `cumulative_median(list)`：
  新しい値ほど重い移動平均と累積中央値
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🎲 Phase 133: 乱数の拡充 10

- ✅ `random_exponential_power(形, 尺度)` /
  `random_moyal(位置, 尺度)` /
  `random_asymmetric_laplace(位置, 尺度, 偏り)`：
  指数べき分布・モヤル分布・非対称ラプラス分布
- ✅ `random_hermite(平均, 平均)` /
  `random_polya_aeppli(平均, 確率)` /
  `random_neyman_type_a(平均, 内側の平均)`：
  まとまりで数える分布
- ✅ `random_discrete_uniform(下限, 上限)` /
  `random_truncated_exponential(率, 下限, 上限)`：
  範囲の決まった抽選
- ✅ `random_shuffle_prefix(list)` /
  `random_shuffle_suffix(list)` /
  `random_rotate_prefix(list)` /
  `random_rotate_suffix(list)`：
  先頭・末尾だけの並び替えと回転
- ✅ `random_interleave_halves(list)`：
  前半と後半の交互の混ぜ合わせ
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 134: 整数と割合の拡充 9

- ✅ `is_hendecagonal_number(整数)` /
  `is_dodecagonal_number(整数)` /
  `is_practical_number(整数)`：
  十一角数・十二角数・実用数の判定
- ✅ `hendecagonal_number(整数)` /
  `dodecagonal_number(整数)` /
  `pentagonal_pyramidal_number(整数)`：
  十一角数・十二角数・五角錐数
- ✅ `jacobsthal_lucas_number(整数)` /
  `pell_lucas_number(整数)`：
  ヤコブスタール・リュカ数とペル・リュカ数
- ✅ `ratio_to_parts_per_million(比)` /
  `parts_per_million_to_ratio(ppm)` /
  `percent_to_parts_per_million(割合)` /
  `parts_per_million_to_percent(ppm)` /
  `fraction_to_parts_per_million(分子, 分母)`：
  比・割合・分数と ppm の変換
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧺 Phase 135: リストの拡充 11

- ✅ `first_half(list)` / `second_half(list)` /
  `even_index_elements(list)` / `odd_index_elements(list)`：
  前半・後半と偶数・奇数位置の抽出
- ✅ `local_maxima(list)` / `local_minima(list)`：
  両隣より大きい・小さい要素の抽出
- ✅ `remove_min_element(list)` / `remove_max_element(list)`：
  最小・最大要素の取り除き
- ✅ `sort_range(list, 開始位置, 終了位置)` /
  `rotate_range(list, 開始位置, 終了位置, ずらす数)`：
  範囲の並び替えと回転
- ✅ `adjacent_ratios(list)` / `count_sign_changes(list)` /
  `count_between(list, 下限, 上限)`：
  隣り合う比、符号の変化、範囲内の件数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 136: 辞書の拡充 11

- ✅ `first_half_entries(dict)` / `second_half_entries(dict)` /
  `even_index_entries(dict)` / `odd_index_entries(dict)`：
  前半・後半と偶数・奇数位置の組の抽出
- ✅ `remove_min_entry(dict)` / `remove_max_entry(dict)`：
  最小・最大の組の取り除き
- ✅ `sort_range_entries(dict, 開始位置, 終了位置)` /
  `rotate_range_entries(dict, 開始位置, 終了位置, ずらす数)`：
  範囲の並び替えと回転
- ✅ `keys_between_values(dict, 下限, 上限)` /
  `count_values_between(dict, 下限, 上限)`：
  範囲内の値のキーと件数
- ✅ `square_values(dict)` / `sqrt_values(dict)` /
  `sign_values(dict)`：値の 2 乗・平方根・符号への変換
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 137: 文字列の拡充 12

- ✅ `first_half_chars(文字列)` / `second_half_chars(文字列)` /
  `even_index_chars(文字列)` / `odd_index_chars(文字列)`：
  前半・後半と偶数・奇数位置の文字の抽出
- ✅ `even_index_words(文字列)` / `odd_index_words(文字列)`：
  偶数・奇数位置の単語の抽出
- ✅ `remove_shortest_word(文字列)` /
  `remove_longest_word(文字列)`：最短・最長単語の取り除き
- ✅ `sort_range_chars(文字列, 開始位置, 終了位置)` /
  `rotate_range_chars(文字列, 開始位置, 終了位置, ずらす数)`：
  範囲の並び替えと回転
- ✅ `words_between_lengths(文字列, 下限, 上限)` /
  `count_words_between(文字列, 下限, 上限)`：
  長さ範囲内の単語と件数
- ✅ `count_distinct_chars(文字列)`：文字の種類数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 138: 日付と時刻の拡充 11

- ✅ `is_first_day_of_half_year(日付)` /
  `is_last_day_of_half_year(日付)`：半期の初めと終わりの判定
- ✅ `is_first_day_of_week(日付)` /
  `is_last_day_of_week(日付)`：週の初めと終わりの判定
- ✅ `add_millennia(日付, 数)` /
  `millennia_between(開始, 終了)`：千年紀の加減と差
- ✅ `start_of_decade(日付)` / `end_of_decade(日付)`：
  年代の初めと終わり
- ✅ `days_in_decade(日付)` /
  `days_remaining_in_decade(日付)`：年代の日数と残り日数
- ✅ `business_days_in_decade(日付)` /
  `weekend_days_in_decade(日付)`：年代の営業日と週末の日数
- ✅ `weekday_count_in_decade(日付, 曜日番号)`：年代の曜日の数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 139: ファイルとパスの拡充 11

- ✅ `first_half_path_parts(パス)` /
  `second_half_path_parts(パス)`：前半・後半の部分
- ✅ `even_index_path_parts(パス)` /
  `odd_index_path_parts(パス)`：偶数・奇数位置の部分
- ✅ `remove_shortest_path_part(パス)` /
  `remove_longest_path_part(パス)`：最短・最長の部分の取り除き
- ✅ `sort_range_path_parts(パス, 開始位置, 終了位置)` /
  `rotate_range_path_parts(パス, 開始位置, 終了位置, ずらす数)`：
  範囲の並び替えと回転
- ✅ `path_parts_between_lengths(パス, 下限, 上限)` /
  `count_path_parts_between(パス, 下限, 上限)`：
  長さ範囲内の部分と件数
- ✅ `count_distinct_path_parts(パス)`：部分の種類数
- ✅ `list_smaller_files(フォルダ, 大きさ)` /
  `count_smaller_files(フォルダ, 大きさ)`：
  指定より小さいファイルの一覧と件数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧾 Phase 140: データ形式の拡充 10

- ✅ `ini_to_markdown_table(文字列)` /
  `markdown_table_to_ini(文字列)`：INI と Markdown 表の変換
- ✅ `toml_to_markdown_table(文字列)` /
  `markdown_table_to_toml(文字列)`：TOML と Markdown 表の変換
- ✅ `key_values_to_markdown_table(文字列)` /
  `markdown_table_to_key_values(文字列)`：
  キーと値の行と Markdown 表の変換
- ✅ `query_string_to_markdown_table(文字列)` /
  `markdown_table_to_query_string(文字列)`：
  クエリ文字列と Markdown 表の変換
- ✅ `toml_to_json_lines(文字列)` /
  `json_lines_to_toml(文字列)`：TOML と JSON Lines の変換
- ✅ `ini_section_keys(文字列, セクション)`：キーの取り出し
- ✅ `toml_key_counts(文字列)` /
  `count_toml_entries(文字列)`：表ごとのキー数と組の合計
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 141: 正規表現の拡充 10

- ✅ `pattern_first_half_matches(文字列, パターン)` /
  `pattern_second_half_matches(文字列, パターン)` /
  `pattern_even_index_matches(文字列, パターン)` /
  `pattern_odd_index_matches(文字列, パターン)` /
  `pattern_matches_longer_than(文字列, パターン, 長さ)` /
  `pattern_matches_shorter_than(文字列, パターン, 長さ)`：
  前半・後半・偶数位置・奇数位置・長さより長い／短い抽出
- ✅ `pattern_upper_each_match(文字列, パターン)` /
  `pattern_lower_each_match(文字列, パターン)` /
  `pattern_sort_matches_by_length_desc(文字列, パターン)`：
  一致ごとの大文字化・小文字化と長さの降順の並び替え
- ✅ `pattern_match_length_range(文字列, パターン)` /
  `pattern_longest_gap_length(文字列, パターン)` /
  `pattern_shortest_gap_length(文字列, パターン)` /
  `pattern_average_gap_length(文字列, パターン)`：
  長さの幅、間の部分の長さの最大・最小・平均
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 142: 符号化とハッシュの拡充 10

- ✅ `hmac_md5(文字列, 鍵)` / `hmac_sha1(文字列, 鍵)`：
  古い方式の鍵付きハッシュ（`hmac_matches` の方式にも追加）
- ✅ `checksum_jenkins_32(文字列)` / `checksum_bkdr(文字列)` /
  `checksum_crc32c(文字列)`：Jenkins・BKDR・CRC32C の
  チェックサム（`checksum_matches` の種類にも追加）
- ✅ `encode_xx(文字列)` / `decode_xx(文字列)` /
  `is_valid_xx(文字列)` / `xx_to_hex(文字列)` /
  `hex_to_xx(文字列)`：xxencode との往復・判定・16 進数変換
- ✅ `encode_utf7(文字列)` / `decode_utf7(文字列)` /
  `is_valid_utf7(文字列)`：UTF-7 との往復と判定
- ✅ 形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 143: 統計の拡充 11

- ✅ `interpercentile_range(list, 高い側, 低い側)` /
  `decile_ratio(list)` / `quartile_ratio(list)`：
  百分位数の差と、十分位数・四分位数の比
- ✅ `coefficient_of_quartile_variation(list)` /
  `coefficient_of_range_variation(list)`：相対的な散らばり
- ✅ `trimmed_variance(list, 割合)` /
  `winsorized_variance(list, 割合)` /
  `trimmed_standard_deviation(list, 割合)`：
  両端を取り除いた・寄せた値のばらつき
- ✅ `qn_scale_estimator(list)` /
  `sn_scale_estimator(list)`：外れ値に強い尺度
- ✅ `normalized_entropy(list)` /
  `renyi_entropy(list, 次数)` /
  `effective_number_of_species(list)`：割合の散らばり
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🎲 Phase 144: 乱数の拡充 11

- ✅ `random_lindley(率)` /
  `random_pert(下限, 最頻値, 上限)` /
  `random_trapezoidal(下限, 左の最頻値, 右の最頻値, 上限)`：
  リンドレー分布・PERT 分布・台形分布
- ✅ `random_benford()` /
  `random_discrete_weibull(残る割合, 形)` /
  `random_discrete_laplace(確率)`：
  先頭の数字と整数の分布
- ✅ `random_folded_normal(平均, 標準偏差)` /
  `random_truncated_laplace(位置, 尺度, 下限, 上限)`：
  折り返し正規分布と範囲だけに出るラプラス分布
- ✅ `random_shuffle_even(list)` /
  `random_shuffle_odd(list)` /
  `random_shuffle_pairs(list)` /
  `random_permute_blocks(list, 大きさ)`：
  位置・組・塊ごとの並び替え
- ✅ `random_tournament(list)`：勝ち残りの抽選
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 145: 整数と割合の拡充 10

- ✅ `is_tridecagonal_number(整数)` /
  `is_tetradecagonal_number(整数)` /
  `is_smith_number(整数)`：
  十三角数・十四角数・スミス数の判定
- ✅ `tridecagonal_number(整数)` /
  `tetradecagonal_number(整数)` /
  `hexagonal_pyramidal_number(整数)`：
  十三角数・十四角数・六角錐数
- ✅ `tribonacci_number(整数)` /
  `padovan_number(整数)`：
  トリボナッチ数・パドヴァン数
- ✅ `ratio_to_parts_per_billion(比)` /
  `parts_per_billion_to_ratio(ppb)` /
  `percent_to_parts_per_billion(割合)` /
  `parts_per_billion_to_percent(ppb)` /
  `fraction_to_parts_per_billion(分子, 分母)`：
  比・割合・分数と ppb の変換
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧺 Phase 146: リストの拡充 12

- ✅ `first_third(list)` / `middle_third(list)` /
  `last_third(list)`：3 等分の抽出
- ✅ `drop_smallest(list, 個数)` /
  `drop_largest(list, 個数)` /
  `keep_smallest(list, 個数)` /
  `keep_largest(list, 個数)`：
  小さい・大きい要素の取り除きと保持
- ✅ `adjacent_absolute_differences(list)` /
  `reverse_sort_range(list, 開始位置, 終了位置)`：
  隣り合う絶対差と範囲の降順の並び替え
- ✅ `count_above_value(list, 境界)` /
  `count_below_value(list, 境界)` /
  `indices_between(list, 下限, 上限)` /
  `elements_between(list, 下限, 上限)`：
  境界より上・下の件数と範囲内の位置・要素
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 147: 辞書の拡充 12

- ✅ `first_third_entries(dict)` /
  `middle_third_entries(dict)` /
  `last_third_entries(dict)`：3 等分の組の抽出
- ✅ `drop_smallest_entries(dict, 個数)` /
  `drop_largest_entries(dict, 個数)` /
  `keep_smallest_entries(dict, 個数)` /
  `keep_largest_entries(dict, 個数)`：
  小さい・大きい組の取り除きと保持
- ✅ `adjacent_value_differences(dict)` /
  `reverse_sort_range_entries(dict, 開始位置, 終了位置)`：
  隣り合う値の絶対差と範囲の降順の並び替え
- ✅ `count_values_above(dict, 境界)` /
  `count_values_below(dict, 境界)` /
  `entries_between_values(dict, 下限, 上限)` /
  `values_between_values(dict, 下限, 上限)`：
  境界より上・下の件数と範囲内の組・値
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 148: 文字列の拡充 13

- ✅ `first_third_chars(文字列)` /
  `middle_third_chars(文字列)` /
  `last_third_chars(文字列)`：3 等分の文字の抽出
- ✅ `drop_shortest_words(文字列, 個数)` /
  `drop_longest_words(文字列, 個数)` /
  `keep_shortest_words(文字列, 個数)` /
  `keep_longest_words(文字列, 個数)`：
  短い・長い単語の取り除きと保持
- ✅ `adjacent_word_length_differences(文字列)` /
  `reverse_sort_range_chars(文字列, 開始位置, 終了位置)`：
  隣り合う単語の長さの絶対差と範囲の降順の並び替え
- ✅ `count_words_longer_than(文字列, 境界)` /
  `count_words_shorter_than(文字列, 境界)` /
  `chars_between(文字列, 下限, 上限)` /
  `count_chars_between(文字列, 下限, 上限)`：
  境界より長い・短い件数と文字コード範囲内の文字・件数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 149: 日付と時刻の拡充 12

- ✅ `is_first_day_of_decade(日付)` /
  `is_last_day_of_decade(日付)` /
  `is_first_day_of_century(日付)` /
  `is_last_day_of_century(日付)`：
  年代と世紀の初め・終わりの判定
- ✅ `is_same_decade(日付, 日付)` /
  `is_same_century(日付, 日付)`：
  同じ年代・世紀かの判定
- ✅ `start_of_century(日付)` / `end_of_century(日付)` /
  `days_in_century(日付)` /
  `days_remaining_in_century(日付)`：
  世紀の初めと終わり・日数・残り日数
- ✅ `business_days_in_century(日付)` /
  `weekend_days_in_century(日付)` /
  `weekday_count_in_century(日付, 曜日番号)`：
  世紀の営業日と週末の日数・曜日の数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 150: ファイルとパスの拡充 13

- ✅ `first_third_path_parts(パス)` /
  `middle_third_path_parts(パス)` /
  `last_third_path_parts(パス)`：
  3 等分した前・真ん中・後ろの部分
- ✅ `drop_shortest_path_parts(パス, 個数)` /
  `drop_longest_path_parts(パス, 個数)` /
  `keep_shortest_path_parts(パス, 個数)` /
  `keep_longest_path_parts(パス, 個数)`：
  短い・長い部分の取り除きと保持
- ✅ `adjacent_path_part_length_differences(パス)` /
  `reverse_sort_range_path_parts(パス, 開始位置, 終了位置)`：
  隣り合う部分の長さの差と範囲の降順
- ✅ `count_path_parts_longer_than(パス, 境界)` /
  `count_path_parts_shorter_than(パス, 境界)`：
  境界より長い・短い部分の件数
- ✅ `list_files_between_sizes(フォルダ, 下限, 上限)` /
  `count_files_between_sizes(フォルダ, 下限, 上限)`：
  大きさの範囲内のファイルの一覧と件数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧾 Phase 151: データ形式の拡充 13

- ✅ `key_values_to_toml(文字列)` /
  `toml_to_key_values(文字列)` /
  `query_string_to_toml(文字列)` /
  `toml_to_query_string(文字列)`：
  キーと値・クエリ文字列と平らな TOML の変換
- ✅ `ini_section_values(文字列, セクション)` /
  `toml_section_values(文字列, 表)` /
  `query_string_values(文字列)` /
  `key_values_values(文字列)`：値の取り出し
- ✅ `first_third_json_lines(文字列)` /
  `middle_third_json_lines(文字列)` /
  `last_third_json_lines(文字列)`：
  JSON Lines の 3 等分
- ✅ `reverse_sort_range_json_lines(文字列, 開始位置, 終了位置)` /
  `adjacent_json_line_length_differences(文字列)`：
  範囲の中だけの降順と隣り合う件の長さの差
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔎 Phase 152: 正規表現の拡充 11

- ✅ `pattern_first_third_matches(文字列, パターン[, 指定])` /
  `pattern_middle_third_matches(文字列, パターン[, 指定])` /
  `pattern_last_third_matches(文字列, パターン[, 指定])`：
  一致の 3 等分
- ✅ `pattern_drop_shortest_matches(文字列, パターン, 個数[, 指定])` /
  `pattern_drop_longest_matches(文字列, パターン, 個数[, 指定])` /
  `pattern_keep_shortest_matches(文字列, パターン, 個数[, 指定])` /
  `pattern_keep_longest_matches(文字列, パターン, 個数[, 指定])`：
  短い・長い一致の取り除きと保持
- ✅ `pattern_adjacent_match_length_differences(文字列, パターン[, 指定])` /
  `pattern_reverse_sort_range_matches(文字列, パターン, 開始位置, 終了位置[, 指定])`：
  隣り合う一致の長さの差と範囲の中だけの降順
- ✅ `pattern_count_matches_longer_than(文字列, パターン, 境界[, 指定])` /
  `pattern_count_matches_shorter_than(文字列, パターン, 境界[, 指定])` /
  `pattern_gap_length_range(文字列, パターン[, 指定])` /
  `pattern_median_gap_length(文字列, パターン[, 指定])`：
  境界より長い・短い一致の件数と間の部分の長さの幅・中央値
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔐 Phase 153: エンコーディングとハッシュの拡充 11

- ✅ `checksum_elf(文字列)` / `checksum_ap(文字列)` /
  `checksum_js(文字列)`：ELF・AP・JS のチェックサム
- ✅ `uu_to_hex(文字列)` / `hex_to_uu(文字列)`：
  uuencode と 16 進数の相互変換
- ✅ `encode_caesar(文字列, ずらす数)` /
  `decode_caesar(文字列, ずらす数)` /
  `encode_atbash(文字列)` / `decode_atbash(文字列)`：
  シーザー暗号とアトバシュ暗号
- ✅ `encode_morse(文字列)` / `decode_morse(文字列)` /
  `is_valid_morse(文字列)` / `checksum_luhn(文字列)`：
  モールス信号の往復・判定と Luhn チェック
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📈 Phase 154: 統計の拡充 12

- ✅ `winsorized_standard_deviation(list, 割合)` /
  `trimmed_sample_variance(list, 割合)` /
  `trimmed_sample_standard_deviation(list, 割合)` /
  `winsorized_sample_variance(list, 割合)` /
  `winsorized_sample_standard_deviation(list, 割合)`：
  両端を除いた・寄せた標本のばらつき
- ✅ `normalized_median_absolute_deviation(list)` /
  `shamos_scale_estimator(list)` /
  `biweight_location(list)` /
  `biweight_midvariance(list)`：外れ値に強い尺度と代表値
- ✅ `tsallis_entropy(list, 次数)` /
  `hill_number(list, 次数)` /
  `inverse_simpson_index(list)` /
  `berger_parker_index(list)`：割合の散らばり
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🎲 Phase 155: 乱数の拡充 12

- ✅ `random_circular_uniform()` /
  `random_beta_geometric(α, β)` /
  `random_exponential_logarithmic(確率, 率)`：角度と
  確率そのものを引く分布
- ✅ `random_galton_watson(平均, 世代数)` /
  `random_compound_poisson(平均, 金額の平均)`：
  世代を重ねる個体数と件数ぶんの合計
- ✅ `random_rounded_normal(平均, 標準偏差)` /
  `random_delaporte(ポアソン平均, 成功回数, 確率)` /
  `random_zero_inflated_negative_binomial(0 の確率, 成功回数, 確率)`：
  整数へ丸めた正規分布と 0 が多い個数
- ✅ `random_shuffle_blocks(list, 大きさ)` /
  `random_reverse_blocks(list, 大きさ)` /
  `random_rotate_blocks(list, 大きさ)` /
  `random_shuffle_triples(list)` /
  `random_knockout(list)`：塊の中だけの並び替えと勝ち抜き
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 156: 整数と割合の拡充 11

- ✅ `is_pentadecagonal_number(整数)` /
  `is_hexadecagonal_number(整数)` /
  `is_happy_number(整数)`：十五角数・十六角数・
  ハッピー数の判定
- ✅ `pentadecagonal_number(整数)` /
  `hexadecagonal_number(整数)` /
  `heptagonal_pyramidal_number(整数)` /
  `perrin_number(整数)` /
  `motzkin_number(整数)`：数列の値
- ✅ `ratio_to_parts_per_trillion(比)` /
  `parts_per_trillion_to_ratio(ppt)` /
  `percent_to_parts_per_trillion(割合)` /
  `parts_per_trillion_to_percent(ppt)` /
  `fraction_to_parts_per_trillion(分子, 分母)`：
  比・割合・分数と ppt の変換
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🧺 Phase 157: リストの拡充 13

- ✅ `first_quarter(list)` / `second_quarter(list)` /
  `third_quarter(list)` / `fourth_quarter(list)`：
  4 等分の抽出
- ✅ `count_at_least_value(list, 境界)` /
  `count_at_most_value(list, 境界)`：
  境界以上・以下の件数
- ✅ `indices_above(list, 境界)` /
  `indices_below(list, 境界)` /
  `elements_above(list, 境界)` /
  `elements_below(list, 境界)`：
  境界より上・下の位置と要素
- ✅ `adjacent_maxima(list)` / `adjacent_minima(list)` /
  `adjacent_averages(list)`：
  隣り合う大きい方・小さい方と平均
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📖 Phase 158: 辞書の拡充 13

- ✅ `first_quarter_entries(dict)` /
  `second_quarter_entries(dict)` /
  `third_quarter_entries(dict)` /
  `fourth_quarter_entries(dict)`：
  4 等分の組の抽出
- ✅ `count_values_at_least(dict, 境界)` /
  `count_values_at_most(dict, 境界)`：
  境界以上・以下の件数
- ✅ `entries_above_values(dict, 境界)` /
  `entries_below_values(dict, 境界)` /
  `values_above_values(dict, 境界)` /
  `values_below_values(dict, 境界)`：
  境界より上・下の組と値
- ✅ `adjacent_value_maxima(dict)` /
  `adjacent_value_minima(dict)` /
  `adjacent_value_averages(dict)`：
  隣り合う値の大きい方・小さい方と平均
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 159: 文字列の拡充 14

- ✅ `first_quarter_chars(文字列)` /
  `second_quarter_chars(文字列)` /
  `third_quarter_chars(文字列)` /
  `fourth_quarter_chars(文字列)`：
  4 等分の文字の抽出
- ✅ `count_words_at_least_length(文字列, 境界)` /
  `count_words_at_most_length(文字列, 境界)`：
  長さが境界以上・以下の単語の件数
- ✅ `words_longer_than(文字列, 境界)` /
  `words_shorter_than(文字列, 境界)`：
  境界より長い・短い単語
- ✅ `adjacent_word_length_maxima(文字列)` /
  `adjacent_word_length_minima(文字列)` /
  `adjacent_word_length_averages(文字列)`：
  隣り合う単語の長さの大きい方・小さい方と平均
- ✅ `chars_above(文字列, 境界)` /
  `chars_below(文字列, 境界)`：
  境界より上・下の文字
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 160: 日付と時刻の拡充 13

- ✅ `is_first_day_of_millennium(日付)` /
  `is_last_day_of_millennium(日付)` /
  `is_same_millennium(日付, 日付)`：千年紀の初めと
  終わり、同じ千年紀かの判定
- ✅ `start_of_millennium(日付)` /
  `end_of_millennium(日付)` /
  `days_in_millennium(日付)` /
  `days_remaining_in_millennium(日付)`：千年紀の
  初めと終わり・日数・残り日数
- ✅ `business_days_in_millennium(日付)` /
  `weekend_days_in_millennium(日付)` /
  `weekday_count_in_millennium(日付, 曜日番号)`：千年紀の
  営業日と週末の日数・曜日の数
- ✅ `decade_start_year(日付)` /
  `century_start_year(日付)` /
  `millennium_start_year(日付)`：年代・世紀・
  千年紀の始まる年
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 161: ファイルとパスの拡充 14

- ✅ `first_quarter_path_parts(パス)` /
  `second_quarter_path_parts(パス)` /
  `third_quarter_path_parts(パス)` /
  `fourth_quarter_path_parts(パス)`：4 等分した各部分
- ✅ `count_path_parts_at_least_length(パス, 境界)` /
  `count_path_parts_at_most_length(パス, 境界)`：
  境界以上・以下の長さの部分の件数
- ✅ `path_parts_longer_than(パス, 境界)` /
  `path_parts_shorter_than(パス, 境界)`：
  境界より長い・短い部分
- ✅ `adjacent_path_part_length_maxima(パス)` /
  `adjacent_path_part_length_minima(パス)` /
  `adjacent_path_part_length_averages(パス)`：
  隣り合う部分の長さの最大・最小・平均
- ✅ `list_files_at_least_size(フォルダ, 境界)` /
  `count_files_at_least_size(フォルダ, 境界)`：
  指定の大きさ以上の直下ファイルの一覧と件数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 162: 整数と割合の拡充 12

- ✅ `is_heptadecagonal_number(整数)` /
  `is_octadecagonal_number(整数)` /
  `is_composite_number(整数)`：十七角数・十八角数・
  合成数の判定
- ✅ `heptadecagonal_number(整数)` /
  `octadecagonal_number(整数)` /
  `octagonal_pyramidal_number(整数)` /
  `narayana_number(整数)` /
  `recaman_number(整数)`：数列の値
- ✅ `ratio_to_parts_per_quadrillion(比)` /
  `parts_per_quadrillion_to_ratio(ppq)` /
  `percent_to_parts_per_quadrillion(割合)` /
  `parts_per_quadrillion_to_percent(ppq)` /
  `fraction_to_parts_per_quadrillion(分子, 分母)`：
  比・割合・分数と ppq の変換
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 163: 文字列の拡充 15

- ✅ `first_fifth_chars(文字列)` /
  `second_fifth_chars(文字列)` /
  `third_fifth_chars(文字列)` /
  `fourth_fifth_chars(文字列)` /
  `fifth_fifth_chars(文字列)`：
  5 等分の文字の抽出
- ✅ `count_lines_at_least_length(文字列, 境界)` /
  `count_lines_at_most_length(文字列, 境界)`：
  長さが境界以上・以下の行の件数
- ✅ `lines_longer_than(文字列, 境界)` /
  `lines_shorter_than(文字列, 境界)`：
  境界より長い・短い行
- ✅ `adjacent_line_length_maxima(文字列)` /
  `adjacent_line_length_minima(文字列)` /
  `adjacent_line_length_averages(文字列)`：
  隣り合う行の長さの大きい方・小さい方と平均
- ✅ `chars_at_or_above(文字列, 境界)` /
  `chars_at_or_below(文字列, 境界)`：
  境界そのものを含む上・下の文字
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 164: 日付と時刻の拡充 14

- ✅ `decade_end_year(日付)` /
  `century_end_year(日付)` /
  `millennium_end_year(日付)`：年代・世紀・
  千年紀の終わる年
- ✅ `year_in_decade(日付)` /
  `year_in_century(日付)` /
  `year_in_millennium(日付)`：年代・世紀・
  千年紀の何年目か
- ✅ `years_elapsed_in_decade(日付)` /
  `years_elapsed_in_century(日付)` /
  `years_elapsed_in_millennium(日付)`：年代・世紀・
  千年紀で過ぎた年数
- ✅ `years_remaining_in_decade(日付)` /
  `years_remaining_in_century(日付)` /
  `years_remaining_in_millennium(日付)`：年代・世紀・
  千年紀の残り年数
- ✅ `leap_years_in_decade(日付)` /
  `leap_years_in_century(日付)` /
  `leap_years_in_millennium(日付)`：年代・世紀・
  千年紀のうるう年の数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 165: ファイルとパスの拡充 15

- ✅ `first_fifth_path_parts(パス)` /
  `second_fifth_path_parts(パス)` /
  `third_fifth_path_parts(パス)` /
  `fourth_fifth_path_parts(パス)` /
  `fifth_fifth_path_parts(パス)`：5 等分した各部分
- ✅ `path_parts_at_least_length(パス, 境界)` /
  `path_parts_at_most_length(パス, 境界)` /
  `path_parts_exactly_length(パス, 境界)`：
  境界以上・以下・ちょうどの長さの部分
- ✅ `count_path_parts_exactly_length(パス, 境界)`：
  ちょうどの長さの部分の件数
- ✅ `adjacent_path_part_length_sums(パス)`：
  隣り合う部分の長さの和
- ✅ `list_files_at_most_size(フォルダ, 境界)` /
  `count_files_at_most_size(フォルダ, 境界)`：
  指定の大きさ以下の直下ファイルの一覧と件数
- ✅ `list_files_exactly_size(フォルダ, 境界)` /
  `count_files_exactly_size(フォルダ, 境界)`：
  ちょうどの大きさの直下ファイルの一覧と件数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 166: 整数と割合の拡充 13

- ✅ `is_nonadecagonal_number(整数)` /
  `is_icosagonal_number(整数)` /
  `is_powerful_number(整数)`：十九角数・二十角数・
  冪力数の判定
- ✅ `nonadecagonal_number(整数)` /
  `icosagonal_number(整数)` /
  `nonagonal_pyramidal_number(整数)` /
  `hofstadter_q_number(整数)` /
  `integer_partition_number(整数)`：数列の値
- ✅ `ratio_to_parts_per_quintillion(比)` /
  `parts_per_quintillion_to_ratio(値)` /
  `percent_to_parts_per_quintillion(割合)` /
  `parts_per_quintillion_to_percent(値)` /
  `fraction_to_parts_per_quintillion(分子, 分母)`：
  比・割合・分数と parts per quintillion の変換
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 167: 文字列の拡充 16

- ✅ `first_sixth_chars(文字列)` /
  `second_sixth_chars(文字列)` /
  `third_sixth_chars(文字列)` /
  `fourth_sixth_chars(文字列)` /
  `fifth_sixth_chars(文字列)` /
  `sixth_sixth_chars(文字列)`：
  6 等分の文字の抽出
- ✅ `words_exactly_length(文字列, 境界)` /
  `count_words_exactly_length(文字列, 境界)`：
  ちょうどの長さの単語とその件数
- ✅ `lines_exactly_length(文字列, 境界)` /
  `count_lines_exactly_length(文字列, 境界)`：
  ちょうどの長さの行とその件数
- ✅ `adjacent_word_length_sums(文字列)` /
  `adjacent_line_length_sums(文字列)` /
  `adjacent_line_length_differences(文字列)`：
  隣り合う単語・行の長さの和と行の長さの差
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 168: 日付と時刻の拡充 15

- ✅ `days_elapsed_in_decade(日付)` /
  `days_elapsed_in_century(日付)` /
  `days_elapsed_in_millennium(日付)`：
  年代・世紀・千年紀で過ぎた日数
- ✅ `months_elapsed_in_decade(日付)` /
  `months_elapsed_in_century(日付)` /
  `months_elapsed_in_millennium(日付)`：
  年代・世紀・千年紀で過ぎた月数
- ✅ `months_remaining_in_decade(日付)` /
  `months_remaining_in_century(日付)` /
  `months_remaining_in_millennium(日付)`：
  年代・世紀・千年紀の残り月数
- ✅ `common_years_in_decade(日付)` /
  `common_years_in_century(日付)` /
  `common_years_in_millennium(日付)`：
  年代・世紀・千年紀の平年の数
- ✅ `first_leap_year_in_decade(日付)` /
  `first_leap_year_in_century(日付)` /
  `first_leap_year_in_millennium(日付)`：
  年代・世紀・千年紀の最初のうるう年
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📁 Phase 169: ファイルとパスの拡充 16

- ✅ `first_sixth_path_parts(パス)` /
  `second_sixth_path_parts(パス)` /
  `third_sixth_path_parts(パス)` /
  `fourth_sixth_path_parts(パス)` /
  `fifth_sixth_path_parts(パス)` /
  `sixth_sixth_path_parts(パス)`：6 等分した各部分
- ✅ `path_parts_not_exactly_length(パス, 境界)` /
  `count_path_parts_not_exactly_length(パス, 境界)`：
  ちょうどでない長さの部分とその件数
- ✅ `shortest_path_part_length(パス)` /
  `longest_path_part_length(パス)`：
  最短・最長の部分の長さ
- ✅ `adjacent_path_part_length_products(パス)`：
  隣り合う部分の長さの積
- ✅ `list_files_not_exactly_size(フォルダ, 境界)` /
  `count_files_not_exactly_size(フォルダ, 境界)`：
  ちょうどでない大きさの直下ファイルの一覧と件数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔢 Phase 170: 整数と割合の拡充 14

- ✅ `is_henicosagonal_number(整数)` /
  `is_docosagonal_number(整数)` /
  `is_kaprekar_number(整数)`：二十一角数・二十二角数・
  カプレカ数の判定
- ✅ `henicosagonal_number(整数)` /
  `docosagonal_number(整数)` /
  `decagonal_pyramidal_number(整数)` /
  `derangement_number(整数)` /
  `euler_up_down_number(整数)`：数列の値
- ✅ `ratio_to_parts_per_sextillion(比)` /
  `parts_per_sextillion_to_ratio(値)` /
  `percent_to_parts_per_sextillion(割合)` /
  `parts_per_sextillion_to_percent(値)` /
  `fraction_to_parts_per_sextillion(分子, 分母)`：
  比・割合・分数と parts per sextillion の変換
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 🔤 Phase 171: 文字列の拡充 17

- ✅ `first_seventh_chars(文字列)` /
  `second_seventh_chars(文字列)` /
  `third_seventh_chars(文字列)` /
  `fourth_seventh_chars(文字列)` /
  `fifth_seventh_chars(文字列)` /
  `sixth_seventh_chars(文字列)` /
  `seventh_seventh_chars(文字列)`：
  7 等分の文字の抽出
- ✅ `words_not_exactly_length(文字列, 境界)` /
  `count_words_not_exactly_length(文字列, 境界)`：
  ちょうどでない長さの単語とその件数
- ✅ `lines_not_exactly_length(文字列, 境界)` /
  `count_lines_not_exactly_length(文字列, 境界)`：
  ちょうどでない長さの行とその件数
- ✅ `adjacent_word_length_products(文字列)` /
  `adjacent_line_length_products(文字列)`：
  隣り合う単語・行の長さの積
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）

## 📅 Phase 172: 日付と時刻の拡充 16

- ✅ `months_in_decade(日付)` /
  `months_in_century(日付)` /
  `months_in_millennium(日付)`：
  年代・世紀・千年紀の月数
- ✅ `weeks_elapsed_in_decade(日付)` /
  `weeks_elapsed_in_century(日付)` /
  `weeks_elapsed_in_millennium(日付)`：
  年代・世紀・千年紀で過ぎた週数
- ✅ `weeks_remaining_in_decade(日付)` /
  `weeks_remaining_in_century(日付)` /
  `weeks_remaining_in_millennium(日付)`：
  年代・世紀・千年紀の残り週数
- ✅ `business_days_elapsed_in_decade(日付)` /
  `business_days_elapsed_in_century(日付)` /
  `business_days_elapsed_in_millennium(日付)`：
  年代・世紀・千年紀で過ぎた営業日
- ✅ `weekend_days_elapsed_in_decade(日付)` /
  `weekend_days_elapsed_in_century(日付)` /
  `weekend_days_elapsed_in_millennium(日付)`：
  年代・世紀・千年紀で過ぎた週末の日数
- ✅ 範囲外の指定や形の違う入力は行番号付きの日本語エラー
  （`try` / `rescue` で受け止められる）
