# 📜 変更履歴

更新履歴はこのファイルに記録します。

## [Unreleased]

## v2.70.0（2026-12-26）

### 追加

- 🧩 VS Code 拡張（`editors/vscode/`、拡張版 0.1.0）を追加。シンタックスハイライト、スニペット、補完、ホバー、`asl check` による診断、整形、ドキュメントシンボル。依存パッケージなし。VSIX 作成用 `scripts/package_vscode.py` も追加（#195）
- 🧭 言語サーバー `asl lsp` を標準ライブラリのみで追加。診断・補完・ホバー・整形・ドキュメントシンボルを標準入出力で受け渡す。Discord へは接続せず、秘密値も読み書きしない（#195）
- 🎨 整形コマンド `asl format` を追加。`--check` は確認だけ、`--write` はその場で書き換え、指定なしは整形結果を表示する（#195）
- 📦 PyPI / VS Code マーケットプレイスへ公開できる形を整備。パッケージメタデータ（キーワード・URL）、sdist 同梱文書、公開手順書 `PUBLISHING.md`。実際の公開はアカウントと認証が要るため未実施（#195）
- 🎮 公式サイトにプレイグラウンド（`site/playground.html`）を追加。基本構文とよく使う組み込みだけの抜粋版をブラウザの中で実行でき、送信はしない（#196）
- 🧪 サンプルを 3 件追加（`first_steps.asl`、`shopping_list.asl`、`tasting_safely.asl`、合計 179 件）。目的別の読み順を `examples/README.md` / `examples/README.ja.md` に整備（#197）
- 💡 「もしかして」候補を拡充。大文字小文字と下線の有無だけの違い、前方一致、編集距離 2 以内も候補にし、辞書のキー不足とキーワードの打ち間違い（`sya` → `say`）にも候補を添える（#198）
- 📖 英語 README を拡充。プレイグラウンド、導入手順、エディタ支援、サンプルの読み順、エラーと候補、構文の見取り図を追加（#199）

- 🌌 公式サイトを公開（https://aurorasauce.vercel.app 、`site/` 配下、オーロラとソースをイメージしたデザイン）。README（英日）からリンクした（#179、#184）
- 🌌 公式サイトを開発言語の公式サイトとして見直し、冒頭の基本情報とコード例、構文の見取り図、エラー表示の実例、コマンド一覧、よくあるつまずき、更新履歴、OGP・canonicalを追加。版数表記を v2.69.0 へ是正（#182）
- 📱 公式サイトのスマートフォン表示を改善。ナビゲーションを横スクロールできる形にし、表とコード例が画面外へはみ出さないよう折り返しと余白を調整（#191）
- 🌌 公式サイトのモーションとアニメーションを作り込み。オーロラの帯のゆらめきと色の移ろい、星の瞬き、ソースのとろみとしずくの揺れ、見出し下線とタグラインのオーロラ色の流れ、カード・ボタンのホバー、スクロールで節が浮かび上がる動き、テーマ切替のクロスフェード、コード例のコピーボタンを追加。`prefers-reduced-motion` では動きを止める（#193）

### 修正

- 🔍 コード全体監査（#181）で見つけた抜け穴と不具合を修正。巨大な整数を日付・乱数系組み込みへ渡したときや 4300 桁を超える整数を表示したときのトレースバック露出を、行番号付き日本語エラー（`try` / `rescue` で受け止め可能）にした。添字代入の右辺の副作用でリストが縮んだ場合も日本語エラーになる。書き込み系組み込み（`write_file` など）の戻り値で内容中のバックスラッシュが書き換わる問題、POSIX でバックスラッシュを含むファイル名が壊れる問題、BOM 付きデータファイルの読み込み、フォルダへのリンクをファイルとして扱う組み込み（`file_size` / `copy_file` など）、`copy_file` の全読み込みと途中失敗時の残骸、`rename_file` の上書き競合、`make_folder` の競合、`import "/"` などの不正パスでのトレースバック、import 失敗時に途中まで定義された変数・レシピが残って再試行できない問題、ハードリンク経由の二重取り込み、本体レシピのエラーに import 先ファイル名が付く問題を直した
- ⌨️ CLI のエラー表示の切り分けを修正。実行中の入出力エラーや `ask` の入力文字コード違い、出力先パイプの切断を「ファイルを開けません」と誤って報告しないようにした。対話モードでは未完成入力のまま EOF になった場合に黙って捨てず知らせるようにし、`else` を次の行に書けるようにした（else の無い `if` は空行で確定）。`:help` に載っていなかった組み込み命令 37 件を追加し、全組み込みが載ることをテストで固定した
- 🔤 字句・構文まわりの診断を修正。閉じられていない文字列は開いた行を指すようにし、U+2028 / U+2029 / U+0085 を行区切りとして扱うようにした。添字代入の範囲外エラーは括弧の行を指す。再宣言・未定義変数への代入は右辺を評価する前に弾き、`ask` の入力を無駄に消費しない。平坦な式（`1 + 1 + 1 + ...`）は項数が多くても「入れ子が深すぎます」にならず計算できる
- 🎲 巨大な面数の `roll_dice` が止まらなくなる問題、1000 年未満の日時が読み戻せない形で出る問題、`type_of` が `None` を辞書と答える問題、サンプル `examples/shelf.asl` が 2 回目の実行で失敗する問題、README.ja のサンプル索引に 18 件載っていない問題を修正
- 📦 依存関係と CI の抜け穴を修正。ロック検査（`scripts/check_lock.py`）のバージョン比較を PEP 440 に沿わせ（epoch・pre/post/dev・local・`~=`・`!=`・`==.*`・環境マーカー・行末コメント）、Windows で必要な `colorama` の固定漏れを追加。`scripts/verify.py` はロック検査と `pip check` を先に行い、ビルドはロック済み setuptools で行い、wheel / sdist に全モジュールと正確なバージョン・入口が入っていることを確かめる。`build.sh` / `build.bat` はロックどおりにインストールする。CI に週次実行と Python 3.14（Ubuntu）のジョブ、checkout の資格情報保持無効化を追加

### 変更

- 🌐 バージョンを `2.69.0` から `2.70.0` に更新（`asl --version` の表示も `asl 2.70.0` になる）

## v2.69.0（2026-12-25）

### 追加

- 📅 日付と時刻の拡充 16（Phase 172）：月数は `months_in_decade(日付)` / `months_in_century(日付)` / `months_in_millennium(日付)` で年代・世紀・千年紀の月数（120・1200・12000）、過ぎた週数は `weeks_elapsed_in_decade(日付)` / `weeks_elapsed_in_century(日付)` / `weeks_elapsed_in_millennium(日付)` で初めから過ぎた週数（過ぎた日数を 7 で割った商で、初めの日は 0、2026-12-23 なら 364・1407・1407）、残り週数は `weeks_remaining_in_decade(日付)` / `weeks_remaining_in_century(日付)` / `weeks_remaining_in_millennium(日付)` で終わりまでの残り週数（残り日数を 7 で割った商で、終わりの日は 0、その日自身は数えず 157・3810・50769）、過ぎた営業日は `business_days_elapsed_in_decade(日付)` / `business_days_elapsed_in_century(日付)` / `business_days_elapsed_in_millennium(日付)` で初めの日からその日の前日までの営業日（土日を除く日で、初めの日は 0、1820・7037・7037）、過ぎた週末の日数は `weekend_days_elapsed_in_decade(日付)` / `weekend_days_elapsed_in_century(日付)` / `weekend_days_elapsed_in_millennium(日付)` で初めの日からその日の前日までの週末の日数（土日で、初めの日は 0、728・2816・2816）が求められます。年代は西暦の末尾が 0 の年から 9 の年まで、世紀は末尾が 00 の年から 99 の年まで、千年紀は末尾が 000 の年から 999 の年までで、時刻と祝日は見ません。始まりが 0 年になる年も月数は同じ流儀で数えますが、それ以外は期間の日付が表せないため範囲外です。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#178）
- 🧪 サンプル `examples/period_weeks.asl` を追加

### 変更

- 📅 バージョンを `2.68.0` から `2.69.0` に更新（`asl --version` の表示も `asl 2.69.0` になる）

## v2.68.0（2026-12-25）

### 追加

- 🔤 文字列の拡充 17（Phase 171）：抽出は `first_seventh_chars(文字列)` / `second_seventh_chars(文字列)` / `third_seventh_chars(文字列)` / `fourth_seventh_chars(文字列)` / `fifth_seventh_chars(文字列)` / `sixth_seventh_chars(文字列)` / `seventh_seventh_chars(文字列)` で 7 等分した各部分の文字が取り出せます（大きさの差は 1 文字までで、余りは先の部分から順に 1 文字ずつ多くする。6 文字以下では後の部分が空の文字列になる）。単語は `words_not_exactly_length(文字列, 境界)` でちょうどでない長さの単語、`count_words_not_exactly_length(文字列, 境界)` でその件数が分かります。行は `lines_not_exactly_length(文字列, 境界)` でちょうどでない長さの行、`count_lines_not_exactly_length(文字列, 境界)` でその件数が分かります（どちらも元の順で、境界は 0 以上）。隣り合う長さは `adjacent_word_length_products(文字列)` / `adjacent_line_length_products(文字列)` で単語・行の長さの積が得られます（対象が 1 個以下なら空のリスト）。単語と行の分け方は `split_words` / `split_lines` と同じで、元の文字列は変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#177）
- 🧪 サンプル `examples/seventhing.asl` を追加

### 変更

- 🔤 バージョンを `2.67.0` から `2.68.0` に更新（`asl --version` の表示も `asl 2.68.0` になる）

## v2.67.0（2026-12-25）

### 追加

- 🔢 整数と割合の拡充 14（Phase 170）：判定は `is_henicosagonal_number(整数)` で二十一角数か（0 と 1 も `true`、負の数は `false`）、`is_docosagonal_number(整数)` で二十二角数か（0 と 1 も `true`、負の数は `false`）、`is_kaprekar_number(整数)` でカプレカ数か（2 乗を途中で分けて足すと元の数に戻る数。1、9、45、55、99、297 は `true`、10、46、0 以下は `false`。右側が 0 の分け方は数えない）が分かります。数列は `henicosagonal_number(整数)` で二十一角数（0 番目は 0）、`docosagonal_number(整数)` で二十二角数（0 番目は 0）、`decagonal_pyramidal_number(整数)` で十角数を積み重ねた十角錐数（0 番目は 0）が求められます（いずれも 0 から 1000000 まで）。`derangement_number(整数)` で完全順列の数（0 番目は 1、1 番目は 0。0 から 10000 まで）、`euler_up_down_number(整数)` でオイラー上下数（0 番目は 1。0 から 1000 まで）が求められます。割合は `ratio_to_parts_per_sextillion(比)` / `parts_per_sextillion_to_ratio(値)` で比と parts per sextillion（10 垓分の 1 単位。比 0.00000000000000000125 は 1250）、`percent_to_parts_per_sextillion(割合)` / `parts_per_sextillion_to_percent(値)` で割合と parts per sextillion（0.000000000000000125% は 1250）を変換でき、`fraction_to_parts_per_sextillion(分子, 分母)` で分数を parts per sextillion へ直せます（1/800000000000000000 は 1250。分母に 0 は渡せない）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#176）
- 🧪 サンプル `examples/permuting.asl` を追加
- 📦 依存関係の安定化（#174）。開発・ビルド依存（直接・間接、pip / setuptools 含む）を `requirements.lock.txt` に完全固定し、CI はロックと `pyproject.toml` の一致検査（`scripts/check_lock.py`）を通してからロックどおりにインストールする形にした。Dependabot を追加し、週次で minor/patch を生態系ごとにグループ化・major は個別 PR とした。更新・戻し手順を CONTRIBUTING（英日）に明記。実行時依存ゼロとバージョン表記は不変

### 変更

- 🔢 バージョンを `2.66.0` から `2.67.0` に更新（`asl --version` の表示も `asl 2.67.0` になる）
- 📖 README を英日二本立てにした（`README.md` 英語・`README.ja.md` 日本語、冒頭に言語切替リンク）。CONTRIBUTING / SECURITY も英日二本立てにし、陳腐化した版数表記を README から外した（版数は `pyproject.toml` と本ファイルが正本）

### 修正

- ⌨️ ロック一致検査（`scripts/check_lock.py`）の標準入出力を UTF-8 にそろえ、Windows（cp1252 など）でも絵文字や日本語の成功・失敗メッセージで落ちないようにした（#175）
- ⚙️ CI の macOS ジョブを失敗扱いにしないようにした（ランナー容量不足で割り当てられずキャンセル判定になり、Ubuntu / Windows が成功してもワークフロー全体が失敗扱いになっていたため。macOS での検証自体は残す）。あわせて、連続 push では古い macOS ジョブだけをキャンセルしてランナー待ちを積み上げないようにした（Ubuntu / Windows は途中コミットも検証する）
- 📈 統計まわりの小数の合計を `math.fsum` で求めるようにし、Python 3.11 と 3.12 以降で末尾の桁がずれないようにした（組み込みの `sum` は 3.12 から補償付き加算のため。整数だけの合計は整数のまま）。これにより Python 3.11 の CI でサンプル `examples/grading.asl` / `examples/assessing.asl` のゴールデンテストなどが失敗していた問題を解消
- 📈 `sum` / `average` 本体、辞書の `sum_values` / `average_values` / `normalize_values` / `variance_values`（標準偏差含む）、Maxwell 分布の二乗和も同じく `math.fsum` 経由に統一し、版による末尾の桁ずれをなくした（整数だけの合計は整数のまま、無限大・NaN を含む合計は従来どおり、float 化できない巨大な整数との混合は日本語エラー）。回帰テストを追加
- ✂️ BOM 付きソース（Windows のメモ帳などが付ける UTF-8 BOM）でも実行・取り込みできるようにした
- ⌨️ Windows コンソール（cp932 など）でも絵文字や日本語の出力で落ちないよう、起動時に標準入出力を UTF-8 にそろえるようにした
- ⚙️ CI を Windows / macOS（Python 3.12）でも実行するようにし、main への連続 push で途中コミットの CI がキャンセルされないようにした（キャンセルは PR のみ）。pip キャッシュの対象も指定した
- ⚙️ 依存関係監査の対象を実行環境全体（開発依存を含む）に広げ、CI では監査自体が走らなかった場合も失敗にするようにした（実行時依存ゼロのため、従来は素通りしていた）
- 📦 開発依存・ビルド依存に上限を付け、setuptools の下限を SPDX 表記（PEP 639）に必要な 77 以上（既知の脆弱性 PYSEC-2026-3447 の修正版 83 以上）へ是正。分類子に Python 3.12 / 3.13 を追加。CI では監査対象の pip / setuptools も更新してから監査する
- 🧪 サンプルのゴールデンテストで小数の末尾の桁を有効数字 12 桁にそろえて比べるようにした（OS の数学ライブラリの最終桁の差で macOS だけ落ちていたため。整数と文字列は厳密なまま）。検証スクリプト自体の標準入出力も UTF-8 にそろえ、失敗時は理由の末尾を CI 注釈に出すようにした
- 📁 パスの文字列は OS によらず「/」区切りで返すようにし、「/」始まりも絶対パスとして扱うようにした（入力は「/」でも「\\」でも読める。ファイルの中身はそのまま）。ディレクトリへの読み書き・取り込みのエラー表示が Windows でも「ディレクトリです」になるようにし、取り込みエラーの場所表示で Windows パスの「\\U」などを正規表現のエスケープと誤読して落ちる不具合を直した
- 📦 Build 確認を強化し、バージョンと一致する wheel / sdist の有無と中身（パッケージ、エントリポイント、sdist のサンプル）まで見るようにした。sdist にサンプル（examples/*.asl）を含めるようにした

## v2.66.0（2026-12-25）

### 追加

- 📁 ファイルとパスの拡充 16（Phase 169）：抽出は `first_sixth_path_parts(パス)` / `second_sixth_path_parts(パス)` / `third_sixth_path_parts(パス)` / `fourth_sixth_path_parts(パス)` / `fifth_sixth_path_parts(パス)` / `sixth_sixth_path_parts(パス)` で 6 等分した各部分が取り出せます（大きさの差は 1 個までで、余りは先の部分から順に 1 個ずつ多くする。部分が 5 個以下では後の部分が空のリストになる）。部分は `path_parts_not_exactly_length(パス, 境界)` で長さがちょうどでない部分が元の順のリストで得られ、件数は `count_path_parts_not_exactly_length(パス, 境界)` で分かります。最短・最長は `shortest_path_part_length(パス)` / `longest_path_part_length(パス)` で部分の長さが分かります（部分が無いときは 0）。隣り合う部分の長さは `adjacent_path_part_length_products(パス)` で積が得られます（部分が 1 個以下なら空のリスト）。ファイルは `list_files_not_exactly_size(フォルダ, 境界)` / `count_files_not_exactly_size(フォルダ, 境界)` でちょうどでない大きさの直下ファイルの一覧と件数が分かります（隠しファイルも含み、リンクと入れ子は数えない）。実在は確かめず「.」や「..」を整理してから部分に分け、絶対パスはルートを除いて分け、境界は 0 以上です。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#173）
- 🧪 サンプル `examples/roving.asl` を追加

### 変更

- 📁 バージョンを `2.65.0` から `2.66.0` に更新（`asl --version` の表示も `asl 2.66.0` になる）

## v2.65.0（2026-12-25）

### 追加

- 📅 日付と時刻の拡充 15（Phase 168）：過ぎた日数は `days_elapsed_in_decade(日付)` / `days_elapsed_in_century(日付)` / `days_elapsed_in_millennium(日付)` で年代・世紀・千年紀の初めから過ぎた日数（初めの日は 0、2026-12-23 なら 2548・9853・9853）、過ぎた月数は `months_elapsed_in_decade(日付)` / `months_elapsed_in_century(日付)` / `months_elapsed_in_millennium(日付)` で初めから過ぎた月数（初めの月は 0、その月自身は数えず 83・323・323）、残り月数は `months_remaining_in_decade(日付)` / `months_remaining_in_century(日付)` / `months_remaining_in_millennium(日付)` で終わりまでの残り月数（終わりの月は 0、その月自身は数えず 36・876・11676）、平年の数は `common_years_in_decade(日付)` / `common_years_in_century(日付)` / `common_years_in_millennium(日付)` でうるう年ではない年の数（2026 年なら 7・75・757）、最初のうるう年は `first_leap_year_in_decade(日付)` / `first_leap_year_in_century(日付)` / `first_leap_year_in_millennium(日付)` で期間の最初のうるう年（2026 年なら 2020 年・2000 年・2000 年）が求められます。年代は西暦の末尾が 0 の年から 9 の年まで、世紀は末尾が 00 の年から 99 の年まで、千年紀は末尾が 000 の年から 999 の年までで、時刻は見ません。始まりが 0 年になる年も月数は同じ流儀で数えますが、日数・平年の数・最初のうるう年は期間の日付が表せないため範囲外です。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#172）
- 🧪 サンプル `examples/period_progress.asl` を追加

### 変更

- 📅 バージョンを `2.64.0` から `2.65.0` に更新（`asl --version` の表示も `asl 2.65.0` になる）

## v2.64.0（2026-12-25）

### 追加

- 🔤 文字列の拡充 16（Phase 167）：抽出は `first_sixth_chars(文字列)` / `second_sixth_chars(文字列)` / `third_sixth_chars(文字列)` / `fourth_sixth_chars(文字列)` / `fifth_sixth_chars(文字列)` / `sixth_sixth_chars(文字列)` で 6 等分した各部分の文字が取り出せます（大きさの差は 1 文字までで、余りは先の部分から順に 1 文字ずつ多くする。5 文字以下では後の部分が空の文字列になる）。単語は `words_exactly_length(文字列, 境界)` でちょうどの長さの単語、`count_words_exactly_length(文字列, 境界)` でその件数が分かります。行は `lines_exactly_length(文字列, 境界)` でちょうどの長さの行、`count_lines_exactly_length(文字列, 境界)` でその件数が分かります（どちらも元の順で、境界は 0 以上）。隣り合う長さは `adjacent_word_length_sums(文字列)` / `adjacent_line_length_sums(文字列)` で単語・行の長さの和、`adjacent_line_length_differences(文字列)` で行の長さの差の絶対値が得られます（対象が 1 個以下なら空のリスト）。単語と行の分け方は `split_words` / `split_lines` と同じで、元の文字列は変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#171）
- 🧪 サンプル `examples/sixthing.asl` を追加

### 変更

- 🔤 バージョンを `2.63.0` から `2.64.0` に更新（`asl --version` の表示も `asl 2.64.0` になる）

## v2.63.0（2026-12-25）

### 追加

- 🔢 整数と割合の拡充 13（Phase 166）：判定は `is_nonadecagonal_number(整数)` で十九角数か（0 と 1 も `true`、負の数は `false`）、`is_icosagonal_number(整数)` で二十角数か（0 と 1 も `true`、負の数は `false`）、`is_powerful_number(整数)` で冪力数か（素因数分解に現れる素数がすべて 2 乗以上で含まれる数。1、4、8、9、36 は `true`、2、6、12、0 以下は `false`。1000000000000 以下）が分かります。数列は `nonadecagonal_number(整数)` で十九角数（0 番目は 0）、`icosagonal_number(整数)` で二十角数（0 番目は 0）、`nonagonal_pyramidal_number(整数)` で九角数を積み重ねた九角錐数（0 番目は 0）が求められます（いずれも 0 から 1000000 まで）。`hofstadter_q_number(整数)` で Q(n) = Q(n - Q(n-1)) + Q(n - Q(n-2)) と進むホフスタッター Q 数列（0 番目は 0、1 番目と 2 番目は 1）、`integer_partition_number(整数)` で整数を順序を区別せずに分ける分け方の数（0 の分け方は 1 通り）が求められます（いずれも 0 から 10000 まで）。割合は `ratio_to_parts_per_quintillion(比)` / `parts_per_quintillion_to_ratio(値)` で比と parts per quintillion（100 京分の 1 単位。比 0.00000000000000125 は 1250）、`percent_to_parts_per_quintillion(割合)` / `parts_per_quintillion_to_percent(値)` で割合と parts per quintillion（0.000000000000125% は 1250）を変換でき、`fraction_to_parts_per_quintillion(分子, 分母)` で分数を parts per quintillion へ直せます（1/800000000000000 は 1250。分母に 0 は渡せない）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#170）
- 🧪 サンプル `examples/parting.asl` を追加
- 🔍 似たプロジェクト（Chef、Cooklang、なでしこ、プロデル、ドリトル、Hedy、Inform 7、Lox）を参考に、実行せずに構文だけを確かめる `asl check ファイル...` を追加した。複数ファイルをまとめて確認し、失敗したファイルをすべて報告して終了コード 1 で終わる。プログラムは実行しないため、出力やファイル書き込みなどの副作用は起こらない（#166）
- 💡 未定義の変数・レシピのエラーへ、定義済みの近い名前を「もしかして」候補として添えるようにした。組み込み名の打ち間違いも対象で、候補がないときは従来の文面のまま（#167）
- 📖 参考にしたプロジェクトと比較の記録を `SIMILAR_PROJECTS.md` にまとめた。チュートリアルとサンプル索引は #168、フォーマッタ・リンタ・LSP・プレイグラウンドの検討は #169 へ分けた

### 変更

- 🔢 バージョンを `2.62.0` から `2.63.0` に更新（`asl --version` の表示も `asl 2.63.0` になる）

## v2.62.0（2026-12-25）

### 追加

- 📁 ファイルとパスの拡充 15（Phase 165）：抽出は `first_fifth_path_parts(パス)` / `second_fifth_path_parts(パス)` / `third_fifth_path_parts(パス)` / `fourth_fifth_path_parts(パス)` / `fifth_fifth_path_parts(パス)` で 5 等分した各部分が取り出せます（大きさの差は 1 個までで、余りは先の部分から順に 1 個ずつ多くする。部分が 4 個以下では後の部分が空のリストになる）。部分は `path_parts_at_least_length(パス, 境界)` / `path_parts_at_most_length(パス, 境界)` / `path_parts_exactly_length(パス, 境界)` で長さが境界以上・以下・ちょうどの部分が元の順のリストで得られ（境界そのものも含める）、件数は `count_path_parts_exactly_length(パス, 境界)` で長さがちょうどの部分の件数が分かります。隣り合う部分の長さは `adjacent_path_part_length_sums(パス)` で和が得られます（部分が 1 個以下なら空のリスト）。ファイルは `list_files_at_most_size(フォルダ, 境界)` / `count_files_at_most_size(フォルダ, 境界)` で指定の大きさ以下の直下ファイルの一覧と件数、`list_files_exactly_size(フォルダ, 境界)` / `count_files_exactly_size(フォルダ, 境界)` でちょうどの大きさの直下ファイルの一覧と件数が分かります（隠しファイルも含み、リンクと入れ子は数えない。境界そのものの大きさも数える）。実在は確かめず「.」や「..」を整理してから部分に分け、絶対パスはルートを除いて分け、境界は 0 以上です。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#165）
- 🧪 サンプル `examples/wandering.asl` を追加

### 変更

- 📁 バージョンを `2.61.0` から `2.62.0` に更新（`asl --version` の表示も `asl 2.62.0` になる）

## v2.61.0（2026-12-25）

### 追加

- 📅 日付と時刻の拡充 14（Phase 164）：終わる年は `decade_end_year(日付)` / `century_end_year(日付)` / `millennium_end_year(日付)` で年代・世紀・千年紀の終わる年が得られます（2026 年なら 2029 年・2099 年・2999 年）。何年目かは `year_in_decade(日付)` / `year_in_century(日付)` / `year_in_millennium(日付)` で分かります（始まる年が 1 年目で、2026 年なら 7 年目・27 年目・27 年目）。年数は `years_elapsed_in_decade(日付)` / `years_elapsed_in_century(日付)` / `years_elapsed_in_millennium(日付)` で過ぎた年数（始まる年は 0）、`years_remaining_in_decade(日付)` / `years_remaining_in_century(日付)` / `years_remaining_in_millennium(日付)` で残り年数（終わる年は 0）が求められます。うるう年は `leap_years_in_decade(日付)` / `leap_years_in_century(日付)` / `leap_years_in_millennium(日付)` で期間内のうるう年の数が分かります（2026 年なら 3・25・243）。年代は西暦の末尾が 0 の年から 9 の年まで、世紀は末尾が 00 の年から 99 の年まで、千年紀は末尾が 000 の年から 999 の年までで、時刻は見ません。始まりが 0 年になる年も始まる年と同じ流儀で数えますが、うるう年の数は期間の日付が表せないため範囲外です。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#164）
- 🧪 サンプル `examples/period_years.asl` を追加

### 変更

- 📅 バージョンを `2.60.0` から `2.61.0` に更新（`asl --version` の表示も `asl 2.61.0` になる）

## v2.60.0（2026-12-25）

### 追加

- 🔤 文字列の拡充 15（Phase 163）：抽出は `first_fifth_chars(文字列)` / `second_fifth_chars(文字列)` / `third_fifth_chars(文字列)` / `fourth_fifth_chars(文字列)` / `fifth_fifth_chars(文字列)` で 5 等分した各部分の文字が取り出せます（大きさの差は 1 文字までで、余りは先の部分から順に 1 文字ずつ多くする。4 文字以下では後の部分が空の文字列になる）。件数は `count_lines_at_least_length(文字列, 境界)` / `count_lines_at_most_length(文字列, 境界)` で長さが境界以上・以下の行の件数が分かります（境界そのものも数える）。行は `lines_longer_than(文字列, 境界)` / `lines_shorter_than(文字列, 境界)` で境界より長い・短い行が元の順のリストで得られます（境界そのものは含めない）。隣り合う行の長さは `adjacent_line_length_maxima(文字列)` / `adjacent_line_length_minima(文字列)` で大きい方・小さい方、`adjacent_line_length_averages(文字列)` で平均が得られます（行が 1 行以下なら空のリスト。平均の合計は `math.fsum` 経由）。文字は `chars_at_or_above(文字列, 境界)` / `chars_at_or_below(文字列, 境界)` で境界そのものを含む上・下の文字コードの文字が元の順で得られます（境界は 1 文字で、大文字小文字は区別する）。行の分け方は `split_lines` と同じで、境界は 0 以上、元の文字列は変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#163）
- 🧪 サンプル `examples/fifthing.asl` を追加

### 変更

- 🔤 バージョンを `2.59.0` から `2.60.0` に更新（`asl --version` の表示も `asl 2.60.0` になる）

## v2.59.0（2026-12-25）

### 追加

- 🔢 整数と割合の拡充 12（Phase 162）：判定は `is_heptadecagonal_number(整数)` で十七角数か（0 と 1 も `true`、負の数は `false`）、`is_octadecagonal_number(整数)` で十八角数か（0 と 1 も `true`、負の数は `false`）、`is_composite_number(整数)` で 1 より大きく素数ではない合成数か（4、9、91 は `true`、2、7、1、0 以下は `false`）が分かります。数列は `heptadecagonal_number(整数)` で十七角数（0 番目は 0）、`octadecagonal_number(整数)` で十八角数（0 番目は 0）、`octagonal_pyramidal_number(整数)` で八角数を積み重ねた八角錐数（0 番目は 0）が求められます（いずれも 0 から 1000000 まで）。`narayana_number(整数)` で前の値と 3 つ前の値を足して進むナラヤナ数（0 番目から 2 番目まで 1）、`recaman_number(整数)` で引いても正で未出なら引き、そうでなければ足して進むレカマン数（0 番目は 0）が求められます（いずれも 0 から 10000 まで）。割合は `ratio_to_parts_per_quadrillion(比)` / `parts_per_quadrillion_to_ratio(ppq)` で比と ppq（1 京分の 1 単位。比 0.000000000000125 は 125 ppq）、`percent_to_parts_per_quadrillion(割合)` / `parts_per_quadrillion_to_percent(ppq)` で割合と ppq（0.0000000000125% は 125 ppq）を変換でき、`fraction_to_parts_per_quadrillion(分子, 分母)` で分数を ppq へ直せます（1/8000000000000 は 125 ppq。分母に 0 は渡せない）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#162）
- 🧪 サンプル `examples/hopping.asl` を追加

### 変更

- 🔢 バージョンを `2.58.0` から `2.59.0` に更新（`asl --version` の表示も `asl 2.59.0` になる）

## v2.58.0（2026-12-25）

### 追加

- 📁 ファイルとパスの拡充 14（Phase 161）：抽出は `first_quarter_path_parts(パス)` / `second_quarter_path_parts(パス)` / `third_quarter_path_parts(パス)` / `fourth_quarter_path_parts(パス)` で 4 等分した各部分（大きさの差は 1 個までで、余りは先の部分から順に 1 個ずつ多くする。3 個以下では後の部分が空のリストになる）が得られます。件数は `count_path_parts_at_least_length(パス, 境界)` / `count_path_parts_at_most_length(パス, 境界)` で境界以上・以下の長さの部分の件数が分かります（境界そのものも数える）。部分は `path_parts_longer_than(パス, 境界)` / `path_parts_shorter_than(パス, 境界)` で境界より長い・短い部分が元の順のリストで得られます（境界そのものは含めない）。隣り合う部分の長さは `adjacent_path_part_length_maxima(パス)` / `adjacent_path_part_length_minima(パス)` で大きい方・小さい方、`adjacent_path_part_length_averages(パス)` で平均が得られます（部分が 1 個以下なら空のリスト。平均の合計は `math.fsum` 経由）。集計は `list_files_at_least_size(フォルダ, 境界)` / `count_files_at_least_size(フォルダ, 境界)` で直下の通常ファイルのうち大きさが境界以上（境界そのものも含む）のものの名前の一覧と件数が分かります（境界は 0 以上。隠しファイルも含み、リンクと入れ子は数えない）。実在は確かめず `.` や `..` を整理してから部分に分け、絶対パスはルートを除いて分けます。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#161）
- 🧪 サンプル `examples/roaming.asl` を追加

### 変更

- 📁 バージョンを `2.57.0` から `2.58.0` に更新（`asl --version` の表示も `asl 2.58.0` になる）

## v2.57.0（2026-12-25）

### 追加

- 📅 日付と時刻の拡充 13（Phase 160）：判定は `is_first_day_of_millennium(日付)` / `is_last_day_of_millennium(日付)` で千年紀の初めと終わりか、`is_same_millennium(日付, 日付)` で同じ千年紀かが分かります。千年紀は `start_of_millennium(日付)` / `end_of_millennium(日付)` で初めと終わり、`days_in_millennium(日付)` / `days_remaining_in_millennium(日付)` で日数と残り日数、`business_days_in_millennium(日付)` / `weekend_days_in_millennium(日付)` で営業日と週末の日数、`weekday_count_in_millennium(日付, 曜日番号)` で曜日の数が求められます。始まる年は `decade_start_year(日付)` / `century_start_year(日付)` / `millennium_start_year(日付)` で年代・世紀・千年紀の区切りの年が得られます（2026 年なら 2020 年・2000 年・2000 年。始まりが 0 年になる年は 0）。千年紀は西暦の末尾が 000 の年から 999 の年まで（2026 年なら 2000〜2999 年）で、日時入力は時刻を保ち、判定と集計は時刻を見ません。営業日は土日を除く日数、週末は土日の日数で、祝日は見ません。残り日数はその日自身を数えず、終わりの日は 0 です。1〜999 年の千年紀は 0 年から始まるため範囲外です。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#160）
- 🧪 サンプル `examples/epochs.asl` を追加

### 変更

- 📅 バージョンを `2.56.0` から `2.57.0` に更新（`asl --version` の表示も `asl 2.57.0` になる）

## v2.56.0（2026-12-25）

### 追加

- 🔤 文字列の拡充 14（Phase 159）：抽出は `first_quarter_chars(文字列)` / `second_quarter_chars(文字列)` / `third_quarter_chars(文字列)` / `fourth_quarter_chars(文字列)` で 4 等分した各部分の文字が取り出せます（大きさの差は 1 文字までで、余りは先の部分から順に 1 文字ずつ多くする。3 文字以下では後の部分が空の文字列になる）。件数は `count_words_at_least_length(文字列, 境界)` / `count_words_at_most_length(文字列, 境界)` で長さが境界以上・以下の単語の件数が分かります（境界そのものも数える）。単語は `words_longer_than(文字列, 境界)` / `words_shorter_than(文字列, 境界)` で境界より長い・短い単語が元の順のリストで得られます（境界そのものは含めない）。隣り合う単語の長さは `adjacent_word_length_maxima(文字列)` / `adjacent_word_length_minima(文字列)` で大きい方・小さい方、`adjacent_word_length_averages(文字列)` で平均が得られます（単語が 1 個以下なら空のリスト。平均の合計は `math.fsum` 経由）。文字は `chars_above(文字列, 境界)` / `chars_below(文字列, 境界)` で境界より上・下の文字コードの文字が元の順で得られます（境界は 1 文字で、境界そのものは含めない。大文字小文字は区別する）。単語の分け方は `split_words` と同じで、境界は 0 以上、元の文字列は変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#159）
- 🧪 サンプル `examples/wordsmithing.asl` を追加

### 変更

- 🔤 バージョンを `2.55.0` から `2.56.0` に更新（`asl --version` の表示も `asl 2.56.0` になる）

## v2.55.0（2026-12-25）

### 追加

- 📖 辞書の拡充 13（Phase 158）：抽出は `first_quarter_entries(dict)` / `second_quarter_entries(dict)` / `third_quarter_entries(dict)` / `fourth_quarter_entries(dict)` で 4 等分した各部分の組が取り出せます（大きさの差は 1 組までで、余りは先の部分から順に 1 組ずつ多くする）。件数は `count_values_at_least(dict, 境界)` / `count_values_at_most(dict, 境界)` で境界以上・以下の値の件数が分かります（境界そのものも数える）。組と値は `entries_above_values(dict, 境界)` / `entries_below_values(dict, 境界)` で境界より上・下の値の組、`values_above_values(dict, 境界)` / `values_below_values(dict, 境界)` で境界より上・下の値が現れた順に得られます（境界そのものは含めない）。隣り合う値は `adjacent_value_maxima(dict)` / `adjacent_value_minima(dict)` で大きい方・小さい方、`adjacent_value_averages(dict)` で数値の平均が得られます（組が 1 組以下なら空のリスト。平均の合計は `math.fsum` 経由）。順番を比べるものは値が有限の数値だけか文字列だけの辞書が対象で、境界は値と同じ種類で書きます。元の辞書は変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#158）
- 🧪 サンプル `examples/assorting.asl` を追加

### 変更

- 📖 バージョンを `2.54.0` から `2.55.0` に更新（`asl --version` の表示も `asl 2.55.0` になる）

## v2.54.0（2026-12-25）

### 追加

- 🧺 リストの拡充 13（Phase 157）：抽出は `first_quarter(list)` / `second_quarter(list)` / `third_quarter(list)` / `fourth_quarter(list)` で 4 等分の各部分が取り出せます（大きさの差は 1 個までで、余りは先の部分から順に 1 個ずつ多くする）。件数は `count_at_least_value(list, 境界)` / `count_at_most_value(list, 境界)` で境界以上・以下の要素の件数が分かります（境界そのものも数える）。位置と要素は `indices_above(list, 境界)` / `indices_below(list, 境界)` で境界より上・下の要素の位置、`elements_above(list, 境界)` / `elements_below(list, 境界)` で境界より上・下の要素が現れた順に得られます（境界そのものは含めない）。隣り合う要素は `adjacent_maxima(list)` / `adjacent_minima(list)` で大きい方・小さい方、`adjacent_averages(list)` で数値の平均が得られます（要素が 1 個以下なら空のリスト。平均の合計は `math.fsum` 経由）。順番を比べるものは数値だけか文字列だけのリストが対象で、境界は要素と同じ種類で書きます。元のリストは変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#157）
- 🧪 サンプル `examples/quartering.asl` を追加

### 変更

- 🧺 バージョンを `2.53.0` から `2.54.0` に更新（`asl --version` の表示も `asl 2.54.0` になる）

## v2.53.0（2026-12-25）

### 追加

- 🔢 整数と割合の拡充 11（Phase 156）：判定は `is_pentadecagonal_number(整数)` で十五角数か（0 と 1 も `true`、負の数は `false`）、`is_hexadecagonal_number(整数)` で十六角数か（0 と 1 も `true`、負の数は `false`）、`is_happy_number(整数)` で各桁の 2 乗の和を繰り返して 1 になるハッピー数か（1、7、10、19 は `true`、2、4 は `false`。0 以下は `false`）が分かります。数列は `pentadecagonal_number(整数)` で十五角数（0 番目は 0）、`hexadecagonal_number(整数)` で十六角数（0 番目は 0）、`heptagonal_pyramidal_number(整数)` で七角数を積み重ねた七角錐数（0 番目は 0）が求められます（いずれも 0 から 1000000 まで）。`perrin_number(整数)` で 2 つ前と 3 つ前の値を足して進むペラン数（0 番目は 3、1 番目は 0、2 番目は 2）、`motzkin_number(整数)` でモツキン数（0 番目も 1 番目も 1）が求められます（いずれも 0 から 10000 まで）。割合は `ratio_to_parts_per_trillion(比)` / `parts_per_trillion_to_ratio(ppt)` で比と ppt（1 兆分の 1 単位。比 0.000000000125 は 125 ppt）、`percent_to_parts_per_trillion(割合)` / `parts_per_trillion_to_percent(ppt)` で割合と ppt（0.0000000125% は 125 ppt）を変換でき、`fraction_to_parts_per_trillion(分子, 分母)` で分数を ppt へ直せます（1/8000000000 は 125 ppt。分母に 0 は渡せない）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#156）
- 🧪 サンプル `examples/piling.asl` を追加

### 変更

- 🔢 バージョンを `2.52.0` から `2.53.0` に更新（`asl --version` の表示も `asl 2.53.0` になる）

## v2.52.0（2026-12-25）

### 追加

- 🎲 乱数の拡充 12（Phase 155）：分布は `random_circular_uniform()` で円周上の向きを均一に選ぶ角度（0 以上 2π 未満のラジアン）、`random_beta_geometric(α, β)` で成功確率そのものをベータ分布で引き初めて成功するまでの失敗の回数（α・β は正）、`random_exponential_logarithmic(確率, 率)` で対数級数分布の個数だけ指数分布の値を足した合計（確率は 0 以上 1 未満、率は正）が得られます。世代と件数は `random_galton_watson(平均, 世代数)` で 1 個体から始め各個体が平均のポアソン分布で子を残したときの最終世代の個体数（平均は 0 から 100 まで、世代数は 0 から 1000 まで。絶滅したら 0）、`random_compound_poisson(平均, 金額の平均)` でポアソン分布の件数だけ指数分布の金額を足した合計（平均は 0 から 100 まで、金額の平均は正）が得られます。整数と 0 の多さは `random_rounded_normal(平均, 標準偏差)` で正規分布の値を最も近い整数へ丸めた値、`random_delaporte(ポアソン平均, 成功回数, 確率)` でポアソン分布の個数と成功までの失敗回数の合計、`random_zero_inflated_negative_binomial(0 の確率, 成功回数, 確率)` で0 の確率で 0、そうでなければ成功までの失敗回数が得られます（成功回数は 0 から 100000 まで、確率は 0 より大きい）。並び替えは `random_shuffle_blocks(list, 大きさ)` / `random_reverse_blocks(list, 大きさ)` / `random_rotate_blocks(list, 大きさ)` で大きさごとの塊の中だけを並び替え・半々の確率で逆転・回転させ（塊同士の順序は保ち、大きさは 1 以上）、`random_shuffle_triples(list)` で 3 つずつの組の中だけを並び替え、`random_knockout(list)` で勝ち抜きを繰り返して優勝した要素を選べます（空のリストはエラー）。元のリストは変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#155）
- 🧪 サンプル `examples/bracket.asl` を追加

### 変更

- 🎲 バージョンを `2.51.0` から `2.52.0` に更新（`asl --version` の表示も `asl 2.52.0` になる）

## v2.51.0（2026-12-25）

### 追加

- 📈 統計の拡充 12（Phase 154）：両端の扱いは `winsorized_standard_deviation(list, 割合)` で両端を残る端の値へ寄せた値の母集団の標準偏差、`trimmed_sample_variance(list, 割合)` / `trimmed_sample_standard_deviation(list, 割合)` で両端を取り除いた値の標本の分散・標準偏差、`winsorized_sample_variance(list, 割合)` / `winsorized_sample_standard_deviation(list, 割合)` で両端を寄せた値の標本の分散・標準偏差が分かります（割合は 0 以上 50 未満で、切り取る・寄せる個数は `trimmed_values` / `winsorized_values` と同じく切り捨て。標本の方は残りの個数 - 1 で割り、残りが 2 個未満ではエラー。割合が 0 なら `standard_deviation` / `sample_variance` と一致する）。外れ値に強い尺度と代表値は `normalized_median_absolute_deviation(list)` で中央絶対偏差に 1.4826 を掛けて標準偏差と同じ尺度にそろえた値、`shamos_scale_estimator(list)` で組同士の差の中央値に定数を掛けた値（2 個以上で、組が 1000000 組を超える場合はエラー）、`biweight_location(list)` で中央値から遠い値ほど重みを小さくした代表値、`biweight_midvariance(list)` で同じ重み付けによるばらつきが得られます（中央絶対偏差が 0 なら代表値は中央値、ばらつきは 0。一定の値だけなら尺度は 0）。割合の散らばりは `tsallis_entropy(list, 次数)` で次数に応じた散らばり（ビット。次数は 0 以上で 1 以外。1 つに集まれば 0）、`hill_number(list, 次数)` で次数に応じた有効な種類数（次数は 0 以上。0 は正の要素の個数、1 は `effective_number_of_species`、2 は `inverse_simpson_index` と一致する）、`inverse_simpson_index(list)` で割合の 2 乗の合計の逆数、`berger_parker_index(list)` で一番大きい割合が求められます（いずれも 0 以上の数値だけで合計は正。0 の要素は割合が 0 として数えない）。対象は数値だけの空でないリストで、元のリストは並び替わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#154）
- 🧪 サンプル `examples/robustness.asl` を追加

### 変更

- 📈 バージョンを `2.50.0` から `2.51.0` に更新（`asl --version` の表示も `asl 2.51.0` になる）

## v2.50.0（2026-12-25）

### 追加

- 🔐 エンコーディングとハッシュの拡充 11（Phase 153）：チェックサムは `checksum_elf(文字列)` / `checksum_ap(文字列)` / `checksum_js(文字列)` で ELF・AP・JS のチェックサム（32 ビットに収めた 0 以上の整数。空の文字列ではそれぞれの初期値。`checksum_matches` の種類にも `"elf"` / `"ap"` / `"js"` を追加）が求められます。変換は `uu_to_hex(文字列)` / `hex_to_uu(文字列)` で uuencode と 16 進数を文字列に戻さずに行き来できます。古典暗号は `encode_caesar(文字列, ずらす数)` / `decode_caesar(文字列, ずらす数)` で英字だけをずらし（ずらす数は 26 で割った余りで効き、負の数も受け付ける。数字・記号・日本語はそのまま）、`encode_atbash(文字列)` / `decode_atbash(文字列)` で英字を逆向きに対応させられます（符号化と復号は同じ操作。どちらも秘密を守る用途には使えない）。`encode_morse(文字列)` / `decode_morse(文字列)` / `is_valid_morse(文字列)` でモールス信号との往復と判定ができます（英字・数字・一部の記号だけ。文字の間は空白 1 つ、単語の間は ` / ` で区切り、大文字・小文字は区別しない。復号結果は小文字になり、符号化し直した形と一致しないものは受け付けない。空の文字列は空のまま）。`checksum_luhn(文字列)` で数字の並びの Luhn チェックができます（空白とハイフンは取り除いてから見る。数字が 2 つ未満や数字でない文字はエラー）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#153）
- 🧪 サンプル `examples/signaling.asl` を追加

### 変更

- 🔐 バージョンを `2.49.0` から `2.50.0` に更新（`asl --version` の表示も `asl 2.50.0` になる）

## v2.49.0（2026-12-25）

### 追加

- 🔎 正規表現の拡充 11（Phase 152）：抽出は `pattern_first_third_matches(文字列, パターン[, 指定])` / `pattern_middle_third_matches(文字列, パターン[, 指定])` / `pattern_last_third_matches(文字列, パターン[, 指定])` で一致を 3 等分した前・真ん中・後ろの件（大きさの差は 1 件までで、余りは先の部分から順に 1 件ずつ多くする。2 件以下では後の部分が空のリストになる）が得られます。変換は `pattern_drop_shortest_matches(文字列, パターン, 個数[, 指定])` / `pattern_drop_longest_matches(文字列, パターン, 個数[, 指定])` で短い・長い一致を指定した個数だけ取り除き（残りは元の順のまま。同じ長さが複数ある場合は最初に現れたものから取り除く）、`pattern_keep_shortest_matches(文字列, パターン, 個数[, 指定])` / `pattern_keep_longest_matches(文字列, パターン, 個数[, 指定])` で短い・長い一致を指定した個数だけ保持できます（短いものは短い順、長いものは長い順。個数は 0 から一致の個数まで）。変換は `pattern_adjacent_match_length_differences(文字列, パターン[, 指定])` で隣り合う一致の長さの差の絶対値のリスト（一致が 1 件以下なら空のリスト）、`pattern_reverse_sort_range_matches(文字列, パターン, 開始位置, 終了位置[, 指定])` で範囲の中だけの降順の並び替えができます（位置は 0 始まりで終了位置の一致は範囲に含めず、空の範囲は写し）。集計は `pattern_count_matches_longer_than(文字列, パターン, 境界[, 指定])` / `pattern_count_matches_shorter_than(文字列, パターン, 境界[, 指定])` で境界より厳密に長い・短い一致の件数（境界は 0 以上）、`pattern_gap_length_range(文字列, パターン[, 指定])` / `pattern_median_gap_length(文字列, パターン[, 指定])` で間の部分の長さの幅と中央値が分かります（間の部分は最初と最後の外側を含めず、幅は一致が 1 件以下なら -1、中央値は 0.0。偶数件の中央値は真ん中の 2 件の平均）。指定は最後の引数に書きます（"i" は大小を区別しない、"m" は ^ $ が行頭・行末にも一致、"s" は . が改行にも一致）。重すぎるパターンは探し始める前に拒否します。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#152）
- 🧪 サンプル `examples/winnowing.asl` を追加

### 変更

- 🔎 バージョンを `2.48.0` から `2.49.0` に更新（`asl --version` の表示も `asl 2.49.0` になる）

## v2.48.0（2026-12-25）

### 追加

- 🧾 データ形式の拡充 13（Phase 151）：変換は `key_values_to_toml(文字列)` / `toml_to_key_values(文字列)` でキーと値の行と平らな TOML、`query_string_to_toml(文字列)` / `toml_to_query_string(文字列)` でクエリ文字列と平らな TOML を行き来できます（平らな TOML は一番上の値が文字列・数値・真偽値だけのもの。表やリストがある TOML はエラー。キーと値・クエリ文字列からの値は文字列のまま、TOML からの数値・真偽値は文字列の形になる。空の入力は空の文字列）。抽出は `ini_section_values(文字列, セクション)` で INI のセクションの値、`toml_section_values(文字列, 表)` で TOML の表の値、`query_string_values(文字列)` / `key_values_values(文字列)` でクエリ文字列・キーと値の行の値を現れた順に取り出せます（無いセクション・表や、表でない値はエラー。空の入力は空のリスト）。分割は `first_third_json_lines(文字列)` / `middle_third_json_lines(文字列)` / `last_third_json_lines(文字列)` で JSON Lines を 3 等分した前・真ん中・後ろの件（大きさの差は 1 件までで、余りは先の部分から順に 1 件ずつ多くする。2 件以下では後の部分が空の文字列になる）が得られます。変換は `reverse_sort_range_json_lines(文字列, 開始位置, 終了位置)` で範囲の中だけを整形後の文字列の文字コード順の降順に並び替え（位置は 0 始まりで終了位置の件は範囲に含めず、空の範囲は写し）、`adjacent_json_line_length_differences(文字列)` で隣り合う件の整形後の長さの差の絶対値のリスト（1 件以下なら空のリスト）が分かります。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#151）
- 🧪 サンプル `examples/recording.asl` を追加

### 変更

- 🧾 バージョンを `2.47.0` から `2.48.0` に更新（`asl --version` の表示も `asl 2.48.0` になる）

## v2.47.0（2026-12-24）

### 追加

- 📁 ファイルとパスの拡充 13（Phase 150）：抽出は `first_third_path_parts(パス)` / `middle_third_path_parts(パス)` / `last_third_path_parts(パス)` で 3 等分した前・真ん中・後ろの部分（大きさの差は 1 個までで、余りは先の部分から順に 1 個ずつ多くする。部分が 2 個以下では後の部分が空のリストになる）が得られます。変換は `drop_shortest_path_parts(パス, 個数)` / `drop_longest_path_parts(パス, 個数)` で短い・長い部分を指定した個数だけ取り除き（残りは元の順のまま。同じ長さが複数ある場合は最初に現れたものから取り除く）、`keep_shortest_path_parts(パス, 個数)` / `keep_longest_path_parts(パス, 個数)` で短い・長い部分を指定した個数だけ保持できます（短いものは短い順、長いものは長い順。個数は 0 から部分の個数までで、全部取り除くと `.` かルート）。変換は `adjacent_path_part_length_differences(パス)` で隣り合う部分の長さの差の絶対値のリスト（部分が 1 個以下なら空のリスト）、`reverse_sort_range_path_parts(パス, 開始位置, 終了位置)` で範囲の中だけの降順の並び替えができます（位置はルートを除く 0 始まりで終了位置の部分は範囲に含めず、空の範囲は写し）。集計は `count_path_parts_longer_than(パス, 境界)` / `count_path_parts_shorter_than(パス, 境界)` で境界より厳密に長い・短い部分の件数（境界は 0 以上）、`list_files_between_sizes(フォルダ, 下限, 上限)` / `count_files_between_sizes(フォルダ, 下限, 上限)` で直下の通常ファイルのうち大きさが下限から上限まで（両端を含む）に入るものの名前の一覧と件数が分かります（下限・上限は 0 以上で、下限は上限以下。隠しファイルも含み、リンクと入れ子は数えない）。実在は確かめず `.` や `..` を整理してから部分に分け、絶対パスはルートを保ちます。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#150）
- 🧪 サンプル `examples/trailblazing.asl` を追加

### 変更

- 📁 バージョンを `2.46.0` から `2.47.0` に更新（`asl --version` の表示も `asl 2.47.0` になる）

## v2.46.0（2026-12-24）

### 追加

- 📅 日付と時刻の拡充 12（Phase 149）：判定は `is_first_day_of_decade(日付)` / `is_last_day_of_decade(日付)` で年代（西暦の末尾が 0 の年から 9 の年まで。2026 年なら 2020〜2029 年）の初めと終わり、`is_first_day_of_century(日付)` / `is_last_day_of_century(日付)` で世紀（末尾が 00 の年から 99 の年まで。2026 年なら 2000〜2099 年）の初めと終わり、`is_same_decade(日付, 日付)` / `is_same_century(日付, 日付)` で同じ年代・世紀かが分かります。世紀は `start_of_century(日付)` / `end_of_century(日付)` で初めと終わり、`days_in_century(日付)` / `days_remaining_in_century(日付)` で日数と残り日数（その日自身は数えず、終わりの日は 0）、`business_days_in_century(日付)` / `weekend_days_in_century(日付)` で営業日（土日を除く）と週末の日数、`weekday_count_in_century(日付, 曜日番号)` で世紀の曜日の数（月曜が 1、日曜が 7）が求められます。1〜99 年の世紀は 0 年から始まるため範囲外のエラーになります。時刻は見ず、日付だけの入力は日付のまま、日時入力は時刻を保って返ります。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#149）
- 🧪 サンプル `examples/chronicle.asl` を追加

### 変更

- 📅 バージョンを `2.45.0` から `2.46.0` に更新（`asl --version` の表示も `asl 2.46.0` になる）

## v2.45.0（2026-12-24）

### 追加

- 🔤 文字列の拡充 13（Phase 148）：抽出は `first_third_chars(文字列)` / `middle_third_chars(文字列)` / `last_third_chars(文字列)` で 3 等分した前・真ん中・後ろの文字（大きさの差は 1 文字までで、余りは先の部分から順に 1 文字ずつ多くする。2 文字以下では後の部分が空の文字列になる）が得られます。変換は `drop_shortest_words(文字列, 個数)` / `drop_longest_words(文字列, 個数)` で短い・長い単語を指定した個数だけ取り除き（残りは元の順のまま。同じ長さが複数ある場合は最初に現れたものから取り除く）、`keep_shortest_words(文字列, 個数)` / `keep_longest_words(文字列, 個数)` で短い・長い単語を指定した個数だけ保持できます（短いものは短い順、長いものは長い順。個数は 0 から単語の個数まで）。変換は `adjacent_word_length_differences(文字列)` で隣り合う単語の長さの差の絶対値のリスト（単語が 1 個以下なら空のリスト）、`reverse_sort_range_chars(文字列, 開始位置, 終了位置)` で範囲の中だけの降順の並び替えができます（位置は 0 始まりで終了位置の文字は範囲に含めず、空の範囲は写し）。集計と検索は `count_words_longer_than(文字列, 境界)` / `count_words_shorter_than(文字列, 境界)` で境界より厳密に長い・短い単語の件数（境界は 0 以上）、`chars_between(文字列, 下限, 上限)` / `count_chars_between(文字列, 下限, 上限)` で下限から上限まで（両端を含む）の文字コード範囲に入る文字とその件数が分かります（下限・上限は 1 文字で、下限は上限以下。大文字小文字は区別する）。単語の分け方は `split_words` と同じで、元の文字列は変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#148）
- 🧪 サンプル `examples/typesetting.asl` を追加

### 変更

- 🔤 バージョンを `2.44.0` から `2.45.0` に更新（`asl --version` の表示も `asl 2.45.0` になる）

## v2.44.0（2026-12-24）

### 追加

- 📖 辞書の拡充 12（Phase 147）：抽出は `first_third_entries(dict)` / `middle_third_entries(dict)` / `last_third_entries(dict)` で 3 等分した前・真ん中・後ろの組（大きさの差は 1 組までで、余りは先の部分から順に 1 組ずつ多くする。組が 2 組以下では後の部分が空の辞書になる）が得られます。変換は `drop_smallest_entries(dict, 個数)` / `drop_largest_entries(dict, 個数)` で値が小さい・大きい組を指定した個数だけ取り除き（残りは元の順のまま。同じ値が複数ある場合は最初に現れたものから取り除く）、`keep_smallest_entries(dict, 個数)` / `keep_largest_entries(dict, 個数)` で値が小さい・大きい組を指定した個数だけ保持できます（小さいものは小さい順、大きいものは大きい順。個数は 0 から組の個数まで）。変換は `adjacent_value_differences(dict)` で隣り合う数値の差の絶対値のリスト（組が 1 組以下なら空のリスト）、`reverse_sort_range_entries(dict, 開始位置, 終了位置)` で範囲の中だけの降順の並び替えができます（位置は 0 始まりで終了位置の組は範囲に含めず、空の範囲は写し）。集計と検索は `count_values_above(dict, 境界)` / `count_values_below(dict, 境界)` で境界より厳密に大きい・小さい値の件数、`entries_between_values(dict, 下限, 上限)` / `values_between_values(dict, 下限, 上限)` で下限から上限まで（両端を含む）に入る値の組と値のリストが分かります（境界や下限・上限は値と同じ種類で、下限は上限以下。空の辞書では数値同士か文字列同士のどちらでもよい）。順番を比べるものは値が有限の数値だけか文字列だけの辞書で、隣り合う絶対差は有限の数値だけの辞書が対象です。元の辞書は変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#147）
- 🧪 サンプル `examples/larder.asl` を追加

### 変更

- 📖 バージョンを `2.43.0` から `2.44.0` に更新（`asl --version` の表示も `asl 2.44.0` になる）

## v2.43.0（2026-12-24）

### 追加

- 🧺 リストの拡充 12（Phase 146）：抽出は `first_third(list)` / `middle_third(list)` / `last_third(list)` で 3 等分した前・真ん中・後ろの部分（大きさの差は 1 個までで、余りは先の部分から順に 1 個ずつ多くする。要素が 2 個以下では後の部分が空のリストになる）が得られます。変換は `drop_smallest(list, 個数)` / `drop_largest(list, 個数)` で小さい・大きい要素を指定した個数だけ取り除き（残りは元の順のまま。同じ値が複数ある場合は最初に現れたものから取り除く）、`keep_smallest(list, 個数)` / `keep_largest(list, 個数)` で小さい・大きい要素を指定した個数だけ保持できます（小さいものは小さい順、大きいものは大きい順。個数は 0 から要素の個数まで）。変換は `adjacent_absolute_differences(list)` で隣り合う数値の差の絶対値（要素が 1 個以下なら空のリスト）、`reverse_sort_range(list, 開始位置, 終了位置)` で範囲の中だけの降順の並び替えができます（位置は 0 始まりで終了位置の要素は範囲に含めず、空の範囲は写し）。集計と検索は `count_above_value(list, 境界)` / `count_below_value(list, 境界)` で境界より厳密に大きい・小さい要素の件数、`indices_between(list, 下限, 上限)` / `elements_between(list, 下限, 上限)` で下限から上限まで（両端を含む）に入る要素の位置と要素が分かります（境界や下限・上限は要素と同じ種類で、下限は上限以下。空のリストでは数値同士か文字列同士のどちらでもよい）。順番を比べるものは数値だけか文字列だけのリストで、有限でない数値は受け付けません。元のリストは変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#146）
- 🧪 サンプル `examples/thirding.asl` を追加

### 変更

- 🧺 バージョンを `2.42.0` から `2.43.0` に更新（`asl --version` の表示も `asl 2.43.0` になる）

## v2.42.0（2026-12-24）

### 追加

- 🔢 整数と割合の拡充 10（Phase 145）：判定は `is_tridecagonal_number(整数)` で十三角数か（0 と 1 も `true`、負の数は `false`）、`is_tetradecagonal_number(整数)` で十四角数か（0 と 1 も `true`、負の数は `false`）、`is_smith_number(整数)` で各桁の和が重複も数えた素因数の各桁の和と等しい合成数であるスミス数か（4、22、27、58 は `true`、6、7 は `false`。4 未満は `false`、1000000000000 以下）が分かります。数列は `tridecagonal_number(整数)` で十三角数（0 番目は 0）、`tetradecagonal_number(整数)` で十四角数（0 番目は 0）、`hexagonal_pyramidal_number(整数)` で六角数を積み重ねた六角錐数（0 番目は 0）が求められます（いずれも 0 から 1000000 まで）。`tribonacci_number(整数)` で前の 3 つの値を足して進むトリボナッチ数（0 番目と 1 番目は 0、2 番目は 1）、`padovan_number(整数)` で 2 つ前と 3 つ前の値を足して進むパドヴァン数（0 番目から 2 番目までは 1）が求められます（いずれも 0 から 10000 まで）。割合は `ratio_to_parts_per_billion(比)` / `parts_per_billion_to_ratio(ppb)` で比と ppb（10 億分の 1 単位。比 0.000000125 は 125 ppb）、`percent_to_parts_per_billion(割合)` / `parts_per_billion_to_percent(ppb)` で割合と ppb（0.0000125% は 125 ppb）を変換でき、`fraction_to_parts_per_billion(分子, 分母)` で分数を ppb へ直せます（1/8000000 は 125 ppb。分母に 0 は渡せない）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#145）
- 🧪 サンプル `examples/stacking.asl` を追加

### 変更

- 🔢 バージョンを `2.41.0` から `2.42.0` に更新（`asl --version` の表示も `asl 2.42.0` になる）

## v2.41.0（2026-12-24）

### 追加

- 🎲 乱数の拡充 11（Phase 144）：分布は `random_lindley(率)` で指数分布と形 2 のガンマ分布の混ぜ合わせ（0 以上。率は正）、`random_pert(下限, 最頻値, 上限)` で下限から上限までの範囲で最頻値のあたりに出やすい分布、`random_trapezoidal(下限, 左の最頻値, 右の最頻値, 上限)` で左の最頻値から右の最頻値までは平らで両端へ向けて直線的に減る台形分布が得られます（どちらも下限から上限の順で書き、範囲が 0 ならその値）。先頭の数字と整数は `random_benford()` でベンフォードの法則に従う 1 から 9 の先頭の数字（小さい数字ほど出やすい）、`random_discrete_weibull(残る割合, 形)` で 0 以上の離散ワイブル分布（残る割合は 0 以上 1 未満で 0 なら常に 0、形は正）、`random_discrete_laplace(確率)` で成功までの失敗回数を 2 つ引いた差（負にもなり、確率が 1 なら常に 0）が得られます。折り返しと範囲は `random_folded_normal(平均, 標準偏差)` で正規分布の値を 0 で折り返した値（0 以上）、`random_truncated_laplace(位置, 尺度, 下限, 上限)` で下限から上限までの範囲だけに出るラプラス分布（尺度が 0 なら位置を範囲へ寄せた値）が得られます。並び替えは `random_shuffle_even(list)` / `random_shuffle_odd(list)` で偶数・奇数位置（0 始まり）の要素だけをその位置同士で並び替え、`random_shuffle_pairs(list)` で隣り合う組ごとに半々の確率で入れ替え（奇数個では最後はそのまま）、`random_permute_blocks(list, 大きさ)` で大きさごとの塊同士を並び替え（塊の中の順序は保ち、大きさは 1 以上）、`random_tournament(list)` で並び替えて 2 つずつの組にし各組から半々の確率で勝ち残りを選べます（奇数個では最後の 1 つがそのまま勝ち残り、要素が 2 個未満なら写し）。元のリストは変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#144）
- 🧪 サンプル `examples/competing.asl` を追加

### 変更

- 🎲 バージョンを `2.40.0` から `2.41.0` に更新（`asl --version` の表示も `asl 2.41.0` になる）

## v2.40.0（2026-12-24）

### 追加

- 📈 統計の拡充 11（Phase 143）：百分位数は `interpercentile_range(list, 高い側の百分位, 低い側の百分位)` で高い側と低い側の百分位数の差（百分位は 0 から 100 で高い側は低い側以上。`percentile` と同じ線形補間）、`decile_ratio(list)` で 90 百分位数と 10 百分位数の比（10 百分位数が 0 ならエラー）、`quartile_ratio(list)` で第 3 四分位数と第 1 四分位数の比（第 1 四分位数が 0 ならエラー）、`coefficient_of_quartile_variation(list)` で四分位範囲を第 1・第 3 四分位数の合計で割った値、`coefficient_of_range_variation(list)` で値の範囲を最大値と最小値の合計で割った値（合計が 0 ならエラー）が求められます。両端の扱いは `trimmed_variance(list, 割合)` / `trimmed_standard_deviation(list, 割合)` で両端を取り除いた値の母集団の分散・標準偏差、`winsorized_variance(list, 割合)` で両端を残る端の値へ寄せた値の母集団の分散が分かります（割合は 0 以上 50 未満で、切り取る・寄せる個数は `trimmed_values` / `winsorized_values` と同じく切り捨て。割合が 0 なら `variance` と一致する）。外れ値に強い尺度は `qn_scale_estimator(list)` で組同士の差の小さい側の四分位あたりに定数を掛けた値、`sn_scale_estimator(list)` で各値から他の値までの差の低い側の中央値の、さらに低い側の中央値に定数を掛けた値が得られます（どちらも 2 個以上で、一定の値だけなら 0。組が 1000000 組を超える場合はエラー）。割合の散らばりは `normalized_entropy(list)` で割合の散らばりを要素数の対数で割った値（均等なら 1、1 つに集まれば 0）、`renyi_entropy(list, 次数)` で次数に応じた散らばり（ビット。次数は 0 以上で 1 以外。0 なら正の要素の個数の対数）、`effective_number_of_species(list)` で均等に分かれたときに同じ散らばりになる種類数（1 つに集まれば 1、均等なら正の要素の個数）が求められます（いずれも 0 以上の数値だけで合計は正。0 の要素は割合が 0 として数えない）。対象は数値だけの空でないリストで、元のリストは並び替わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#143）
- 🧪 サンプル `examples/dispersing.asl` を追加

### 変更

- 📈 バージョンを `2.39.0` から `2.40.0` に更新（`asl --version` の表示も `asl 2.40.0` になる）

## v2.39.0（2026-12-24）

### 追加

- 🔐 符号化とハッシュの拡充 10（Phase 142）：変換は `hmac_md5(文字列, 鍵)` / `hmac_sha1(文字列, 鍵)` で古い方式の鍵付きハッシュ（32 / 40 桁。改ざん防止には使えず、古い値との照合用。`hmac_matches` の方式にも`"md5"` / `"sha1"` を追加し、方式を書かない場合は従来どおり SHA-256）、`checksum_jenkins_32(文字列)` / `checksum_bkdr(文字列)` / `checksum_crc32c(文字列)` で Jenkins の one-at-a-time・BKDR・CRC32C（Castagnoli 多項式で通常の CRC32 とは別の値）のチェックサム（`checksum_matches` の種類に `"jenkins32"` / `"bkdr"` / `"crc32c"` を追加）が求められます。`encode_xx(文字列)` / `decode_xx(文字列)` / `is_valid_xx(文字列)` で xxencode との往復と判定、`xx_to_hex(文字列)` / `hex_to_xx(文字列)` で文字列に戻さない形同士の変換ができます（45 バイトごとに 1 行にし、行頭に長さの文字を付ける。末尾の改行は 1 つだけ許し、空の文字列は空のまま。符号化し直した形と一致しないものは受け付けない）。`encode_utf7(文字列)` / `decode_utf7(文字列)` / `is_valid_utf7(文字列)` で UTF-7 との往復と判定ができます（ASCII の文字はそのまま残し、それ以外を + で始まる形で書き、+ そのものは +- になる。ASCII 以外の文字を含む形や符号化し直した形と一致しないものは受け付けない）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#142）
- 🧪 サンプル `examples/wrapping.asl` を追加

### 変更

- 🔐 バージョンを `2.38.0` から `2.39.0` に更新（`asl --version` の表示も `asl 2.39.0` になる）

## v2.38.0（2026-12-24）

### 追加

- 🔎 正規表現の拡充 10（Phase 141）：抽出は `pattern_first_half_matches(文字列, パターン)` / `pattern_second_half_matches(文字列, パターン)` で前半・後半の一致（奇数件では真ん中の一致を前半に入れ、一致が無ければどちらも空のリスト）、`pattern_even_index_matches(文字列, パターン)` / `pattern_odd_index_matches(文字列, パターン)` で偶数・奇数位置の一致（位置は 0 始まり）、`pattern_matches_longer_than(文字列, パターン, 長さ)` / `pattern_matches_shorter_than(文字列, パターン, 長さ)` で指定した長さより長い・短い一致（長さは 0 以上で、同じ長さの一致は含めない）が得られます。変換は `pattern_upper_each_match(文字列, パターン)` / `pattern_lower_each_match(文字列, パターン)` で一致ごとの大文字化・小文字化、`pattern_sort_matches_by_length_desc(文字列, パターン)` で長さの降順の並び替え（同じ長さでは現れた順を保つ）ができます。集計は `pattern_match_length_range(文字列, パターン)` で長さの幅（最も長い一致と最も短い一致の差。一致が無ければ -1、1 件だけなら 0）、`pattern_longest_gap_length(文字列, パターン)` / `pattern_shortest_gap_length(文字列, パターン)` / `pattern_average_gap_length(文字列, パターン)` で一致と一致の間の部分の長さの最大・最小・平均（最初と最後の外側は含めず、一致が 1 件以下なら最大・最小は -1、平均は 0.0）が分かります。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#141）
- 🧪 サンプル `examples/sieving.asl` を追加

### 変更

- 🔎 バージョンを `2.37.0` から `2.38.0` に更新（`asl --version` の表示も `asl 2.38.0` になる）

## v2.37.0（2026-12-24）

### 追加

- 🧾 データ形式の拡充 10（Phase 140）：変換は `ini_to_markdown_table(文字列)` / `markdown_table_to_ini(文字列)` で INI と Markdown 表、`toml_to_markdown_table(文字列)` / `markdown_table_to_toml(文字列)` で TOML と Markdown 表を行き来できます（Markdown 表の見出しは `section,key,value` で、キーが無いセクション・表はキーと値が空の行として残る。TOML の一番上の値は表だけ、表の中の値は文字列・数値・真偽値だけ。Markdown 表から TOML の値は文字列になり、見出しだけの表は空の文字列、空の INI・TOML は見出しだけの表）。`key_values_to_markdown_table(文字列)` / `markdown_table_to_key_values(文字列)` でキーと値の行と Markdown 表、`query_string_to_markdown_table(文字列)` / `markdown_table_to_query_string(文字列)` でクエリ文字列と Markdown 表を行き来できます（見出しは `key,value`。重なったキー、キーと値の行で使えないキー、クエリ文字列で空のキーはエラー。空の入力は見出しだけの表）。`toml_to_json_lines(文字列)` / `json_lines_to_toml(文字列)` で TOML と JSON Lines を変換できます（1 件は `section`・`key`・`value` の辞書で、数値・真偽値はそのまま。余分・不足した項目、文字列でない `section`・`key`、リスト・辞書・なしの値、重なったキーはエラー。空の入力は空の文字列）。抽出は `ini_section_keys(文字列, セクション)` でセクションのキーを現れた順に取り出せます（無いセクションはエラー）。集計は `toml_key_counts(文字列)` で表ごとのキーの数、`count_toml_entries(文字列)` で表の中の組の合計数が分かります（一番上の表でない値は数えず、空の入力は空の辞書と 0）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#140）
- 🧪 サンプル `examples/ledgering.asl` を追加

### 変更

- 🧾 バージョンを `2.36.0` から `2.37.0` に更新（`asl --version` の表示も `asl 2.37.0` になる）

## v2.36.0（2026-12-24）

### 追加

- 📁 ファイルとパスの拡充 11（Phase 139）：抽出は `first_half_path_parts(パス)` / `second_half_path_parts(パス)` で前半・後半の部分のリスト（奇数個では真ん中の部分を前半に入れ、部分が無ければどちらも空のリスト）、`even_index_path_parts(パス)` / `odd_index_path_parts(パス)` で偶数・奇数位置の部分のリスト（位置は 0 始まり）が得られます。変換は `remove_shortest_path_part(パス)` / `remove_longest_path_part(パス)` で最も短い・長い部分を 1 個だけ取り除き（同じ長さが複数ある場合は最初に現れたもの、部分が無ければエラー）、`sort_range_path_parts(パス, 開始位置, 終了位置)` で範囲の中だけを文字コード順に並び替え、`rotate_range_path_parts(パス, 開始位置, 終了位置, ずらす数)` で範囲の回転ができます（位置はルートを除く 0 始まりで終了位置の部分は範囲に含めず、空の範囲は写し。正の数は左回転、負の数は右回転で、範囲の長さで割った余りだけずらす）。検索と集計は `path_parts_between_lengths(パス, 下限, 上限)` で長さが下限から上限まで（両端を含む）の部分のリスト、`count_path_parts_between(パス, 下限, 上限)` でその件数が分かります（下限・上限は 0 以上で、下限は上限以下）。集計は `count_distinct_path_parts(パス)` で部分の種類数（大文字小文字は区別し、部分が無ければ 0）、`list_smaller_files(フォルダ, 大きさ)` / `count_smaller_files(フォルダ, 大きさ)` で直下の通常ファイルのうち指定した大きさより小さいものの名前の一覧と件数（大きさは 0 以上で、同じ大きさのものは含めない）が得られます（隠しファイルも含み、リンクと入れ子は数えない）。実在は確かめず `.` や `..` を整理してから部分に分け、絶対パスはルートを保ちます。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#139）
- 🧪 サンプル `examples/wayfinding.asl` を追加

### 変更

- 📁 バージョンを `2.35.0` から `2.36.0` に更新（`asl --version` の表示も `asl 2.36.0` になる）

## v2.35.0（2026-12-24）

### 追加

- 📅 日付と時刻の拡充 11（Phase 138）：判定は `is_first_day_of_half_year(日付)` / `is_last_day_of_half_year(日付)` で半期（1〜6 月と 7〜12 月）の初めと終わり、`is_first_day_of_week(日付)` / `is_last_day_of_week(日付)` で週（月曜始まり・日曜終わり）の初めと終わりが分かります。変換は `add_millennia(日付, 数)` で千年紀の加減（1000 年として足し、足した先にその日が無ければ月末へ寄せる）、`millennia_between(開始, 終了)` でまるごとの千年紀の差（まるごとでない分は 0 の側へ切り捨てる）が求められます。年代（西暦の末尾が 0 の年から 9 の年まで。2026 年なら2020〜2029 年）は `start_of_decade(日付)` / `end_of_decade(日付)` で初めと終わり、`days_in_decade(日付)` / `days_remaining_in_decade(日付)` で日数と残り日数（その日自身は数えず、終わりの日は 0）、`business_days_in_decade(日付)` / `weekend_days_in_decade(日付)` で営業日（土日を除く）と週末の日数、`weekday_count_in_decade(日付, 曜日番号)` で年代の曜日の数（月曜が 1、日曜が 7）が求められます。1〜9 年の年代は 0 年から始まるため範囲外のエラーになります。時刻は見ず、日付だけの入力は日付のまま、日時入力は時刻を保って返ります。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#138）
- 🧪 サンプル `examples/millennia.asl` を追加

### 変更

- 📅 バージョンを `2.34.0` から `2.35.0` に更新（`asl --version` の表示も `asl 2.35.0` になる）

## v2.34.0（2026-12-24）

### 追加

- 🔤 文字列の拡充 12（Phase 137）：抽出は `first_half_chars(文字列)` / `second_half_chars(文字列)` で前半・後半の文字（奇数個では真ん中の文字を前半に入れ、空の文字列はどちらも空の文字列）、`even_index_chars(文字列)` / `odd_index_chars(文字列)` で偶数・奇数位置の文字（位置は 0 始まり）、`even_index_words(文字列)` / `odd_index_words(文字列)` で偶数・奇数位置の単語のリストが得られます。変換は `remove_shortest_word(文字列)` / `remove_longest_word(文字列)` で最も短い・長い単語を 1 個だけ取り除き（同じ長さが複数ある場合は最初に現れたもの、単語が無ければエラー）、`sort_range_chars(文字列, 開始位置, 終了位置)` で範囲の中だけを文字コード順に並び替え、`rotate_range_chars(文字列, 開始位置, 終了位置, ずらす数)` で範囲の回転ができます（位置は 0 始まりで終了位置の文字は範囲に含めず、空の範囲は写し。正の数は左回転、負の数は右回転で、範囲の長さで割った余りだけずらす）。検索と集計は `words_between_lengths(文字列, 下限, 上限)` で長さが下限から上限まで（両端を含む）の単語、`count_words_between(文字列, 下限, 上限)` でその件数が分かります（下限・上限は 0 以上で、下限は上限以下）。集計は `count_distinct_chars(文字列)` で文字の種類数（大文字小文字は区別し、空の文字列は 0）が求められます。単語の分け方は `split_words` と同じで、元の文字列は変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#137）
- 🧪 サンプル `examples/spelling.asl` を追加

### 変更

- 🔤 バージョンを `2.33.0` から `2.34.0` に更新（`asl --version` の表示も `asl 2.34.0` になる）

## v2.33.0（2026-12-24）

### 追加

- 📖 辞書の拡充 11（Phase 136）：抽出は `first_half_entries(dict)` / `second_half_entries(dict)` で前半・後半の組（奇数個では真ん中の組を前半に入れ、空の辞書はどちらも空の辞書）、`even_index_entries(dict)` / `odd_index_entries(dict)` で偶数・奇数位置の組（位置は 0 始まり）が得られます。変換は `remove_min_entry(dict)` / `remove_max_entry(dict)` で値が最小・最大の組を 1 組だけ取り除き（同じ値が複数ある場合は最初に現れたもの、空の辞書はエラー）、`sort_range_entries(dict, 開始位置, 終了位置)` で範囲の中だけを値の小さい順に並び替え（同じ値では元の順のまま）、`rotate_range_entries(dict, 開始位置, 終了位置, ずらす数)` で範囲の回転ができます（位置は 0 始まりで終了位置の組は範囲に含めず、空の範囲は写し。正の数は左回転、負の数は右回転で、範囲の長さで割った余りだけずらす）。検索と集計は `keys_between_values(dict, 下限, 上限)` で下限から上限まで（両端を含む）に値が入るキー、`count_values_between(dict, 下限, 上限)` でその件数が分かります（下限は上限以下）。変換は `square_values(dict)` / `sqrt_values(dict)` / `sign_values(dict)` で値の 2 乗・平方根・符号（正なら 1、負なら -1、0 なら 0）への変換ができます（負の数の平方根はエラー）。順番を比べるものは値が有限の数値だけか文字列だけの辞書で、検索・集計と数値変換は有限の数値だけの辞書が対象です。元の辞書は変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#136）
- 🧪 サンプル `examples/cupboard.asl` を追加

### 変更

- 📖 バージョンを `2.32.0` から `2.33.0` に更新（`asl --version` の表示も `asl 2.33.0` になる）

## v2.32.0（2026-12-24）

### 追加

- 🧺 リストの拡充 11（Phase 135）：抽出は `first_half(list)` / `second_half(list)` で前半・後半（奇数個では真ん中の要素を前半に入れ、空のリストはどちらも空のリスト）、`even_index_elements(list)` / `odd_index_elements(list)` で偶数・奇数位置の要素（位置は 0 始まり）、`local_maxima(list)` / `local_minima(list)` で両隣より厳密に大きい・小さい内側の要素（端の要素と同じ値が並ぶ場所は含めず、要素が 2 個以下なら空のリスト）が得られます。変換は `remove_min_element(list)` / `remove_max_element(list)` で最小・最大の要素を 1 個だけ取り除き（同じ値が複数ある場合は最初に現れたもの、空のリストはエラー）、`sort_range(list, 開始位置, 終了位置)` で範囲の中だけの並び替え、`rotate_range(list, 開始位置, 終了位置, ずらす数)` で範囲の回転ができます（位置は 0 始まりで終了位置の要素は範囲に含めず、空の範囲は写し。正の数は左回転、負の数は右回転で、範囲の長さで割った余りだけずらす）。変換は `adjacent_ratios(list)` で隣り合う数値の比（後の値を前の値で割り、要素が 1 個以下なら空のリスト。0 では割れない）。集計は `count_sign_changes(list)` で符号が正と負の間で入れ替わる回数（0 は読み飛ばす）、`count_between(list, 下限, 上限)` で下限から上限まで（両端を含む）に入る要素の件数が分かります（下限と上限は要素と同じ種類で、下限は上限以下。空のリストでは数値同士か文字列同士のどちらでもよい）。順番を比べるものは数値だけか文字列だけのリストで、有限でない数値は受け付けません。元のリストは変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#135）
- 🧪 サンプル `examples/halving.asl` を追加

### 変更

- 🧺 バージョンを `2.31.0` から `2.32.0` に更新（`asl --version` の表示も `asl 2.32.0` になる）

## v2.31.0（2026-12-24）

### 追加

- 🔢 整数と割合の拡充 9（Phase 134）：判定は `is_hendecagonal_number(整数)` で十一角数か（0 と 1 も `true`、負の数は `false`）、`is_dodecagonal_number(整数)` で十二角数か（0 と 1 も `true`、負の数は `false`）、`is_practical_number(整数)` で自分より小さい正の整数がどれも異なる約数の和で書ける実用数か（1、2、4、6、12 は `true`、3、9、10 は `false`。0 以下は `false`、1000000000000 以下）が分かります。数列は `hendecagonal_number(整数)` で十一角数（0 番目は 0）、`dodecagonal_number(整数)` で十二角数（0 番目は 0）、`pentagonal_pyramidal_number(整数)` で五角数を積み重ねた五角錐数（0 番目は 0）が求められます（いずれも 0 から 1000000 まで）。`jacobsthal_lucas_number(整数)` でヤコブスタール・リュカ数（0 番目は 2、1 番目は 1）、`pell_lucas_number(整数)` でペル・リュカ数（0 番目も 1 番目も 2）が求められます（いずれも 0 から 10000 まで）。割合は `ratio_to_parts_per_million(比)` / `parts_per_million_to_ratio(ppm)` で比と ppm（100 万分の 1 単位。比 0.000125 は 125 ppm）、`percent_to_parts_per_million(割合)` / `parts_per_million_to_percent(ppm)` で割合と ppm（0.0125% は 125 ppm）を変換でき、`fraction_to_parts_per_million(分子, 分母)` で分数を ppm へ直せます（1/8000 は 125 ppm。分母に 0 は渡せない）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#134）
- 🧪 サンプル `examples/tallying_up.asl` を追加

### 変更

- 🔢 バージョンを `2.30.0` から `2.31.0` に更新（`asl --version` の表示も `asl 2.31.0` になる）

## v2.30.0（2026-12-24）

### 追加

- 🎲 乱数の拡充 10（Phase 133）：分布は `random_exponential_power(形, 尺度)` で指数べき分布（一般化正規分布。形が 1 でラプラス分布、2 で正規分布に近い形）、`random_moyal(位置, 尺度)` で位置を中心に右へ長く伸びるモヤル分布、`random_asymmetric_laplace(位置, 尺度, 偏り)` で非対称ラプラス分布（偏りが 1 で左右対称、大きいほど右へ、小さいほど左へ長く伸びる）が得られます。まとまりで数える分布は `random_hermite(平均, 平均)` でポアソン分布の値と別のポアソン分布の値の 2 倍の合計、`random_polya_aeppli(平均, 確率)` でまとまりの個数がポアソン分布・大きさが幾何分布の合計、`random_neyman_type_a(平均, 内側の平均)` でまとまりの個数もまとまりごとの個数もポアソン分布の合計が求められます（いずれも 0 以上の整数で、平均は 0 から 100 まで、確率は 0 より大きく 1 以下）。範囲の決まった抽選は `random_discrete_uniform(下限, 上限)` で下限と上限を含む整数を同じ確率で選び、`random_truncated_exponential(率, 下限, 上限)` で下限から上限までの範囲だけに出る指数分布が得られます（率が 0 なら一様、下限と上限が同じならその値）。並び替えは `random_shuffle_prefix(list)` / `random_shuffle_suffix(list)` で先頭・末尾からランダムな長さの部分だけの並び替え、`random_rotate_prefix(list)` / `random_rotate_suffix(list)` で先頭・末尾だけの回転、`random_interleave_halves(list)` で前半と後半をそれぞれの順序を保ちながら交互に混ぜ合わせられます（どちらから始めるかはランダムで、奇数個では前半が 1 個多い）。形と偏りは正、尺度と率は 0 以上で、尺度 0 でも生成器は進めます。元のリストは変えません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#133）
- 🧪 サンプル `examples/dealing.asl` を追加

### 変更

- 🎲 バージョンを `2.29.0` から `2.30.0` に更新（`asl --version` の表示も `asl 2.30.0` になる）

## v2.29.0（2026-12-24）

### 追加

- 📈 統計の拡充 10（Phase 132）：不平等は `atkinson_index(list, 不平等回避度)` でアトキンソン指数（不平等回避度は 0 以上で、0 なら 0、1 なら幾何平均と平均の差、1 以上で 0 を含むと 1。全部同じなら 0）、`theil_index(list)` でタイル指数（全部同じなら 0 で、0 の要素は寄与しない）、`palma_ratio(list)` で上位 10% の合計と下位 40% の合計の比（境目の要素は人数の割合の分だけ数え、全部同じなら 0.25。下位 40% の合計が 0 ならエラー）が求められます（いずれも 0 以上の数値だけで合計は正）。割合とばらつきは `percentile_ratio(list, 高い側の百分位, 低い側の百分位)` で百分位数の比（百分位は 0 から 100 で高い側は低い側以上、低い側の百分位数が 0 ならエラー。`percentile` と同じ線形補間）、`relative_mean_deviation(list)` で平均絶対偏差を平均の大きさで割った値（平均が 0 ならエラー）、`index_of_dispersion(list)` で母集団の分散を平均で割った値（0 以上の数値だけで合計は正）が分かります。歪みと代表値は `pearson_mode_skewness(list)` で平均と最頻値の差を母集団の標準偏差で割った値（一定の値だけならエラー）、`hodges_lehmann_estimator(list)` で自分自身との組も含めた全ての組の平均の中央値（組が 1000000 組を超える場合はエラー）、`shorth_mean(list)` で要素の半分より 1 個多い値が入る最も短い区間の平均（同点なら小さい側の区間）が得られます。並びは `autocorrelation(list, ずらす数)` でずらした位置同士の関係（ずらす数は 1 以上で要素数未満）、`durbin_watson_statistic(list)` で隣り合う値の差の 2 乗の合計を平均からのずれの 2 乗の合計で割った値（どちらも 2 個以上で一定の値だけならエラー）、`weighted_moving_average(list, 窓の大きさ)` で窓の中で新しい値ほど重みが大きい移動平均（窓は 1 以上で要素数以下）、`cumulative_median(list)` で先頭からその位置までの中央値（最後は全体の `median` と一致する）が求められます。対象は数値だけの空でないリストで、元のリストは並び替わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#132）
- 🧪 サンプル `examples/assessing.asl` を追加

### 変更

- 📈 バージョンを `2.28.0` から `2.29.0` に更新（`asl --version` の表示も `asl 2.29.0` になる）

## v2.28.0（2026-12-24）

### 追加

- 🔐 符号化とハッシュの拡充 9（Phase 131）：変換は `hash_md5(文字列)` / `hash_sha1(文字列)` で古い方式のハッシュ（32 / 40 桁。改ざん防止には使えず、古い値との照合用。`hash_matches` / `is_valid_hash` の方式にも追加し、方式を書かない場合は従来どおり長さから決める）、`checksum_fnv1_32(文字列)` / `checksum_fnv1_64(文字列)` / `checksum_sdbm(文字列)` で FNV-1（掛け算が先）と sdbm のチェックサム（`checksum_matches` の種類に `"fnv132"` / `"fnv164"` / `"sdbm"` を追加）が求められます。`encode_base91(文字列)` / `decode_base91(文字列)` / `is_valid_base91(文字列)` で Base91 との往復と判定、`base91_to_hex(文字列)` / `hex_to_base91(文字列)` で文字列に戻さない形同士の変換ができます（符号化し直した形と一致しないものは受け付けない）。`encode_uu(文字列)` / `decode_uu(文字列)` / `is_valid_uu(文字列)` で uuencode との往復と判定ができます（45 バイトごとに 1 行にし、行頭に長さの文字を付ける。0 の文字は空白ではなく `` ` `` で書き、復号では空白でも読める。末尾の改行は 1 つだけ許し、空の文字列は空のまま）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#131）
- 🧪 サンプル `examples/parceling.asl` を追加

### 変更

- 🔐 バージョンを `2.27.0` から `2.28.0` に更新（`asl --version` の表示も `asl 2.28.0` になる）

## v2.27.0（2026-12-24）

### 追加

- 🔎 正規表現の拡充 9（Phase 130）：抽出は `pattern_center_matches(文字列, パターン)` で中央の一致（奇数件なら真ん中の 1 件、偶数件なら真ん中の 2 件。一致が無ければ空のリスト）、`pattern_every_nth_match(文字列, パターン, 間隔)` で最初の一致から n 個おきの一致（間隔は 1 以上で、1 個おきは全件）、`pattern_matches_length_between(文字列, パターン, 短い側の長さ, 長い側の長さ)` で長さが範囲内の一致（長さは 0 以上で両端を含む）、`pattern_nth_from_end_match(文字列, パターン, 何番目か)` で後ろから n 番目の一致（1 始まりで、対象が無ければ空の文字列）が取り出せます。変換は `pattern_reverse_each_match(文字列, パターン)` で一致した部分ごとに文字を逆にし、`pattern_sort_matches_by_length(文字列, パターン)` で一致を長さの短い順に並び替えられます（同じ長さでは現れた順を保つ）。置換は `pattern_wrap_nth_match(文字列, パターン, 何番目か, 前に付ける文字列, 後ろに付ける文字列)` でn 番目の一致だけを前後から囲み（空の部分への一致も囲み、対象が無ければそのまま）、`pattern_mask_between(文字列, パターン, 開始, 終了[, 伏せる文字])` で n 番目から m 番目まで（どちらも 1 始まりで両端を含む）の一致だけを同じ文字数の伏せ字にできます（省略時は `*`、伏せる文字は 1 文字。範囲に一致が無ければそのまま）。集計は `pattern_count_empty_matches(文字列, パターン)` / `pattern_count_nonempty_matches(文字列, パターン)` で空の部分への一致と空でない一致の件数、`pattern_max_match_length(文字列, パターン)` / `pattern_min_match_length(文字列, パターン)` で一致の長さの最大・最小（一致が無ければ -1 で、空の部分への一致の 0 と区別する）、`pattern_total_gap_length(文字列, パターン)` で一致と一致の間の部分の長さの合計（最初と最後の外側は含めず、一致が 1 件以下なら 0）が求められます。指定（`"i"` / `"m"` / `"s"`）は最後の引数に書けますが、範囲のマスクで指定を書く場合は伏せる文字も書きます。指定や上限・重いパターンの拒否などの決まりは Phase 27 と同じです。間隔・長さ・何番目か・開始・終了・伏せる文字・前後に付ける文字列の形の違い、終了が開始より小さい指定、長い側の長さが短い側より小さい指定、文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#130）
- 🧪 サンプル `examples/gleaning.asl` を追加

### 変更

- 🔎 バージョンを `2.26.0` から `2.27.0` に更新（`asl --version` の表示も `asl 2.27.0` になる）

## v2.26.0（2026-12-24）

### 追加

- 🧾 データ形式の拡充 9（Phase 129）：変換は `key_values_to_json_lines(文字列)` / `json_lines_to_key_values(文字列)` でキーと値の行と JSON Lines、`query_string_to_json_lines(文字列)` / `json_lines_to_query_string(文字列)` でクエリ文字列と JSON Lines を行き来できます（1 件は `key`・`value` の辞書で、値は文字列のまま。余分・不足した項目、文字列でない値、重なったキー、キーと値の行で使えないキー・値の前後の空白、クエリ文字列で空のキーはエラー。空の入力は空の文字列）。`toml_to_csv(文字列[, 区切り])` / `csv_to_toml(文字列[, 区切り])` で TOML と CSV を変換できます（CSV の見出しは `section,key,value` で、キーが無い表はキーと値が空の行として残る。TOML の一番上の値は表だけ、表の中の値は文字列・数値・真偽値だけ。重なったキー、使えないセクション名・キーはエラー。CSV から TOML の値は文字列になり、見出しだけの CSV は空の文字列、空の TOML は見出しだけの CSV）。抽出は `query_string_keys(文字列)` / `key_values_keys(文字列)` でキーを現れた順に、`toml_section_keys(文字列, 表)` で表のキーを現れた順に（無い表・表でない値はエラー）、`json_lines_values(文字列, キー)` で辞書の件から指定したキーの値を順に取り出せます（辞書でない件・キーが無い件・空のキーはエラー、空の JSON Lines は空のリスト）。集計は `count_query_string_pairs(文字列)` / `count_key_values(文字列)` で組の数、`count_toml_sections(文字列)` で一番上の表の数が分かります（空の入力は 0）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#129）
- 🧪 サンプル `examples/archiving.asl` を追加

### 変更

- 🧾 バージョンを `2.25.0` から `2.26.0` に更新（`asl --version` の表示も `asl 2.26.0` になる）

## v2.25.0（2026-12-24）

### 追加

- 📁 ファイルとパスの拡充 10（Phase 128）：判定は `is_path_child(パス, 親パス)` で 1 つ目が 2 つ目の直下の子か、`is_path_parent(パス, 子パス)` で 1 つ目が 2 つ目の直接の親か、`is_same_path_depth(パス, パス)` でルートを除く部分の数が同じかが分かります（実在は確かめず `.` や `..` を整理して比べ、大文字・小文字は区別する。絶対パスと相対パスは子・親にならず、`.` は `memo.txt` の親、ルートは `/memo.txt` の親）。抽出は `first_path_part(パス)` / `last_path_part(パス)` で最初・最後の部分、`center_path_parts(パス)` で中央の部分のリストが得られます（奇数個なら真ん中の 1 個、偶数個なら真ん中の 2 個。部分が無ければエラー）。変換は `duplicate_path_part(パス, 位置)` で指定した位置の部分の直後への複製、`rotate_path_parts(パス, ずらす数)` で部分の左回転（負の数は右回転で、部分の数で割った余りだけずらす。部分が無ければそのまま）、`sort_path_parts(パス)` で文字コード順の並び替え、`unique_path_parts(パス)` で重複した部分の取り除きができます（最初に現れた順を保ち、絶対パスはルートを保つ）。集計は `list_larger_files(フォルダ, 大きさ)` / `count_larger_files(フォルダ, 大きさ)` で直下の通常ファイルのうち指定した大きさより大きいものの名前の一覧と件数（大きさは 0 以上で、同じ大きさのものは含めない）、`extension_average_sizes([フォルダ])` で拡張子別の平均の大きさの辞書が得られます（拡張子が無いものは空の文字列のキーにまとめ、ファイルが無ければ空の辞書。隠しファイルも含み、リンクと入れ子は数えない。引数なしは作業フォルダ）。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#128）
- 🧪 サンプル `examples/pathway.asl` を追加

### 変更

- 📁 バージョンを `2.24.0` から `2.25.0` に更新（`asl --version` の表示も `asl 2.25.0` になる）

## v2.24.0（2026-12-24）

### 追加

- 📅 日付と時刻の拡充 10（Phase 127）：判定は `is_first_day_of_fiscal_year(日付)` / `is_last_day_of_fiscal_year(日付)` で年度（4 月始まり・翌年 3 月終わり）の初め・終わりか、`is_first_day_of_fiscal_half_year(日付)` / `is_last_day_of_fiscal_half_year(日付)` で年度の半期（4〜9 月・10〜翌年 3 月）の初め・終わりかが分かります（時刻は見ない）。計算は `add_centuries(日付, 足す数)` で世紀（100 年）の加減（足した先にその日が無ければ月末へ寄せ、うるう日はうるう年でない年では 2 月末日。日時入力は時刻を保つ。日付の範囲を超える場合はエラー）、`centuries_between(日付, 日付)` でまるごとの世紀の差（日付部分だけを見て、まるごとでない分は 0 の側へ切り捨てる）が求められます。集計は `days_in_fiscal_half_year(日付)` / `days_remaining_in_fiscal_half_year(日付)` で年度の半期の日数と終わりまでの残り日数（その日自身は数えず、終わりの日は 0）、`business_days_in_fiscal_half_year(日付)` / `weekend_days_in_fiscal_half_year(日付)` でその営業日と週末の日数（祝日は見ない）、`weekday_count_in_fiscal_quarter(日付, 曜日番号)` / `weekday_count_in_fiscal_half_year(日付, 曜日番号)` で年度の四半期・半期のその曜日の数（曜日番号は月曜が 1・日曜が 7）が分かります。変換は `fiscal_half_year(日付)` で年度の半期の番号（4〜9 月が 1、10〜翌年 3 月が 2）が得られます。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#127）
- 🧪 サンプル `examples/centuries.asl` を追加

### 変更

- 📅 バージョンを `2.23.0` から `2.24.0` に更新（`asl --version` の表示も `asl 2.24.0` になる）

## v2.23.0（2026-12-24）

### 追加

- 🔤 文字列の拡充 11（Phase 126）：抽出は `center_chars(文字列)` で中央の文字（奇数個なら真ん中の 1 文字、偶数個なら真ん中の 2 文字。空の文字列はエラー）、`center_words(文字列)` で中央の単語のリスト（奇数個なら 1 個、偶数個なら 2 個。単語が無ければエラー）、`every_nth_word(文字列, 間隔)` / `every_nth_char(文字列, 間隔)` で先頭から間隔ごとの単語・文字（間隔は 1 以上）、`words_at_least_length(文字列, 長さ)` / `words_at_most_length(文字列, 長さ)` で長さが指定以上・以下の単語のリスト（長さは 0 以上で、同じ長さの単語も含め、並びは元の順）が得られます。変換は `reverse_range_chars(文字列, 開始位置, 終了位置)` で開始位置から終了位置の手前までの文字だけの逆順（位置は 0 始まりで範囲外はエラー、空の範囲は写し）、`reverse_each_word(文字列)` で単語ごとの文字の逆順、`sort_words_by_length(文字列)` で長さの短い順の単語のリスト（同じ長さは元の順）、`wrap_words(文字列, 前に付ける文字列, 後ろに付ける文字列)` で各単語の前後への文字列の追加（付ける文字列は空でもよい）ができます。判定・集計は `count_vowels(文字列)` / `count_consonants(文字列)` で英字の母音・子音の件数（y は子音、英字以外は数えない）、`is_all_same_char(文字列)` で全ての文字が同じか（1 文字は true、空の文字列は false）が求められます。単語の分け方は `split_words` と同じで、元の文字列は変えない。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#126）
- 🧪 サンプル `examples/captioning.asl` を追加

### 変更

- 🔤 バージョンを `2.22.0` から `2.23.0` に更新（`asl --version` の表示も `asl 2.23.0` になる）

## v2.22.0（2026-12-24）

### 追加

- 📖 辞書の拡充 10（Phase 125）：検索は `keys_at_least_value(dict, しきい値)` / `keys_at_most_value(dict, しきい値)` で値がしきい値以上・以下のキーの一覧が求められます（対象は有限の数値だけの辞書で、しきい値と同じ値のキーも含め、並びは元の順）。抽出は `center_entries(dict)` で中央の組（奇数個なら真ん中の 1 組、偶数個なら真ん中の 2 組。空の辞書はエラー）、`every_nth_entry(dict, 間隔)` で先頭の組から間隔ごとの組（間隔は 1 以上）が得られます。変換は `reverse_range_entries(dict, 開始位置, 終了位置)` で開始位置から終了位置の手前までの組だけの逆順（位置は 0 始まりで範囲外はエラー、空の範囲は写し）、`wrap_values(dict, 前に付ける文字列, 後ろに付ける文字列)` で文字列の値の前後への文字列の追加（付ける文字列は空でもよい）、`negate_values(dict)` / `absolute_values(dict)` / `reciprocal_values(dict)` で数値の符号の反転・絶対値・逆数への変換（対象は有限の数値だけの辞書で、0 の逆数はエラー）ができます。集計は `count_positive_values(dict)` / `count_negative_values(dict)` / `count_zero_values(dict)` で正・負・0 の値の件数（空の辞書は 0）、`average_value_length(dict)` で値の長さの平均（対象は文字列・リスト・辞書の値だけで、空の辞書はエラー）が求められます。元の辞書は変えない。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#125）
- 🧪 サンプル `examples/inventorying.asl` を追加

### 変更

- 📖 バージョンを `2.21.0` から `2.22.0` に更新（`asl --version` の表示も `asl 2.22.0` になる）

## v2.21.0（2026-12-24）

### 追加

- 🧺 リストの拡充 10（Phase 124）：変換は `swap_elements(list, 位置, 位置)` で 2 つの要素の入れ替え、`reverse_range(list, 開始位置, 終了位置)` で範囲の逆順ができます（位置は 0 始まり、終了位置の要素は逆順に含めず、空の範囲は写し）。抽出は `center_elements(list)` で中央の要素が得られます（奇数個なら真ん中の 1 個、偶数個なら真ん中の 2 個のリスト。空のリストはエラー）。集計は `count_inversions(list)` で前の要素が後の要素より大きい組の数が分かります（同じ値は数えない）。抽出は `longest_ascending_run(list)` / `longest_descending_run(list)` で減らない・増えない最も長い連続した部分（同じ値が続く分も含め、同点なら先に現れた方。空のリストは空のリスト）、`split_ascending_runs(list)` / `split_descending_runs(list)` で向きが変わる場所での切り分けができます（境目の要素は新しい組の先頭になる）。集計は `count_ascending_pairs(list)` / `count_descending_pairs(list)` / `count_equal_pairs(list)` で隣り合う組のうち増えている・減っている・同じものの数が分かります（同じ値は増減どちらにも数えない）。変換は `adjacent_sums(list)` / `adjacent_products(list)` で隣り合う数値同士の和・積が得られます（要素が 1 個以下なら空のリスト）。順番を比べるものは数値だけか文字列だけのリストで、有限でない数値は受け付けません。元のリストは変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#124）
- 🧪 サンプル `examples/ordering.asl` を追加

### 変更

- 🧺 バージョンを `2.20.0` から `2.21.0` に更新（`asl --version` の表示も `asl 2.21.0` になる）

## v2.20.0（2026-12-24）

### 追加

- 🔢 整数と割合の拡充 8（Phase 123）：判定は `is_nonagonal_number(整数)` で九角数か（0 と 1 も `true`、負の数は `false`）、`is_decagonal_number(整数)` で十角数か（0 と 1 も `true`、負の数は `false`）、`is_semiprime_number(整数)` で素数 2 つの積である半素数か（4 と 6 は `true`、8 と 30 は `false`。1 以下は `false`、1000000000000 以下）が分かります。数列は `nonagonal_number(整数)` で九角数（0 番目は 0）、`decagonal_number(整数)` で十角数（0 番目は 0）、`square_pyramidal_number(整数)` で四角い底を積み重ねた四角錐数（0 番目は 0）が求められます（いずれも 0 から 1000000 まで）。`jacobsthal_number(整数)` でヤコブスタール数（0 番目は 0、1 番目は 1）、`pell_number(整数)` でペル数（0 番目は 0、1 番目は 1）が求められます（いずれも 0 から 10000 まで）。割合は `ratio_to_basis_points(比)` / `basis_points_to_ratio(ベーシスポイント)` で比とベーシスポイント（比 0.0125 は 125）を変換でき、`basis_points_to_fraction(ベーシスポイント)` でベーシスポイントを約分した `[分子, 分母]` の分数へ直せます（125 は `[1, 80]`）。`fraction_to_per_mille(分子, 分母)` / `fraction_to_basis_points(分子, 分母)` で分数をパーミルやベーシスポイントへ直せます（1/8 は 125‰、1250。分母に 0 は渡せない）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#123）
- 🧪 サンプル `examples/figuring.asl` を追加

### 変更

- 🔢 バージョンを `2.19.0` から `2.20.0` に更新（`asl --version` の表示も `asl 2.20.0` になる）

## v2.19.0（2026-12-24）

### 追加

- 🎲 乱数の拡充 9（Phase 122）：分布は `random_chi(自由度)` でカイ分布（カイ二乗分布の平方根で 0 以上）、`random_log_logistic(形, 尺度)` で対数を取るとロジスティック分布になる 0 以上の分布、`random_birnbaum_saunders(形, 尺度)` で疲労寿命の分布（尺度を中心に 0 より大きい）、`random_raised_cosine(位置, 尺度)` で位置を中心に尺度までの範囲だけに出る山の形の分布、`random_continuous_bernoulli(確率)` で 0 から 1 までの連続値（確率が大きいほど 1 に寄り、確率 0 では 0、1 では 1、0.5 では一様）が得られます。`random_irwin_hall(個数)` で一様な乱数の合計、`random_bates(個数)` でその平均（0 から 1 までで、個数が多いほど 0.5 に寄る）、`random_poisson_binomial(確率のリスト)` で確率の違う試行の成功回数が求められます（個数は 1 から 10000 まで、確率は空でないリストで 1000000 個まで）。抽出は `random_segment(list)` で連続した部分（長さは 0 から残りの要素数まで）、`random_drop_segment(list)` で連続した部分を取り除いた残り、`random_stride(list)` で間隔（1 から要素数まで）と開始位置を選んだ間隔ごとの取り出しができます。変換は `random_reverse_prefix(list)` / `random_reverse_suffix(list)` で先頭・末尾からランダムな長さ（0 から要素数まで）の部分だけの逆順ができます。形は正、尺度は 0 以上で、尺度 0 でも生成器は進めます。元のリストは変えません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#122）
- 🧪 サンプル `examples/sampling.asl` を追加

### 変更

- 🎲 バージョンを `2.18.0` から `2.19.0` に更新（`asl --version` の表示も `asl 2.19.0` になる）

## v2.18.0（2026-12-24）

### 追加

- 📈 統計の拡充 9（Phase 121）：集計は `frequency_table(list)` で値ごとの個数を値の小さい順に `[値, 個数]` の組のリスト、`mode_count(list)` で最頻値の個数が求められます（1 と 1.0 は同じ値として数える）。割合は `percentage_below(list, 境界)` / `percentage_above(list, 境界)` で境界より小さい・大きい値の割合、`percentage_between(list, 下限, 上限)` で下限から上限までに入る値の割合が 0 から 100 の百分率で分かります（境界と等しい値は小さい・大きいには数えず、範囲は両端を含み、下限は上限以下）。変換は `trimmed_values(list, 割合)` で小さい順の両端から割合の分だけ切り取った中央の値、`winsorized_values(list, 割合)` で元の順のまま両端を残る端の値へ寄せた値が得られます（割合は 0 以上 50 未満で、切り取る・寄せる個数は切り捨て）。ばらつきは `rolling_variance(list, 窓の大きさ)` / `rolling_standard_deviation(list, 窓の大きさ)` / `rolling_range(list, 窓の大きさ)` で窓を 1 つずつずらした母集団の分散・標準偏差・範囲（最大 - 最小）、`cumulative_variance(list)` / `cumulative_standard_deviation(list)` で先頭からその位置までの母集団の分散・標準偏差が求められます（窓は 1 以上で要素数以下。累積の最初は 0 で、最後は全体の分散・標準偏差と一致する）。分布は `hoover_index(list)` で均等な分け方にするために移す必要のある割合が分かります（0 以上の数値だけで合計は正。全部同じなら 0、1 つに集まるほど 1 に近づく）。対象は数値だけの空でないリストで、元のリストは並び替わりません。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#121）
- 🧪 サンプル `examples/gauging.asl` を追加

### 変更

- 📈 バージョンを `2.17.0` から `2.18.0` に更新（`asl --version` の表示も `asl 2.18.0` になる）

## v2.17.0（2026-12-24）

### 追加

- 🔐 符号化とハッシュの拡充 8（Phase 120）：チェックサムは `checksum_fnv1a_32(文字列)` / `checksum_fnv1a_64(文字列)` で FNV-1a の 32 ビット版・64 ビット版、`checksum_djb2(文字列)` で djb2（32 ビットに収めた値）が求められます（0 以上の整数で、空の文字列では初期値 2166136261 / 14695981039346656037 / 5381。壊れていないかの確認用で、改ざんの防止には使えない）。`checksum_matches(文字列, 数[, 種類])` の種類には `"fnv1a32"` / `"fnv1a64"` / `"djb2"` も書けます（比べる数は種類ごとの上限まで）。変換は `encode_base32_crockford(文字列)` / `decode_base32_crockford(文字列)` の Crockford Base32 との往復です（見間違えやすい I・L・O・U を除いた 32 文字で 5 ビットずつ書き、埋めの `=` は付けない。復号では小文字も読め、I・L は 1、O は 0 として読み、区切りの `-` は無視する。バイト列にできない長さと末尾の余りビットが 0 でない形は受け付けない）。判定は `is_valid_base32_crockford(文字列)` でその形として読めるかが分かります（中身が文字列として読めるかは見ない）。変換は `encode_base36(文字列)` / `decode_base36(文字列)` の Base36 との往復です（数字と小文字だけを使い、先頭の 0 バイトは 0 の並びとして残す。対象は 4096 バイトまでで、復号では大文字・小文字を区別せず前後の空白だけ取り除く）。判定は `is_valid_base36(文字列)` でその形として読めるかが分かります。変換は `base32_crockford_to_hex(文字列)` / `hex_to_base32_crockford(文字列)` と `base36_to_hex(文字列)` / `hex_to_base36(文字列)` の文字列に戻さない形同士の変換ができます。形の違う入力・文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#120）
- 🧪 サンプル `examples/identifying.asl` を追加

### 変更

- 🔐 バージョンを `2.16.0` から `2.17.0` に更新（`asl --version` の表示も `asl 2.17.0` になる）

## v2.16.0（2026-12-24）

### 追加

- 🔎 正規表現の拡充 8（Phase 119）：判定は `pattern_has_empty_match(文字列, パターン)` で空の部分への一致があるか、`pattern_has_nonempty_match(文字列, パターン)` で空でない一致があるかが分かります。抽出は `pattern_matches_not_containing(文字列, パターン, 部分)` / `pattern_matches_not_starting_with(文字列, パターン, 接頭辞)` / `pattern_matches_not_ending_with(文字列, パターン, 接尾辞)` で部分を含まない・接頭辞で始まらない・接尾辞で終わらない一致だけを取り出せます（空の文字列はどの一致にも合うため結果は空のリスト）。集計は `pattern_count_unique_matches(文字列, パターン)` で重複を除いた一致の種類数（一致が無ければ 0）、`pattern_median_match_length(文字列, パターン)` で一致の長さの中央値（偶数件なら真ん中の 2 件の平均、一致が無ければ 0.0）、`pattern_first_match_length(文字列, パターン)` / `pattern_last_match_length(文字列, パターン)` で最初・最後の一致の長さ（一致が無ければ -1 で、空の部分への一致の 0 と区別する）が求められます。行は `pattern_line_numbers_without_matching(文字列, パターン)` で一致しない行の番号（1 始まり）が分かります（分け方は `split_lines` と同じ）。置換は `pattern_mask_nth(文字列, パターン, 何番目か[, 伏せる文字])` で n 番目（1 始まり）の一致だけを同じ文字数の伏せ字にできます（省略時は `*`、伏せる文字は 1 文字。対象の一致が無ければそのまま）。`pattern_wrap_first_match(文字列, パターン, 前に付ける文字列, 後ろに付ける文字列)` / `pattern_wrap_last_match(文字列, パターン, 前に付ける文字列, 後ろに付ける文字列)` で最初・最後の一致だけを前後から囲めます（空の部分への一致も囲み、一致が無ければそのまま）。指定（`"i"` / `"m"` / `"s"`）は最後の引数に書けますが、マスクで指定を書く場合は伏せる文字も書きます。指定や上限・重いパターンの拒否などの決まりは Phase 27 と同じです。部分・接頭辞・接尾辞・何番目か・伏せる文字・前後に付ける文字列の形の違い、文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#119）
- 🧪 サンプル `examples/screening.asl` を追加

### 変更

- 🔎 バージョンを `2.15.0` から `2.16.0` に更新（`asl --version` の表示も `asl 2.16.0` になる）

## v2.15.0（2026-12-24）

### 追加

- 🧾 データ形式の拡充 8（Phase 118）：変換は `key_values_to_csv(文字列[, 区切り])` / `csv_to_key_values(文字列[, 区切り])` でキーと値の行と CSV、`query_string_to_csv(文字列[, 区切り])` / `csv_to_query_string(文字列[, 区切り])` でクエリ文字列と CSV を行き来できます（CSV の見出しは `key,value` で、組が無い入力も見出しだけの CSV になり、見出しだけの CSV は空の文字列。重なったキー、キーと値の行で使えないキー・値の前後の空白、クエリ文字列で空のキーはエラー）。`ini_to_json_lines(文字列)` / `json_lines_to_ini(文字列)` で INI と JSON Lines を変換できます（1 件は `section`・`key`・`value` の辞書で、キーが無いセクションはキーと値が空の件として残る。余分・不足した項目、文字列でない値、重なったキー、使えないセクション名・キー、値の前後の空白はエラー。空の入力は空の文字列）。抽出は `json_lines_keys(文字列)` で辞書の件のキーを最初に現れた順に重複なく、`markdown_table_header(文字列)` で Markdown 表の見出し行を取り出せます（辞書でない件はエラー、空の JSON Lines は空のリスト）。集計は `count_csv_columns(文字列[, 区切り])` / `count_markdown_table_columns(文字列)` で列数（空の CSV は 0）、`count_ini_sections(文字列)` で INI のセクション数、`count_toml_keys(文字列)` で TOML の一番上のキーの数、`toml_sections(文字列)` で一番上の表の名前を現れた順に取り出せます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#118）
- 🧪 サンプル `examples/cataloguing.asl` を追加

### 変更

- 🧾 バージョンを `2.14.0` から `2.15.0` に更新（`asl --version` の表示も `asl 2.15.0` になる）

## v2.14.0（2026-12-24）

### 追加

- 📁 ファイルとパスの拡充 9（Phase 117）：判定は `has_same_stem(パス, パス)` で最後の名前の芯（拡張子を除いた部分）が同じか、`is_path_descendant(パス, パス)` で 1 つ目が 2 つ目の子孫のパスかが分かります（実在は確かめず `.` や `..` を整理して比べ、大文字・小文字は区別する。自分自身は子孫にならず、絶対パスと相対パスは子孫にならない。ルートと `.` の芯は空の文字列として比べる）、`is_same_size_file(パス, パス)` / `is_same_age_file(パス, パス)` で大きさ・更新日時が同じか（リンク先のファイル同士で比べ、無いものやフォルダはエラー）。変換は `take_last_path_parts(パス, 個数)` で末尾から指定した個数の部分だけの抽出、`drop_path_parts(パス, 個数)` / `drop_last_path_parts(パス, 個数)` で先頭・末尾から指定した個数の部分の取り除き（個数は 0 から部分の数までで、全部取り除くと `.` かルート。絶対パスはルートを保つ。範囲外はエラー）、`slice_path_parts(パス, 開始位置, 終了位置)` で開始位置から終了位置の手前までの部分の抽出（位置はルートを除く 0 始まりで、開始位置は終了位置以下）、`move_path_part(パス, 位置, 位置)` で部分を移した後の位置への移動、`swap_path_parts(パス, 位置, 位置)` で 2 つの部分の入れ替えができます（位置は既存の部分だけ）。集計は `list_nonempty_files([フォルダ])` / `count_nonempty_files([フォルダ])` で直下の空でない通常ファイルの名前の一覧と件数、`median_file_size([フォルダ])` で直下の通常ファイルの大きさの中央値（偶数個なら真ん中の 2 つの平均、ファイルが無ければ 0）が得られます（隠しファイルも含み、リンクと入れ子は数えない。引数なしは作業フォルダ）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#117）
- 🧪 サンプル `examples/drawer.asl` を追加

### 変更

- 📁 バージョンを `2.13.0` から `2.14.0` に更新（`asl --version` の表示も `asl 2.14.0` になる）

## v2.13.0（2026-12-24）

### 追加

- 📅 日付と時刻の拡充 9（Phase 116）：判定は `is_first_day_of_quarter(日付)` / `is_last_day_of_quarter(日付)` で暦の四半期の初め・終わりか、`is_leap_day(日付)` でうるう日（2 月 29 日）かが分かります（時刻は見ない）。計算は `add_decades(日付, 足す数)` で年代（10 年）の加減（足した先にその日が無ければ月末へ寄せ、うるう日はうるう年でない年では2 月末日。日時入力は時刻を保つ。日付の範囲を超える場合はエラー）、`decades_between(日付, 日付)` でまるごとの年代の差（日付部分だけを見て、まるごとでない分は 0 の側へ切り捨てる）が求められます。集計は `days_in_fiscal_quarter(日付)` / `days_remaining_in_fiscal_quarter(日付)` で年度の四半期（4〜6 月・7〜9 月・10〜12 月・翌年 1〜3 月）の日数と終わりまでの残り日数（その日自身は数えず、終わりの日は 0）、`business_days_in_fiscal_quarter(日付)` / `weekend_days_in_fiscal_quarter(日付)` でその営業日と週末の日数（祝日は見ない）、`weekday_count_in_half_year(日付, 曜日番号)` / `weekday_count_in_fiscal_year(日付, 曜日番号)` で半期・年度のその曜日の数（曜日番号は月曜が 1・日曜が 7）が分かります。変換は `start_of_fiscal_half_year(日付)` / `end_of_fiscal_half_year(日付)` で年度の半期（4〜9 月・10〜翌年 3 月）の初めと終わりが得られます（日付だけの入力は日付のまま、日時入力は時刻を保つ）。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#116）
- 🧪 サンプル `examples/decades.asl` を追加

### 変更

- 📅 バージョンを `2.12.0` から `2.13.0` に更新（`asl --version` の表示も `asl 2.13.0` になる）

## v2.12.0（2026-12-24）

### 追加

- 🔤 文字列の拡充 10（Phase 115）：抽出は `take_words(文字列, 単語数)` / `drop_words(文字列, 単語数)` で先頭の単語の取り出しと取り除き（半角空白でつなぎ直す）、`take_lines(文字列, 行数)` / `drop_lines(文字列, 行数)` で先頭の行の取り出しと取り除き（改行でつなぎ直す）ができます（単語は `split_words`、行は `split_lines` と同じ分け方で、個数は 0 以上、ある分より多く指定したらある分だけを返す）。変換は `reverse_lines(文字列)` で行の逆順、`sort_chars(文字列)` で文字コード順の並び替え、`unique_words(文字列)` で重複のない単語のリスト、`unique_chars(文字列)` で重複のない文字の文字列が得られます（どちらも最初に現れた順で、大文字小文字は区別する）。集計は `longest_line(文字列)` / `shortest_line(文字列)` で最長・最短の行（同じ長さは先に現れたもの、行が無ければ空の文字列）、`line_lengths(文字列)` / `word_lengths(文字列)` で各行・各単語の文字数のリスト（行・単語が無ければ空のリスト）、`count_unique_words(文字列)` で単語の種類数（大文字小文字は区別し、単語が無ければ 0）が求められます。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#115）
- 🧪 サンプル `examples/proofreading.asl` を追加

### 変更

- 🔤 バージョンを `2.11.0` から `2.12.0` に更新（`asl --version` の表示も `asl 2.12.0` になる）

## v2.11.0（2026-12-24）

### 追加

- 📖 辞書の拡充 9（Phase 114）：抽出は `slice_entries(dict, 開始位置, 終了位置)` で開始位置から終了位置の手前までの組、`split_entries(dict, 位置)` で位置の組を後ろ側に入れた 2 つの辞書、`chunk_entries(dict, 大きさ)` で指定した大きさずつに分けた辞書のリストが得られます（位置は 0 始まりで範囲外はエラー、大きさは 1 以上、空の辞書の分割は空のリスト）。検索は `keys_above_value(dict, しきい値)` / `keys_below_value(dict, しきい値)` で値がしきい値より大きい・小さいキーの一覧が求められます（対象は有限の数値だけの辞書で、しきい値と同じ値のキーは含めず、並びは元の順）。変換は `remove_empty_values(dict)` で空の文字列・リスト・辞書の組の取り除き（0 と `false` は残す）、`fill_missing_keys(dict, キー, 値)` でキーの並びにあって辞書に無いキーだけを書いた順に末尾へ追加（重なった指定は 1 回分）、`group_keys_by_type(dict)` で型ごとのキー集め（型は `type_of` と同じ日本語の名前で最初に現れた順、空の辞書は空の辞書）、`increment_values(dict, 足す数)` で数値の全部への加算（対象は有限の数値だけの辞書で、足す数も有限の数値）ができます。集計は `value_length_counts(dict)` で値の長さごとの件数（長さの文字列表現をキーにして短い順、空の辞書は空の辞書）、`total_value_length(dict)` で値の長さの合計（空の辞書は 0）、`longest_value_key(dict)` / `shortest_value_key(dict)` で値が最長・最短のキー（対象は文字列・リスト・辞書の値だけで、同じ長さは先に現れたもの、空の辞書はエラー）が求められます。元の辞書は変えない。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#114）
- 🧪 サンプル `examples/stocktaking.asl` を追加

### 変更

- 📖 バージョンを `2.10.0` から `2.11.0` に更新（`asl --version` の表示も `asl 2.11.0` になる）

## v2.10.0（2026-12-24）

### 追加

- 🧺 リストの拡充 9（Phase 113）：抽出は `take_at_indices(list, 位置)` で位置の並びに書いた順のまま（重なった位置はその回数だけ）取り出せます。変換は `drop_at_indices(list, 位置)` で指定した位置の取り除き、`replace_at_indices(list, 位置, 値)` で指定した位置だけの置き換え（重なった位置は 1 回分）、`move_element(list, 位置, 位置)` で要素を移した後の位置への移動、`remove_values(list, 値)` / `keep_values(list, 値)` で値の並びに含まれる要素の取り除きと残しができます。集計は `count_runs(list)` で連続した同じ値の件数（空のリストは 0）、`longest_run_length(list)` / `shortest_run_length(list)` で連続の最長・最短（空のリストはエラー）、`most_common_values(list)` / `least_common_values(list)` で最も多い・少ない個数の値を同点も含めて全部（現れた順。空のリストはエラー）が求められます。変換は `zip_longest_lists(list, list, 値)` で長い方に合わせた対応付け（足りない側は埋める値）、`transpose_padded(list, 値)` で行の長さがそろっていなくても一番長い行に合わせて埋めた転置ができます（行がリストでなければエラー、結果は 1000000 個まで）。位置は 0 始まりで範囲外はエラー。値の比べ方は `==` と同じ（1 と 1.0 は同じ、1 と `true` は別で、入れ子のリスト・辞書も中身で比べる）。元のリストは変えない。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#113）
- 🧪 サンプル `examples/reshuffling.asl` を追加

### 変更

- 🧺 バージョンを `2.9.0` から `2.10.0` に更新（`asl --version` の表示も `asl 2.10.0` になる）

## v2.9.0（2026-12-24）

### 追加

- 🔢 整数と割合の拡充 7（Phase 112）：判定は `is_heptagonal_number(整数)` で七角数か（0 と 1 も `true`、負の数は `false`）、`is_octagonal_number(整数)` で八角数か（0 と 1 も `true`、負の数は `false`）、`is_sphenic_number(整数)` で異なる 3 つの素数の積である楔数か（30 は `true`、60 は `false`。0 以下は `false`、1000000000000 以下）が分かります。数列は `heptagonal_number(整数)` で七角数（0 番目は 0）、`octagonal_number(整数)` で八角数（0 番目は 0）、`tetrahedral_number(整数)` で三角数を積み重ねた四面体数（0 番目は 0）、`lazy_caterer_number(整数)` で円を直線で切ったときの最大の分け数（切らないときは 1）、`cake_number(整数)` で球を平面で切ったときの最大の分け数（切らないときは 1）が求められます（いずれも 0 から 1000000 まで）。割合は `percent_to_basis_points(割合)` / `basis_points_to_percent(ベーシスポイント)` で割合とベーシスポイント（1% の 100 分の 1。1.25% は 125）、`ratio_to_per_mille(比)` / `per_mille_to_ratio(パーミル)` で比とパーミル（比 0.125 は 125‰）を変換でき、`per_mille_to_fraction(パーミル)` でパーミルを約分した `[分子, 分母]` の分数へ直せます（125‰ は `[1, 8]`）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#112）
- 🧪 サンプル `examples/slicing.asl` を追加

### 変更

- 🔢 バージョンを `2.8.0` から `2.9.0` に更新（`asl --version` の表示も `asl 2.9.0` になる）

## v2.8.0（2026-12-24）

### 追加

- 🎲 乱数の拡充 8（Phase 111）：分布は `random_erlang(形, 尺度)` で指数分布を整数回足した待ち時間（形は 1 から 10000 までの整数）、`random_inverse_gamma(形, 尺度)` でガンマ分布の逆数、`random_lomax(形, 尺度)` で 0 以上でまれに大きな値、`random_hypsecant(位置, 尺度)` で位置を中心に対称で裾の重い分布、`random_half_logistic(尺度)` でロジスティック分布の絶対値、`random_reciprocal(下限, 上限)` で対数を取ると一様になる分布（下限は 0 より大きく、下限と上限が同じならその値）が求められます（尺度は 0 以上で、0 でも生成器は進みます）。回数は `random_skellam(平均, 平均)` で 2 つのポアソン分布の差である正にも負にもなる整数（平均はどちらも 0 から 100 まで）、`random_sibuya(θ)` で 1 以上の整数（θ は 0 より大きく 1 以下で、1 なら常に 1）が求められます。抽出は `random_prefix(list)` / `random_suffix(list)` で先頭・末尾からランダムな長さの部分、`random_extract(list, 個数)` で重複なしで取り出した分と残りの組（取り出した分は引いた順、残りは元の順序）、`random_remove_many(list, 個数)` で指定した個数を取り除いた残りが得られます。並び替えは `random_rotate_segment(list)` で連続した部分だけを回転できます。元のリストは変わりません。範囲外の指定や形の違う入力・引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#111）
- 🧪 サンプル `examples/picking.asl` を追加

### 変更

- 🔢 バージョンを `2.7.0` から `2.8.0` に更新（`asl --version` の表示も `asl 2.8.0` になる）

## v2.7.0（2026-12-24）

### 追加

- 📈 統計の拡充 8（Phase 110）：平均は `power_mean(list, 指数)` でべき平均（指数 1 で相加平均、2 で二乗平均平方根、-1 で調和平均、0 で幾何平均。0 以上の数値だけが対象で、指数が 0 以下なら 0 を含められない）、`contraharmonic_mean(list)` で二乗和を合計で割る平均（0 以上の数値だけで合計は正。大きい値に引っ張られる）、`interquartile_mean(list)` で小さい順の両端 4 分の 1 ずつ（切り捨て）を取り除いた中央の平均、`olympic_mean(list)` で最小値と最大値を 1 つずつ取り除いた平均（3 個以上が必要）が求められます。分布は `octiles(list)` で12.5% 刻みの八分位数 7 個（`percentile` と同じ線形補間）、`interdecile_range(list)` で第 1・第 9 十分位数の差である中央 80% の幅、`kelly_skewness(list)` で十分位数から求める歪み（-1 から 1。正なら右に裾が長く、幅が 0 ならエラー）、`moors_kurtosis(list)` で八分位数から求める尖り（正規分布では約 1.23 で、大きいほど裾が重い。四分位範囲が 0 ならエラー）が分かります。集計は `cumulative_frequencies(list)` で値ごとの累積割合を値の小さい順に `[値, その値以下の割合]` の組のリストで返し（最後は 1）、`lorenz_curve(list)` で小さい順の人数の割合と合計の割合の組のリストが得られます（0 以上の数値だけで合計は正。偏りが無いほど対角線に近づく）。2 つの集まりの比較は `kolmogorov_smirnov_statistic(list, list)` で累積割合の差の最大（0 から 1）、`wasserstein_distance(list, list)` で累積割合の差を値の幅で積み上げた距離（同じ分布ならどちらも 0。長さは違っていてもよい）、`common_language_effect_size(list, list)` で1 つ目から選んだ値が 2 つ目より大きい割合（同じ値は半分と数え、0 から 1）が求められます。対象は数値だけの空でないリストで、元のリストは並び替わりません。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#110）
- 🧪 サンプル `examples/appraising.asl` を追加

### 変更

- 🔢 バージョンを `2.6.0` から `2.7.0` に更新（`asl --version` の表示も `asl 2.7.0` になる）

## v2.6.0（2026-12-24）

### 追加

- 🔐 符号化とハッシュの拡充 7（Phase 109）：照合は `hash_shake128(文字列[, バイト数])` / `hash_shake256(文字列[, バイト数])` で出力の長さを指定できるハッシュが求められます（バイト数は 1 から 512 までで省略時は 32、結果はその 2 倍の桁数の小文字 16 進数。短い出力は長い出力の先頭と一致します）。鍵付きは `hmac_blake2s(文字列, 鍵)` で 64 桁、`hmac_blake2b(文字列, 鍵)` で 128 桁が求められ、`hmac_matches(文字列, 鍵, 値[, 方式])` の方式には `"blake2s"` / `"blake2b"` も書けます（空の鍵、方式の書き違い、桁数の合わない値はエラー）。変換は `encode_base45(文字列)` / `decode_base45(文字列)` の Base45 との往復です（QR コード向けの 45 文字を使い、2 バイトを 3 文字・余った 1 バイトを 2 文字にする。空白も使う文字の 1 つなので復号では前後の空白を取り除かず、組の値が収まらない形と 1 文字だけ余る形は受け付けない）。判定は `is_valid_base45(文字列)` でその形として読めるかが分かります（中身が文字列として読めるかは見ない）。変換は `encode_base62(文字列)` / `decode_base62(文字列)` の Base62 との往復です（数字・大文字・小文字だけを使い、先頭の 0 バイトは 0 の並びとして残す。対象は 4096 バイトまでで、復号では前後の空白だけ取り除く）。判定は `is_valid_base62(文字列)` でその形として読めるかが分かります。変換は `base45_to_hex(文字列)` / `hex_to_base45(文字列)` と `base62_to_hex(文字列)` / `hex_to_base62(文字列)` の文字列に戻さない形同士の変換ができます。形の違う入力・文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#109）
- 🧪 サンプル `examples/tagging.asl` を追加

### 変更

- 🔢 バージョンを `2.5.0` から `2.6.0` に更新（`asl --version` の表示も `asl 2.6.0` になる）

## v2.5.0（2026-12-24）

### 追加

- 🔎 正規表現の拡充 7（Phase 108）：判定は `pattern_matches_are_unique(文字列, パターン)` で一致に重複が無いか、`pattern_all_matches_same(文字列, パターン)` で一致が全部同じかが分かります（一致が 0 件・1 件でもどちらも `true`）。抽出は `pattern_longest_matches(文字列, パターン)` / `pattern_shortest_matches(文字列, パターン)` で最長・最短の一致の全件（同点は現れた順で重複も残し、一致が無ければ空のリスト）、`pattern_matches_of_length(文字列, パターン, 長さ)` で長さがちょうど合う一致（長さは 0 以上）、`pattern_matches_containing(文字列, パターン, 部分)` / `pattern_matches_starting_with(文字列, パターン, 接頭辞)` / `pattern_matches_ending_with(文字列, パターン, 接尾辞)` で部分を含む・接頭辞で始まる・接尾辞で終わる一致だけを取り出せます（空の文字列はどの一致にも合います）。置換は `pattern_mask_first(文字列, パターン[, 伏せる文字])` / `pattern_mask_last(文字列, パターン[, 伏せる文字])` で最初・最後の一致だけを同じ文字数の伏せ字にできます（省略時は `*`、伏せる文字は 1 文字。一致が無ければそのまま）。行は `pattern_remove_lines_without_matching(文字列, パターン)` で一致しない行を取り除き、`pattern_line_numbers_matching(文字列, パターン)` で一致する行の番号（1 始まり）が分かります（分け方は `split_lines` と同じ）。集計は `pattern_average_match_length(文字列, パターン)` で一致の長さの平均が求められます（一致が無ければ 0.0）。指定（`"i"` / `"m"` / `"s"`）は最後の引数に書けますが、マスクで指定を書く場合は伏せる文字も書きます。指定や上限・重いパターンの拒否などの決まりは Phase 27 と同じです。長さ・部分・接頭辞・接尾辞・伏せる文字の形の違い、文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#108）
- 🧪 サンプル `examples/sifting.asl` を追加

### 変更

- 🔢 バージョンを `2.4.0` から `2.5.0` に更新（`asl --version` の表示も `asl 2.5.0` になる）

## v2.4.0（2026-12-24）

### 追加

- 🧾 データ形式の拡充 7（Phase 107）：変換は `csv_to_json_lines(文字列[, 区切り])` / `json_lines_to_csv(文字列[, 区切り])` で CSV と JSON Lines、`markdown_table_to_json_lines(文字列)` / `json_lines_to_markdown_table(文字列)` で Markdown 表と JSON Lines を行き来できます（表からは見出し行を使う辞書のJSON Lines になり、値は文字列のまま。JSON Lines から表は辞書だけか行のリストだけの要素を受け付け、空の入力は空の文字列。見出しだけの表も空の文字列）。`ini_to_csv(文字列[, 区切り])` / `csv_to_ini(文字列[, 区切り])` で INI と CSV を変換できます（CSV の見出しは `section,key,value` で、キーが無いセクションはキーと値が空の行として残る。重なったキー、使えないセクション名・キー、値の前後の空白はエラー。見出しだけの CSV は空の文字列）。整形は `reverse_json_lines(文字列)` で JSON Lines の件の逆順、`reverse_key_values(文字列)` でキーと値の行の組の逆順（コメントと空行は取り除く）、`reverse_query_string(文字列)` でクエリ文字列の組の逆順ができます。集計は `count_json_lines(文字列)` で JSON Lines の件数（空行は数えず、空の文字列は 0）、`count_ini_keys(文字列)` で INI のキーの総数、`ini_key_counts(文字列)` でセクションごとのキー数の辞書（キーが無いセクションは 0、空の INI は空の辞書）、`toml_keys(文字列)` で TOML の一番上のキーを現れた順に取り出せます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#107）
- 🧪 サンプル `examples/registering.asl` を追加

### 変更

- 🔢 バージョンを `2.3.0` から `2.4.0` に更新（`asl --version` の表示も `asl 2.4.0` になる）

## v2.3.0（2026-12-24）

### 追加

- 📁 ファイルとパスの拡充 8（Phase 106）：判定は `is_older_file(パス, パス)` / `is_smaller_file(パス, パス)` で 1 つ目が 2 つ目より古い・小さいか（リンク先のファイル同士で比べ、同じなら `false`。無いものやフォルダはエラー）、`has_same_name(パス, パス)` で最後の名前が同じか、`is_path_ancestor(パス, パス)` で1 つ目が 2 つ目の祖先のフォルダかが分かります（実在は確かめず `.` や `..` を整理して比べ、大文字・小文字は区別する。自分自身は祖先にならず、絶対パスと相対パスは祖先にならない。ルートと `.` の名前は空の文字列として比べる）。変換は `path_part(パス, 位置)` でルートを除く 0 始まりの位置の部分の取り出し、`drop_first_path_part(パス)` / `drop_last_path_part(パス)` で先頭・末尾の部分の取り除き（唯一の部分を取り除くと `.`、ルート直下の部分を取り除くとルートになり、取り除ける部分が無ければエラー）、`reverse_path_parts(パス)` で部分の逆順、`take_path_parts(パス, 個数)` で先頭から指定した個数の部分だけの抽出ができます（個数は 0 から部分の数までで、0 なら `.` かルート。範囲外はエラー）。集計は `list_empty_files([フォルダ])` / `count_empty_files([フォルダ])` で直下の空の通常ファイルの名前の一覧と件数、`average_file_size([フォルダ])` で直下の通常ファイルの大きさの平均（ファイルが無ければ 0）、`extension_total_sizes([フォルダ])` で拡張子ごとの大きさの合計の辞書が得られます（隠しファイルも含み、リンクと入れ子は数えない。キーは点なしの拡張子で大文字・小文字は区別し、拡張子が無いものは空の文字列に数える。キーは文字コード順。引数なしは作業フォルダ）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#106）
- 🧪 サンプル `examples/cubby.asl` を追加

### 変更

- 🔢 バージョンを `2.2.0` から `2.3.0` に更新（`asl --version` の表示も `asl 2.3.0` になる）

## v2.2.0（2026-12-24）

### 追加

- 📅 日付と時刻の拡充 8（Phase 105）：判定は `is_first_day_of_year(日付)` / `is_last_day_of_year(日付)` で年の初め・終わりか、`is_same_time(日時, 日時)` で同じ時刻か（日付は見ず、日付だけの入力はその日の 0 時）が分かります。計算は `add_half_years(日付, 足す数)` で半期（6 か月）の加減（足した先にその日が無ければ月末へ寄せ、日時入力は時刻を保つ。日付の範囲を超える場合はエラー）、`half_years_between(日付, 日付)` でまるごとの半期の差（日付部分だけを見て、まるごとでない分は 0 の側へ切り捨てる）、`days_remaining_in_week(日付)` で日曜までの残り日数（その日自身は数えず、日曜は 0）が求められます。集計は `business_days_in_half_year(日付)` / `weekend_days_in_half_year(日付)` で半期の土日を除く営業日と土日の日数、`business_days_in_fiscal_year(日付)` / `weekend_days_in_fiscal_year(日付)` で 4 月始まりの年度の営業日と週末の日数（祝日は見ない）、`weekday_count_in_quarter(日付, 曜日番号)` で四半期のその曜日の数（曜日番号は月曜が 1・日曜が 7）が分かります。変換は `start_of_fiscal_quarter(日付)` / `end_of_fiscal_quarter(日付)` で年度の四半期（4〜6 月・7〜9 月・10〜12 月・翌年 1〜3 月）の初めと終わりが得られます（日付だけの入力は日付のまま、日時入力は時刻を保つ）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#105）
- 🧪 サンプル `examples/semester.asl` を追加

### 変更

- 🔢 バージョンを `2.1.0` から `2.2.0` に更新（`asl --version` の表示も `asl 2.2.0` になる）

## v2.1.0（2026-12-24）

### 追加

- 🔤 文字列の拡充 9（Phase 104）：検索は `find_any(文字列, 候補)` / `find_last_any(文字列, 候補)` で候補のどれかが現れる最初・最後の位置（添字と同じ 0 始まり、無ければ -1、最後の位置は重なる出現も数える）、`count_any(文字列, 候補)` で左から重ならないように数えた出現回数が求められます。変換は `replace_any(文字列, 候補, 置き換え)` で候補のどれかに合う部分の全部の置き換え、`remove_any(文字列, 候補)` でその取り除き、`split_any(文字列, 候補)` で候補のどれかを区切りにした分割（区切りの前後の空の要素も残す）ができます。候補は空でない文字列のリストで、重複は 1 つに数え、同じ位置では一番長い候補を優先します。候補が空のリストなら位置は -1、回数は 0、置き換えと取り除きはそのまま、分割は全体が 1 つの要素です。`trim_chars(文字列, 文字)` / `trim_left_chars(文字列, 文字)` / `trim_right_chars(文字列, 文字)` で指定した文字のどれかである間だけ先頭・末尾から取り除けます（文字が空の文字列ならそのまま）。`hiragana_to_katakana(文字列)` / `katakana_to_hiragana(文字列)` でひらがなとカタカナを変換でき、長音符・漢字・英字などはそのまま残ります。判定は `is_hiragana(文字列)` / `is_katakana(文字列)` で全ての文字がひらがな・カタカナだけかが分かります（長音符と中黒はどちらでもなく、空の文字列は `false`）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#104）
- 🧪 サンプル `examples/kana.asl` を追加

### 変更

- 🔢 バージョンを `2.0.0` から `2.1.0` に更新（`asl --version` の表示も `asl 2.1.0` になる）

## v2.0.0（2026-12-24）

### 追加

- 📖 辞書の拡充 8（Phase 103）：検索は `keys_starting_with(dict, 接頭辞)` / `keys_ending_with(dict, 接尾辞)` / `keys_containing(dict, 部分)` で合うキーの一覧が求められます（空の文字列なら全てのキー、並びは元の順）。変換は `rename_key(dict, キー, 新しい名前)` で 1 キーの改名（並びは元の位置のまま、無いキーと改名先の重なりはエラー、同じ名前は写しのまま）、`put_if_absent(dict, キー, 値)` で無いキーだけを末尾に追加（既にあるキーはそのまま）、`replace_dict_value(dict, 値, 新しい値)` で合う値の全部の置き換え（合う値が無ければ写しのまま）、`drop_type(dict, 型)` で型の合う組の除外（型は `type_of` と同じ日本語の名前）、`sort_dict_by_value_length(dict[, 向き])` で値の長さでの並び替え（対象は文字列・リスト・辞書の値だけで、向きは省略・`"asc"` が短い順、`"desc"` が長い順で、同じ長さは元の順）ができます。集計は `key_length_counts(dict)` でキー長ごとの件数（長さの文字列表現をキーにして短い順、空の辞書は空の辞書）、`longest_key(dict)` / `shortest_key(dict)` で最長・最短のキー（同じ長さは先に現れたもの、空の辞書はエラー）、`sum_squares_values(dict)` で値の二乗和（空の辞書は 0）、`root_mean_square_values(dict)` で二乗平均平方根（対象は有限の数値だけの空でない辞書）が求められます。値の比べ方は `==` と同じ（1 と 1.0 は同じ、1 と `true` は別で、入れ子も中身で比べる）。元の辞書は変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#103）
- 🧪 サンプル `examples/indexing.asl` を追加

### 変更

- 🔢 バージョンを `1.99.0` から `2.0.0` に更新（`asl --version` の表示も `asl 2.0.0` になる）

## v1.99.0（2026-12-24）

### 追加

- 🧺 リストの拡充 8（Phase 102）：検索と置き換えは `remove_last_value(list, 値)` で最後に現れる値の取り除き、`replace_first_value(list, 値, 新しい値)` / `replace_last_value(list, 値, 新しい値)` で最初・最後に現れる値だけの置き換えができます（値が無ければエラー）。変換は `trim_start_value(list, 値)` / `trim_end_value(list, 値)` で先頭・末尾に続く同じ値の取り除き（途中の同じ値は残り、値が無ければ写しをそのまま返す）、`group_consecutive(list)` で隣り合う同じ値の組分け、`split_into(list, 個数)` で順序を保ったまま大きさの差が 1 以下になる均等な切り分け（個数は 1 から 10000 までで、要素数より多ければ空のかたまりもできる）、`windows_with_step(list, 大きさ, 間隔)` で間隔を空けた窓（大きさ・間隔は 1 以上で、要素数が足りる窓だけを返す）ができます。集計は `run_lengths(list)` / `run_values(list)` で連続した同じ値の長さと値（空のリストは空のリスト）、`count_common(list, list)` で両方に現れる種類の件数（重複は 1 つに数える）が求められます。判定は `is_subset(list, list)` で 1 つ目の種類が全部2 つ目に含まれるか、`is_disjoint(list, list)` で共通する種類が無いかが分かります（空のリストは包含され、共通なし）。値の比べ方は `==` と同じ（1 と 1.0 は同じ、1 と `true` は別で、入れ子のリスト・辞書も中身で比べる）。元のリストは変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#102）
- 🧪 サンプル `examples/bundling.asl` を追加

### 変更

- 🔢 バージョンを `1.98.0` から `1.99.0` に更新（`asl --version` の表示も `asl 1.99.0` になる）

## v1.98.0（2026-12-24）

### 追加

- 🔢 整数と割合の拡充 6（Phase 101）：判定は `is_pentagonal_number(整数)` で五角数か（0 と 1 も `true`、負の数は `false`）、`is_hexagonal_number(整数)` で六角数か（0 と 1 も `true`、負の数は `false`）、`is_pronic_number(整数)` で連続する 2 整数の積か（0 も `true`、負の数は `false`）が分かります。数列は `pentagonal_number(整数)` で五角数（0 番目は 0、0 から 1000000 まで）、`hexagonal_number(整数)` で六角数（0 番目は 0、0 から 1000000 まで）、`lucas_number(整数)` でリュカ数（0 番目は 2、1 番目は 1、0 から 10000 まで）、`bell_number(整数)` で集合の分け方の総数であるベル数（0 は 1 通り、0 から 200 まで）、`derangement_count(整数)` で元の位置に 1 つも残らない並べ替えの数（0 は 1 通り、1 は 0 通り、0 から 1000 まで）が求められます。割合と分数は `subtract_fractions(分子, 分母, 分子, 分母)` / `divide_fractions(分子, 分母, 分子, 分母)` で分数の差と商を約分した `[分子, 分母]` のリストで返し（分母は正にそろえ、分母と割る分数の分子に 0 は渡せない）、`compare_fractions(分子, 分母, 分子, 分母)` で分数の大小を -1 / 0 / 1 で返し、`percent_to_per_mille(割合)` / `per_mille_to_percent(パーミル)` で割合とパーミル（1000 分率）を変換できます（12.5% は 125‰）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#101）
- 🧪 サンプル `examples/figurate.asl` を追加

### 変更

- 🔢 バージョンを `1.97.0` から `1.98.0` に更新（`asl --version` の表示も `asl 1.98.0` になる）

## v1.97.0（2026-12-24）

### 追加

- 🎲 乱数の拡充 7（Phase 100）：分布は `random_kumaraswamy(α, β)` で 0 以上 1 未満のベータ分布に似た形、`random_arcsine(下限, 上限)` で両端に寄りやすい分布（下限と上限が同じならその値）、`random_wigner_semicircle(半径)` で -半径 から半径 まで中央に寄る半円の形、`random_truncated_normal(平均, 標準偏差, 下限, 上限)` で正規分布を下限から上限の範囲だけに切り取った値が得られます（α・β・標準偏差は正、半径は 0 以上、下限は上限より小さい数値。半径 0 でも生成器は進める）。整数の分布は `random_yule_simon(形)` で小さい値ほど出やすい 1 以上の整数（形は正）、`random_borel(平均)` で平均が大きいほど大きな値が出やすい 1 以上の整数（平均は 0 以上 1 未満で、0 なら常に 1）、`random_beta_binomial(回数, α, β)` で成功確率そのものをベータ分布で決める回数（回数は 0 から 1000000 まで、α・βは正）、`random_zero_inflated_poisson(確率, 平均)` で確率の分だけ余分に 0 が出るポアソン分布の回数（確率は 0 から 1 まで、平均は 0 から 100 まで）が得られます。抽出・並び替えは `random_window(list, 大きさ)` で連続した部分の写し（大きさは 0 以上で要素数以下）、`random_chunks(list, 個数)` で順序を保ったまま指定した個数への切り分け（空のかたまりもあり得る。個数は 1 から 10000 まで）、`random_replace(list, 値)` で 1 つの要素の置き換え、`random_duplicate(list)` で 1 つの要素のすぐ後ろへの複製（どちらも空のリストはエラー）、`random_shuffle_segment(list)` で連続した部分だけの並び替え（要素が 2 個未満なら写しをそのまま返す）ができます。元のリストは変わりません。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#100）
- 🧪 サンプル `examples/tossing.asl` を追加

### 変更

- 🔢 バージョンを `1.96.0` から `1.97.0` に更新（`asl --version` の表示も `asl 1.97.0` になる）

## v1.96.0（2026-12-24）

### 追加

- 📈 統計の拡充 7（Phase 99）：集計は `rolling_sum(list, 窓の大きさ)` / `rolling_minimum(list, 窓の大きさ)` / `rolling_maximum(list, 窓の大きさ)` / `rolling_median(list, 窓の大きさ)` で窓を 1 つずつずらした合計・最小・最大・中央値のリスト（個数は要素数 - 窓の大きさ + 1。窓は 1 以上で要素数以下、中央値は `percentile` と同じ線形補間）、`quantiles(list, 分ける数)` で小さい順に等分する境目の値（分ける数は 2 から 10000 までで、2 なら中央値だけ、4 なら四分位数と同じ 3 個）が求められます。分布は `min_max_normalize(list)` で最小値を 0・最大値を 1 にそろえた並び（一定の値だけなら全部 0）、`robust_z_scores(list)` で中央値を 0・中央絶対偏差の 1.4826 倍を 1 にそろえた外れ値に強い標準化（一定の値だけなら全部 0、中央絶対偏差が 0 で値にばらつきがあればエラー）、`quartile_coefficient_of_dispersion(list)` で四分位範囲を第 1・第 3 四分位数の合計で割った散らばり（0 以上の数値だけ。0 から 1 の範囲で、第 1・第 3 四分位数がどちらも 0 ならエラー）、`mean_difference(list)` で全ての組の差の絶対値の平均（同じ要素同士の 0 も数え、一定の値だけなら 0。組の数は 1000000 まで）、`weighted_median(list, 重み)` で小さい順に重みを積み上げて合計の半分へ初めて届いた値（重みは 0 以上・合計は正・値と同じ長さ。重み 0 の値は届くきっかけにならず、重みが全部同じで偶数個なら小さい方の真ん中）が分かります。2 つのリストの関係は `chebyshev_distance(list, list)` で位置ごとの差の絶対値のうち一番大きいもの、`minkowski_distance(list, list, 指数)` で差の絶対値を指数乗して合計し指数乗根を取った距離（指数は 1 以上の有限の数値。1 で `manhattan_distance`、2 で `euclidean_distance` と一致し、大きくするほど `chebyshev_distance` に近づく。同じ長さが必要）、`theil_sen_slope(list, list)` で 2 点ずつの組から求めた傾きの中央値（1 つ目が横軸、2 つ目が縦軸。横軸が同じ組は数えず、全部同じならエラー。組の数は 1000000 まで）、`gamma_correlation(list, list)` で同点の組を数えない順位相関（-1 から 1。同点でない組が無ければエラー。組の数は 1000000 まで）が得られます。対象は数値だけの空でないリストで、元のリストは並び替わりません。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#99）
- 🧪 サンプル `examples/surveying.asl` を追加

### 変更

- 🔢 バージョンを `1.95.0` から `1.96.0` に更新（`asl --version` の表示も `asl 1.96.0` になる）

## v1.95.0（2026-12-24）

### 追加

- 🔐 符号化とハッシュの拡充 6（Phase 98）：照合は `hmac_sha3_224(文字列, 鍵)` で 56 桁、`hmac_sha3_384(文字列, 鍵)` で 96 桁、`hmac_sha512_224(文字列, 鍵)` で 56 桁、`hmac_sha512_256(文字列, 鍵)` で 64 桁の鍵付きハッシュが求められ、`hmac_matches(文字列, 鍵, 値[, 方式])` の方式には `"sha3_224"` / `"sha3_384"` / `"sha512_224"` / `"sha512_256"` も書けます（空の鍵、方式の書き違い、桁数の合わない値はエラー）。変換は `encode_base58(文字列)` / `decode_base58(文字列)` の Base58 との往復です（見間違えやすい 0・O・I・l を除いた 58 文字を使い、先頭の 0 バイトは 1 の並びとして残す。対象は 4096 バイトまでで、復号では前後の空白だけ取り除く）。判定は `is_valid_base58(文字列)` でその形として読めるかが分かります（中身が文字列として読めるかは見ない）。変換は `encode_z85(文字列)` / `decode_z85(文字列)` の Z85 との往復です（4 バイトを 5 文字にし、引用符とバックスラッシュを含まない 85 文字を使う。対象のバイト列は 4 の倍数で、復号では長さが 5 の倍数で値が 4 バイトに収まる形だけを受け付け、前後の空白だけ取り除く）。判定は `is_valid_z85(文字列)` でその形として読めるかが分かります。変換は `base58_to_hex(文字列)` / `hex_to_base58(文字列)` と `z85_to_hex(文字列)` / `hex_to_z85(文字列)` の文字列に戻さない形同士の変換ができます。形の違う入力・文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#98）
- 🧪 サンプル `examples/transcribing.asl` を追加

### 変更

- 🔢 バージョンを `1.94.0` から `1.95.0` に更新（`asl --version` の表示も `asl 1.95.0` になる）

## v1.94.0（2026-12-24）

### 追加

- 🔎 正規表現の拡充 6（Phase 97）：判定は `pattern_has_at_least(文字列, パターン, 件数)` / `pattern_has_at_most(文字列, パターン, 件数)` / `pattern_has_exactly(文字列, パターン, 件数)` で一致の件数が指定以上・以下・ちょうどかを確かめられます（件数は 0 以上）。抽出は `pattern_sort_matches(文字列, パターン)` で一致を文字コード順に並び替え、`pattern_reverse_matches(文字列, パターン)` で現れた順の逆にし、`pattern_matches_min_length(文字列, パターン, 長さ)` / `pattern_matches_max_length(文字列, パターン, 長さ)` で長さが指定以上・以下の一致だけを取り出せます（長さは 0 以上で両端を含む）。`pattern_gaps(文字列, パターン)` / `pattern_gap_lengths(文字列, パターン)` で一致と一致の間の部分とその長さ（最初と最後の外側は含めず、一致が 1 件以下なら空のリスト）、`pattern_before_last(文字列, パターン)` / `pattern_after_last(文字列, パターン)` で最後の一致の前・後ろが得られます（一致が無ければ前は文字列全体、後ろは空の文字列）。グループは `pattern_named_group_all(文字列, パターン, 名前)` で全ての一致の名前付きグループを順に取り出せます（一致しなかった任意のグループは空の文字列、無い名前はエラー）。行は `pattern_remove_lines_matching(文字列, パターン)` で一致する行を取り除けます（分け方は `split_lines` と同じ）。指定（`"i"` / `"m"` / `"s"`）は最後の引数に書けます。指定や上限・重いパターンの拒否などの決まりは Phase 27 と同じです。件数・長さ・グループの形の違い、無いグループ、文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#97）
- 🧪 サンプル `examples/filtering.asl` を追加

### 変更

- 🔢 バージョンを `1.93.0` から `1.94.0` に更新（`asl --version` の表示も `asl 1.94.0` になる）

## v1.93.0（2026-12-24）

### 追加

- 🧾 データ形式の拡充 6（Phase 96）：変換は `ini_to_toml(文字列)` / `toml_to_ini(文字列)` で INI と TOML を行き来できます（INI の値は文字列のまま。TOML から INI は表だけを受け付け、値は文字列・数値・真偽値だけで、入れ子・リスト・表の外の値はエラー）。`query_string_to_key_values(文字列)` / `key_values_to_query_string(文字列)` でクエリ文字列とキーと値の行を変換できます（キーと値の行では値の前後の空白が失われるため、その形はエラー）。整形は `format_key_values(文字列)` で順序を保ってコメントと空行を取り除き、`format_json_lines(文字列)` / `sort_json_lines(文字列)` で JSON Lines を 1 行 1 件にそろえて空行を取り除き、並び替えは整形後の文字列の文字コード順です。表は `transpose_markdown_table(文字列)` で Markdown 表の転置、`reverse_markdown_table_rows(文字列)` で見出しを固定した行の逆順、`reverse_csv_columns(文字列[, 区切り])` で CSV の列の逆順ができます（空の CSV は空の文字列）。集計は `count_csv_rows(文字列[, 区切り])` / `count_markdown_table_rows(文字列)` で見出しを除く行数（空の CSV と見出しだけは 0）、`ini_sections(文字列)` でセクション名を現れた順に取り出せます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#96）
- 🧪 サンプル `examples/converting.asl` を追加

### 変更

- 🔢 バージョンを `1.92.0` から `1.93.0` に更新（`asl --version` の表示も `asl 1.93.0` になる）

## v1.92.0（2026-12-24）

### 追加

- 📁 ファイルとパスの拡充 7（Phase 95）：判定は `is_regular_file(パス)` / `is_regular_folder(パス)` でリンクでない通常のファイル・フォルダか（無いものや種類の違うものは `false`）、`is_newer_file(パス, パス)` / `is_larger_file(パス, パス)` で1 つ目が 2 つ目より新しい・大きいか（リンク先のファイル同士で比べ、同じなら `false`。無いものやフォルダはエラー）、`has_same_extension(パス, パス)` / `has_same_folder(パス, パス)` で拡張子・置き場所が同じかが分かります（実在は確かめず `.` や `..` を整理して比べ、大文字・小文字は区別する。絶対パスと相対パスの置き場所は `false`）。変換は `parent_path(パス)` で整理後の親フォルダ（名前だけのパスや `.` は `.`、ルートはルートそのもの）、`insert_path_part(パス, 位置, 部分)` / `remove_path_part(パス, 位置)` / `replace_path_part(パス, 位置, 部分)` でルートを除く 0 始まりの位置の部分の差し込み・取り除き・付け替えができます（差し込みは末尾の次の位置まで、取り除きと付け替えは既存の位置だけ。部分は区切りを含まない 1 つの名前で `.` や `..` は書けず、範囲外はエラー。唯一の部分を取り除くと `.`、ルート直下の部分を取り除くとルートになる）。集計は `count_hidden_entries([フォルダ])` / `count_symlinks([フォルダ])` で直下の隠しもの・リンクの件数、`total_file_size([フォルダ])` で直下の通常ファイルの大きさの合計が得られます（隠しファイルも含み、リンクと入れ子は数えず、空のフォルダは 0。引数なしは作業フォルダ）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#95）
- 🧪 サンプル `examples/compartments.asl` を追加

### 変更

- 🔢 バージョンを `1.91.0` から `1.92.0` に更新（`asl --version` の表示も `asl 1.92.0` になる）

## v1.91.0（2026-12-24）

### 追加

- 📅 日付と時刻の拡充 7（Phase 94）：判定は `is_same_half_year(日付, 日付)` で同じ半期か、`is_same_fiscal_quarter(日付, 日付)` で 4 月始まりの同じ年度の四半期か、`is_first_day_of_month(日付)` / `is_last_day_of_month(日付)` で月初め・月終わりかが分かります（時刻は見ない）。計算は `add_quarters(日付, 足す数)` で四半期（3 か月）の加減（足した先にその日が無ければ月末へ寄せ、日時入力は時刻を保つ。日付の範囲を超える場合はエラー）、`quarters_between(日付, 日付)` でまるごとの四半期の差（日付部分だけを見て、まるごとでない分は 0 の側へ切り捨てる）が求められます。集計は `days_in_half_year(日付)` で半期の日数、`days_remaining_in_half_year(日付)` で半期の終わりまでの残り日数（その日自身は数えず、終わりの日は 0）、`days_in_fiscal_year(日付)` で 4 月始まりの年度の日数（含む 2 月は翌年のもの）、`business_days_in_quarter(日付)` / `weekend_days_in_quarter(日付)` で四半期の土日を除く営業日と土日の日数（祝日は見ない）、`weekday_count_in_year(年, 曜日番号)` でその年のその曜日の数（曜日番号は月曜が 1・日曜が 7）が分かります。変換は `date_from_iso_week(ISO の年, ISO 週, 曜日番号)` で ISO 週表記から日付が得られます（`iso_week_text` の逆向きで、年の境目では暦の年が前後することがある。無い週や日付の範囲を超える場合はエラー）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#94）
- 🧪 サンプル `examples/quarterly.asl` を追加

### 変更

- 🔢 バージョンを `1.90.0` から `1.91.0` に更新（`asl --version` の表示も `asl 1.91.0` になる）

## v1.90.0（2026-12-24）

### 追加

- 🔤 文字列の拡充 8（Phase 93）：判定は `starts_with_any(文字列, 候補)` / `ends_with_any(文字列, 候補)` で候補のどれかで始まるか・終わるか（候補は空でない文字列のリストで、空のリストは `false`）。抽出は `first_unique_char(文字列)` / `last_unique_char(文字列)` で 1 回だけ現れる最初・最後の文字（大文字小文字と空白もそのまま数え、無ければ空の文字列）。変換は `alternating_case(文字列)` で文字だけを小文字・大文字の順に交互にそろえ（文字でないものはそのまま残し、順番も進めない）、`rot13_text(文字列)` / `caesar_shift(文字列, ずらす数)` で ASCII のアルファベットだけをずらし（大文字小文字は保ち、それ以外はそのまま。ずらす数は 26 で割った余りで考え、負の数も可）、`mask_text(文字列[, 残す文字数])` で先頭と末尾を残して間を `*` で伏せます（残す文字数は省略時 1、0 以上。残す分で全体が覆われる短さなら全部を伏せる）。行の整理は `remove_empty_lines(文字列)` で空白だけの行も含めた空行の除去、`sort_lines(文字列)` で文字コード順の並び替え、`unique_lines(文字列)` で最初に現れた行を残した重複の除去ができ、どれも `split_lines` と同じ分け方で改行でつなぎ直します。判定は `is_pangram(文字列)` で ASCII のアルファベット 26 文字が全部現れるか（大文字小文字は区別しない）、`is_isogram(文字列)` で文字が重なっていないか（大文字小文字は区別せず、文字でないものは数えない。文字が無ければ `true`）が分かります。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#93）
- 🧪 サンプル `examples/lettering.asl` を追加

### 変更

- 🔢 バージョンを `1.89.0` から `1.90.0` に更新（`asl --version` の表示も `asl 1.90.0` になる）

## v1.89.0（2026-12-24）

### 追加

- 📖 辞書の拡充 7（Phase 92）：検索は `keys_with_type(dict, 型)` で型の合うキー（型は `type_of` と同じ日本語の名前）、`entry_with_value(dict, 値)` / `last_entry_with_value(dict, 値)` で値の合う最初・最後の `key` / `value` の組（見つからなければ空の辞書）、`count_entries_with_value(dict, 値)` で値の合う件数が求められ、`has_duplicate_values(dict)` で値の重複が判定できます（空の辞書は重複なし）。変換は `swap_keys(dict, キー, キー)` で 2 つのキーの値の入れ替え（同じキーの指定は写しのまま）、`move_key(dict, キー, 位置)` で組の移動（位置は 0 始まりで範囲外はエラー）、`rotate_entries(dict, 個数)` で組の回転（正の数は末尾の組を先頭へ回し、負の数はその逆）、`sort_dict_by_key_length(dict[, 向き])` でキー長での並び替え（向きは省略・`"asc"` が短い順、`"desc"` が長い順で、同じ長さは元の順）ができます。集計は `divide_dicts(dict, dict)` で有限の数値だけの辞書同士を両方にあるキーだけ割り（0 で割るキーはエラー）、`filter_value_range(dict, 下限, 上限)` で値の範囲での絞り込み（下限と上限は両方とも有限の数値か両方とも文字列で、対象は数値だけ・文字列だけの辞書、両端を含む）、`geometric_mean_values(dict)` / `harmonic_mean_values(dict)` で幾何平均と調和平均が求められます（対象は正の有限の数値だけの空でない辞書）。値の比べ方は `==` と同じ（1 と 1.0 は同じ、1 と `true` は別で、入れ子も中身で比べる）。元の辞書は変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#92）
- 🧪 サンプル `examples/reordering.asl` を追加

### 変更

- 🔢 バージョンを `1.88.0` から `1.89.0` に更新（`asl --version` の表示も `asl 1.89.0` になる）

## v1.88.0（2026-12-24）

### 追加

- 🧺 リストの拡充 7（Phase 91）：検索は `index_of_sublist(list, list)` / `last_index_of_sublist(list, list)` で連続した部分が最初・最後に現れる位置（無ければ -1。空の並びは最初が 0、最後が要素数）、`count_sublist(list, list)` で重なって現れる場所も含めた件数（空の並びは要素数 + 1）が求められます。変換は `replace_sublist(list, list, list)` で連続した部分を別のリストに置き換え、`remove_sublist(list, list)` で取り除けます（どちらも左から順に重ならない場所だけが対象で、探す並びは空にできず、結果は 1000000 個まで）。集計は `duplicate_values(list)` で2 回以上現れる値、`singleton_values(list)` で 1 回だけ現れる値、`values_with_count(list, 個数)` で指定の個数だけ現れる値を、最初に現れた順に返します（個数は 1 以上）。判定は `has_duplicates(list)` で重複があるか、`all_distinct(list)` で全部別々の値かが分かります（空のリストは重複なし・全部別々）。変換は `adjacent_pairs(list)` で隣り合う要素の組のリスト（要素が 2 個未満なら空のリスト）、`expand_runs(list)` で `[値, 個数]` の組のリストをその個数だけ並べ直したリスト（`runs_of` の逆向き。個数は 0 以上で 0 の組は何も並べず、結果は 1000000 個まで）が得られます。抽出は `nth_from_end(list, 位置)` で末尾から数えた要素を取り出せます（位置は 0 始まりで 0 が末尾。範囲外はエラー）。値の比べ方は `==` と同じ（1 と 1.0 は同じ、1 と `true` は別で、入れ子のリスト・辞書も中身で比べる）。元のリストは変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#91）
- 🧪 サンプル `examples/collecting.asl` を追加

### 変更

- 🔢 バージョンを `1.87.0` から `1.88.0` に更新（`asl --version` の表示も `asl 1.88.0` になる）

## v1.87.0（2026-12-24）

### 追加

- 🔢 整数と割合の拡充 5（Phase 90）：判定は `is_fibonacci_number(整数)` でフィボナッチ数か（0 と 1 も `true`、負の数は `false`）、`is_harshad_number(整数)` で各桁の和で割り切れるハーシャッド数か（0 以下は `false`）、`is_armstrong_number(整数)` で各桁を桁数乗して足すと元に戻るアームストロング数か（0 から 9 も `true`、負の数は `false`）、`is_squarefree(整数)` で同じ素数を 2 回以上含まない平方因子を持たない数か（1 と -1 は `true`、0 は `false`、絶対値は 1000000000000 以下）が分かります。計算は `fibonacci_number(整数)` でフィボナッチ数（0 番目は 0、0 から 10000 まで）、`catalan_number(整数)` でカタラン数（0 から 1000 まで）、`double_factorial(整数)` で 2 つ置きの積の二重階乗（0 と 1 は 1、0 から 1000 まで）、`primorial(整数)` でその数以下の素数の積（2 未満は 1、0 から 100 まで）、`partition_count(整数)` で整数の分割数（0 は 1 通り、0 から 500 まで）が求められます。割合と分数は `ratio_to_percent(比)` で比から割合への変換（0.125 は 12.5。`percent_to_ratio` の逆）、`percent_of_percent(割合, 割合)` で割合の割合（50% の 20% は 10）、`add_fractions(分子, 分母, 分子, 分母)` / `multiply_fractions(分子, 分母, 分子, 分母)` で分数の和と積を約分した `[分子, 分母]` のリストで返します（分母は正にそろえ、0 は渡せない）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#90）
- 🧪 サンプル `examples/sequences.asl` を追加

### 変更

- 🔢 バージョンを `1.86.0` から `1.87.0` に更新（`asl --version` の表示も `asl 1.87.0` になる）

## v1.86.0（2026-12-24）

### 追加

- 🎲 乱数の拡充 6（Phase 89）：分布は `random_half_normal(尺度)` で正規分布の絶対値、`random_half_cauchy(尺度)` でまれに大きな値が出る、`random_maxwell(尺度)` で 3 方向の正規分布の大きさ（速さの分布）、`random_nakagami(形, 尺度)` で 2 乗するとガンマ分布になる、`random_rice(ずれ, 尺度)` で中心がずれた 2 方向の大きさ（ずれ 0 ならレイリー分布と同じ形）、`random_levy(位置, 尺度)` で位置以上でまれに大きな値が出る分布が得られます（尺度・ずれは 0 以上、形は正。尺度 0 でも生成器は進める）。整数の分布は `random_log_series(確率)` で 1 以上の整数（確率は 0 以上 1 未満で、大きいほど大きな値が出やすく、0 なら常に 1）、`random_zipf(指数)` で小さい値ほど出やすい 1 以上の整数（指数は 1 より大きい数値）が得られます。並び替え・抽選は `random_swap(list)` で 2 か所の入れ替え、`random_move(list)` で 1 つの要素を別の位置へ移動（残りの順序は保たれる）、`random_insert(list, 値)` でどこかへ差し込み、`random_remove(list)` で 1 つを取り除き（空のリストはエラー）、`random_groups(list, グループ数)` で要素ごとに行き先を選ぶ個数のそろわないグループ分け（空のグループもあり得る。グループの中では元の順序を保つ。グループ数は 1 から 10000 まで）ができます（要素が 2 個未満の入れ替え・移動は写しをそのまま返す）。元のリストは変わりません。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#89）
- 🧪 サンプル `examples/shuffling.asl` を追加

### 変更

- 🔢 バージョンを `1.85.0` から `1.86.0` に更新（`asl --version` の表示も `asl 1.86.0` になる）

## v1.85.0（2026-12-24）

### 追加

- 📈 統計の拡充 6（Phase 88）：集計は `cumulative_product(list)` で先頭からその位置までの積のリスト（最後は全体の積）、`cumulative_maximum(list)` / `cumulative_minimum(list)` でその位置までの最大・最小のリスト、`successive_differences(list)` で隣り合う値の差（後ろから前を引く。要素が 1 個なら空のリスト）が求められます。分布は `bottom_share(list, 個数)` で小さい方から数えた下位の合計が全体に占める割合（0 以上の数値だけ。個数は 1 以上で要素数以下。全部数えれば 1）、`relative_frequencies(list)` で値ごとの割合を値の小さい順に `[値, 割合]` の組のリストで返します（割合の合計は 1。1 と 1.0 は同じ値として数える）。2 つのリストの関係は `dot_product(list, list)` で内積、`euclidean_distance(list, list)` で直線距離、`manhattan_distance(list, list)` で各位置の差の絶対値の合計、`cosine_similarity(list, list)` で向きの近さ（-1 から 1。同じ向きで 1、逆向きで -1、直交すれば 0。全部 0 のリストを含むとエラー）が得られます（どれも同じ長さが必要）。ばらつきは `weighted_variance(list, 重み)` で重み付き平均からのずれの 2 乗を重みで平均した母集団の分散、`weighted_standard_deviation(list, 重み)` でその平方根が求められます（重みは 0 以上の数値で合計は正、値と重みは同じ長さ。重みが全部同じなら `variance` と一致する）。2 つの集まりの比較は `glass_delta(list, list)` で平均の差を 2 つ目（対照群）の標本標準偏差で割った効果量が得られます（正なら 1 つ目の平均が大きい。長さは違っていてもよく、1 つ目は要素が 1 個でもよいが、対照群は 2 個以上が必要。対照群にばらつきが無く平均も違えばエラー、平均が同じなら 0）。対象は数値だけの空でないリストで、元のリストは並び替わりません。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#88）
- 🧪 サンプル `examples/grading.asl` を追加

### 変更

- 🔢 バージョンを `1.84.0` から `1.85.0` に更新（`asl --version` の表示も `asl 1.85.0` になる）

## v1.84.0（2026-12-24）

### 追加

- 🔐 符号化とハッシュの拡充 5（Phase 87）：照合は `hmac_sha224(文字列, 鍵)` で 56 桁、`hmac_sha384(文字列, 鍵)` で 96 桁、`hmac_sha3_256(文字列, 鍵)` で 64 桁、`hmac_sha3_512(文字列, 鍵)` で 128 桁の鍵付きハッシュが求められ、`hmac_matches(文字列, 鍵, 値[, 方式])` で値と比べられます（方式は `"sha224"` / `"sha256"` / `"sha384"` / `"sha512"` / `"sha3_256"` / `"sha3_512"` で省略時は SHA-256。値の前後の空白は取り除き、大文字・小文字は区別しない。空の鍵、方式の書き違い、桁数の合わない値はエラー）。変換は `ascii85_to_hex(文字列)` / `hex_to_ascii85(文字列)` と `quoted_printable_to_hex(文字列)` / `hex_to_quoted_printable(文字列)` の文字列に戻さない形同士の変換ができます。判定は `is_valid_quoted_printable(文字列)` で Quoted-Printable の形として読めるかが分かります（中身が文字列として読めるかは見ない）。変換は `encode_punycode(文字列)` / `decode_punycode(文字列)` の Punycode との往復です（ASCII の文字はそのまま残し、それ以外を ASCII の文字と数字で表す。文字列全体を対象とし、ドメイン名としての検証はしない。復号では ASCII でない形や、符号化し直して元の形と一致しない形は受け付けない。前後の空白も文字として扱う）。判定は `is_valid_punycode(文字列)` でその形として読めるかが分かります。形の違う入力・文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#87）
- 🧪 サンプル `examples/validating.asl` を追加

### 変更

- 🔢 バージョンを `1.83.0` から `1.84.0` に更新（`asl --version` の表示も `asl 1.84.0` になる）

## v1.83.0（2026-12-24）

### 追加

- 🔎 正規表現の拡充 5（Phase 86）：抽出は `pattern_take_matches(文字列, パターン, 件数)` / `pattern_drop_matches(文字列, パターン, 件数)` で先頭の件数分・それを除いた残り（件数は 0 以上で、一致より多くてもある分だけ）、`pattern_matches_between(文字列, パターン, 開始, 終了)` で n 番目から m 番目まで（どちらも 1 始まりで両端を含む。範囲が一致の件数を超えた分は無いものとする）が得られます。置換は `pattern_remove_between(文字列, パターン, 開始, 終了)` / `pattern_replace_between(文字列, パターン, 置き換える文字列, 開始, 終了)` で同じ範囲の一致だけを取り除く・置き換えられます（置き換える文字列の `$1` などは通常の置換と同じ。範囲に一致が無ければそのまま）。集計は `pattern_match_frequencies(文字列, パターン)` で一致ごとの出現回数の辞書（最初に現れた順）、`pattern_most_common_match(文字列, パターン)` / `pattern_least_common_match(文字列, パターン)` で最も多い・少ない一致（同点は先に現れた一致で、一致が無ければ空の文字列）が求められます。行は `pattern_count_lines_matching(文字列, パターン)` / `pattern_count_lines_without_matching(文字列, パターン)` で一致する行・しない行の件数、`pattern_first_line_matching(文字列, パターン)` / `pattern_last_line_matching(文字列, パターン)` で一致する最初・最後の行（分け方は `split_lines` と同じで、無ければ空の文字列）が分かります。グループは `pattern_group_spans_all(文字列, パターン, グループ)` で全ての一致の指定グループ（番号か名前。0 は全体）の開始・終了位置の組のリスト（終了位置の文字は含まず、任意のグループが一致しなかった一致は空のリスト）が得られます。指定（`"i"` / `"m"` / `"s"`）は最後の引数に書けます。指定や上限・重いパターンの拒否などの決まりは Phase 27 と同じです。件数・開始・終了・置き換える文字列・グループの形の違い、終了が開始より小さい指定、無いグループ、文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#86）
- 🧪 サンプル `examples/selecting.asl` を追加

### 変更

- 🔢 バージョンを `1.82.0` から `1.83.0` に更新（`asl --version` の表示も `asl 1.83.0` になる）

## v1.82.0（2026-12-24）

### 追加

- 🧾 データ形式の拡充 5（Phase 85）：変換は `toml_to_json(文字列[, 幅])` / `json_to_toml(文字列)` で TOML と JSON、`query_string_to_json(文字列[, 幅])` / `json_to_query_string(文字列)` でクエリ文字列と JSON、`markdown_table_to_json(文字列[, 幅])` / `json_to_markdown_table(文字列)` で Markdown 表と JSON を行き来できます（字下げの幅は 0 から 8、省略時 2。TOML・クエリ文字列への変換は辞書の JSON だけ、Markdown 表への変換は辞書のリストか行のリストの JSON で、空のリストは空の文字列。Markdown 表から JSON は見出し行を使う辞書のリストで、見出しの空・重なりはエラー）。整形は `format_toml(文字列)` で TOML の形をそろえ、`sort_toml(文字列)` で入れ子の辞書も含めてキーを文字コード順に並び替え（リスト自体の順は変えない）、`format_markdown_table(文字列)` で Markdown 表の形をそろえ、`sort_markdown_table(文字列, 列)` で見出しの列（名前か 0 始まりの位置）の文字列の文字コード順に残りの行を並び替えられます（同じ値の行は元の順のまま）。抽出は `markdown_table_column(文字列, 列)` で指定した列の値を残りの行から順に取り出せます。CSV は `transpose_csv(文字列[, 区切り])` で行と列を入れ替え、`reverse_csv_rows(文字列[, 区切り])` で見出し行を先頭に残して残りの行を逆順にできます（空の CSV はどちらも空の文字列）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#85）
- 🧪 サンプル `examples/tabulating.asl` を追加

### 変更

- 🔢 バージョンを `1.81.0` から `1.82.0` に更新（`asl --version` の表示も `asl 1.82.0` になる）

## v1.81.0（2026-12-24）

### 追加

- 📁 ファイルとパスの拡充 6（Phase 84）：判定は `is_executable_path(パス)` で実行できるか（フォルダは中へ入れるか。無いものは `false`）、`is_broken_symlink(パス)` でリンク先の無いリンクか、`is_same_entry(パス, パス)` でリンク先までたどって同じ実体か（無いものや壊れたリンクは `false`）が分かります。変換は `sanitize_file_name(名前)` で使えない文字を `_` に置き換えて前後の空白と末尾の点を取り除き（空や `.` / `..` は `_`、予約名は本体の末尾に `_` を付ける）、`contract_home_path(パス)` でホームフォルダ自身とその中だけを `~` の形に短くし（相対パスとホームの外はそのまま。リンク先は解決しない）、`lower_path_extension(パス)` / `upper_path_extension(パス)` で最後の拡張子だけを小文字・大文字にそろえ（隠しファイルの先頭の点は拡張子にしない）、`unique_path(パス)` で実在（壊れたリンクを含む）と重ならない名前を`-1`、`-2` の順に探せます（作りはしない）。一覧は `list_hidden_entries([フォルダ])` で直下の隠しもの、`list_symlinks([フォルダ])` で直下のリンクの名前を文字コード順に返します（引数なしは作業フォルダ）。件数は `count_files([フォルダ])` / `count_folders([フォルダ])` で直下の通常ファイル・フォルダの数（リンクは数えない）、`extension_counts([フォルダ])` で通常ファイルの拡張子ごとの件数の辞書が得られます（キーは点なしの拡張子で大文字・小文字は区別し、拡張子が無いものは空の文字列に数える。キーは文字コード順）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#84）
- 🧪 サンプル `examples/cataloging.asl` を追加

### 変更

- 🔢 バージョンを `1.80.0` から `1.81.0` に更新（`asl --version` の表示も `asl 1.81.0` になる）

## v1.80.0（2026-12-24）

### 追加

- 📅 日付と時刻の拡充 6（Phase 83）：判定は `is_same_week(日付, 日付)` で月曜始まり・日曜終わりの同じ週か、`is_same_quarter(日付, 日付)` で同じ暦の四半期か、`is_same_fiscal_year(日付, 日付)` で 4 月始まりの同じ年度かが分かります（時刻は見ない）。変換は `start_of_half_year(日付)` / `end_of_half_year(日付)` で 1〜6 月・7〜12 月の半期の初めと終わりが求められます（日時入力は時刻を保つ）。集計は `days_in_quarter(日付)` でその四半期の日数、`days_remaining_in_quarter(日付)` / `days_remaining_in_fiscal_year(日付)` で四半期・年度の終わりまでの残り日数（その日自身は数えず、終わりの日は 0。時刻は見ない。日付の範囲を超える場合はエラー）、`business_days_in_year(年)` でその年の土日を除く営業日の数、`weekend_days_in_month(年, 月)` / `weekend_days_in_year(年)` で土日の日数が分かります（祝日は見ない）。変換は `date_from_day_of_year(年, 通日)` で年内の通日（1 月 1 日が 1）から日付、`time_from_seconds(秒数)` でその日の 0 時からの秒数（0 から 86399 まで）から「時:分:秒」の時刻が得られます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#83）
- 🧪 サンプル `examples/daybook.asl` を追加

### 変更

- 🔢 バージョンを `1.79.0` から `1.80.0` に更新（`asl --version` の表示も `asl 1.80.0` になる）

## v1.79.0（2026-12-24）

### 追加

- 🔤 文字列の拡充 7（Phase 82）：変換は `dot_case(文字列)` で小文字を点でつなぐ dot.case、`train_case(文字列)` で先頭を大文字にしてハイフンでつなぐ Train-Case へそろえられます（単語分けは `snake_case` と同じで、単語が無ければ空の文字列）。並び替えは `reverse_words(文字列)` で単語を逆順にして半角空白でつなぎ、`sort_words(文字列)` で単語を文字コード順のリストで返します（単語分けは `split_words` と同じ）。抽出は `nth_word(文字列, 何番目か)` で n 番目（1 始まり）の単語（範囲外はエラー）、`first_line(文字列)` / `last_line(文字列)` で最初・最後の行が得られます（行の分け方は `split_lines` と同じで、行が無ければ空の文字列）。集計は `word_counts(文字列)` で単語ごとの出現回数の辞書（最初に現れた順）、`most_common_word(文字列)` で最も多く現れる単語（同点は先に現れた単語。単語が無ければエラー）、`least_common_char(文字列)` で最も少なく現れる文字（同点は先に現れた文字。空の文字列はエラー）、`average_word_length(文字列)` で単語の文字数の平均（単語が無ければエラー）が求められます。判定は `is_anagram(文字列, 文字列)` で文字の並び替えだけで相手になるか（大文字小文字と空白もそのまま比べる）、`hamming_distance(文字列, 文字列)` で同じ文字数同士の違う位置の数が分かります（文字数が違えばエラー）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#82）
- 🧪 サンプル `examples/phrasing.asl` を追加

### 変更

- 🔢 バージョンを `1.78.0` から `1.79.0` に更新（`asl --version` の表示も `asl 1.79.0` になる）

## v1.78.0（2026-12-24）

### 追加

- 📖 辞書の拡充 6（Phase 81）：抽出は `take_last_entries(dict, 個数)` / `drop_last_entries(dict, 個数)` で末尾から指定の個数を取り出す・落とし（個数は 0 以上で、要素数より多ければある分だけ）、`first_entry(dict)` / `last_entry(dict)` / `entry_at(dict, 位置)` で先頭・末尾・指定位置（0 始まり）の組を`{"key": キー, "value": 値}` で取り出し（空の辞書と範囲外の位置はエラー）、`filter_key_contains(dict, 部分)` でその部分を含むキーだけに絞り込めます（空の部分は全部残る）。作成は `dict_from_keys(キー, 既定値)` で文字列のキーのリストから同じ既定値を持つ辞書を作れます（重なったキーはエラー。既定値は参照で受け渡す）。変換は `multiply_dicts(dict, dict)` で有限の数値だけの辞書同士を両方にあるキーだけ掛け（並びは左の順）、`clamp_values(dict, 下限, 上限)` で値を範囲の中に収め（下限と上限は有限の数値で、下限は上限以下）、`round_values(dict[, 桁数])` で値を四捨五入できます（桁数は省略時 0 で -100 から 100 まで。負の桁数は十の位などへの丸め）。集計は `cumulative_values(dict)` で先頭からそのキーまでの合計、`rank_values(dict)` で大きい値から数えた順位（同点は同じ順位で、次の順位は同点の個数分だけ飛ばす）、`distinct_values(dict)` で重複を除いた値を最初に現れた順に取り出せます（値の比べ方は `==` と同じで、入れ子も中身で比べる）。数値の変換と集計の対象は有限の数値だけの辞書です。元の辞書は変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#81）
- 🧪 サンプル `examples/inventory.asl` を追加

### 変更

- 🔢 バージョンを `1.77.0` から `1.78.0` に更新（`asl --version` の表示も `asl 1.78.0` になる）

## v1.77.0（2026-12-24）

### 追加

- 🧺 リストの拡充 6（Phase 80）：抽出は `suffixes(list)` で全体から空のリストまで末尾からの部分リストを長い順に返し（要素の合計は 1000000 個まで）、`take_last(list, 個数)` / `drop_last(list, 個数)` で末尾の指定の個数を取り出す・落とし（個数は 0 以上で、要素数より多ければある分だけ）、`take_until_value(list, 値)` / `drop_until_value(list, 値)` で最初にその値が現れる場所で分けられます（手前は値自体を含めず、その場所からは値自体を含む。値が無ければ手前は全部、その場所からは空のリスト）。変換は `repeat_list(list, 回数)` でリスト全体を繰り返し（回数は 0 以上、結果は 1000000 個まで）、`replace_range(list, 開始位置, 終了位置, list)` で範囲を別のリストに置き換えられます（終了位置の要素は残り、開始と終了が同じなら挿入になる。範囲外はエラー）。集計は `count_distinct(list)` で重複を除いた種類数（空のリストは 0）、`mode_value(list)` で最も多く現れる値、`least_common_value(list)` で最も少ない値（同点は先に現れた値。空のリストはエラー。入れ子のリスト・辞書も中身で比べる）、`value_ratio(list, 値)` でその値が全体に占める割合（0 から 1 で、無ければ 0.0。空のリストはエラー）が求められます。判定は `is_palindrome_list(list)` で前から読んでも後ろから読んでも同じ並びか（空のリストと要素 1 個は `true`）、`contains_sublist(list, list)` で相手の並びが連続した部分として現れるか（空のリストはどこにでも現れ、相手の方が長ければ `false`）が分かります。値の比べ方は `==` と同じ（1 と 1.0 は同じ、1 と `true` は別）。元のリストは変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#80）
- 🧪 サンプル `examples/tidying.asl` を追加

### 変更

- 🔢 バージョンを `1.76.0` から `1.77.0` に更新（`asl --version` の表示も `asl 1.77.0` になる）

## v1.76.0（2026-12-24）

### 追加

- 🔢 整数と割合の拡充 4（Phase 79）：数論は `is_abundant_number(整数)` で自分を除く約数の合計がその数より大きい過剰数か、`is_deficient_number(整数)` で合計がその数より小さい不足数か（完全数はどちらでもなく、0 以下はどちらも false）、`aliquot_sum(整数)` で自分自身を除く正の約数の合計（完全数ならその数自身と等しく、符号は見ない）、`mobius_function(整数)` で同じ素数を 2 回以上含めば 0、そうでなければ異なる素因数の個数が奇数なら -1・偶数なら 1、`liouville_function(整数)` で重複も数えた素因数の個数が奇数なら -1・偶数なら 1 が求められます（約数の合計と素因数は 1000000000000 以下の範囲。メビウス・リウヴィルは 1 以上）。2 進数の桁は `integer_log2(整数)` で 2 の何乗まで収まるか（切り捨て。1 以上）、`bit_count(整数)` で 1 の個数、`bit_length(整数)` で桁数（0 は 0）、`trailing_zeros(整数)` で末尾に並ぶ 0 の個数（0 はエラー）、`one_bit_ratio(整数)` で桁数に対する 1 の割合（0 は 0.0）が分かります（符号は見ず絶対値で数える）。割合は `percent_point_change(もと, あと)` で割合そのものの差（ポイント。変化率とは違う）、`percent_to_ratio(割合)` で割合から比への変換（12.5 は 0.125）、`remaining_percent(使った分, 全体)` で残りの割合（全体が 0 ならエラー。使い過ぎれば負になる）が得られます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#79）
- 🧪 サンプル `examples/apportioning.asl` を追加

### 変更

- 🔢 バージョンを `1.75.0` から `1.76.0` に更新（`asl --version` の表示も `asl 1.76.0` になる）

## v1.75.0（2026-12-24）

### 追加

- 🎲 乱数の拡充 5（Phase 78）：分布は `random_beta_prime(α, β)` のベータプライム分布（0 以上で上限はなく、α・β は正）、`random_burr(形, 指数)` のバー分布（0 以上でまれに大きな値が出る。形と指数は正）、`random_frechet(形, 尺度)` のフレシェ分布（0 以上。形は正、尺度は 0 以上）、`random_gompertz(形, 尺度)` のゴンペルツ分布（0 以上の待ち時間。形と尺度は正）、`random_power(形)` のべき分布（0 以上 1 未満で、形が大きいほど 1 に寄る。形は正）、`random_von_mises(平均の角度, 集中度)` のフォン・ミーゼス分布（円の上の角度で、結果は -π より大きく π 以下。集中度は 0 から 1000000 までで、0 は一様な角度）、`random_inverse_gaussian(平均, 形)` の逆ガウス分布（0 より大きい待ち時間。平均と形は正）です。抽選は `random_bernoulli(確率)` で成功なら 1・失敗なら 0、`random_rademacher()` で -1 と 1 を同じ確率で返します。並び替えは `random_subset(list[, 確率])` で各要素を独立に確率（省略時は 0.5）で残した部分集合（元の順序を保つ）、`random_cut(list)` で切る位置を選んで前半と後半に分けた 2 つのリスト（どちらかが空でもよい）、`random_adjacent_swap(list)` で隣り合う 1 組だけを入れ替えたリスト（要素が 2 個未満ならそのまま）、`random_reverse_segment(list)` で連続した部分を 1 か所だけ逆順にしたリストです（要素が 2 個未満ならそのまま）。どれも既存の乱数と同じ生成器の並びを使い、`seed` で種を固定すれば再現できる。元のリストは変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#78）
- 🧪 サンプル `examples/casting.asl` を追加

### 変更

- 🔢 バージョンを `1.74.0` から `1.75.0` に更新（`asl --version` の表示も `asl 1.75.0` になる）

## v1.74.0（2026-12-24）

### 追加

- 📈 統計の拡充 5（Phase 77）：集計は `cumulative_average(list)` で先頭からその位置までの平均のリスト（最後は全体の平均）、`five_number_summary(list)` で最小値・第 1 四分位数・中央値・第 3 四分位数・最大値（四分位数は `quartiles` と同じ線形補間）、`quartile_deviation(list)` で四分位範囲の半分が求められます。分布は `bowley_skewness(list)` で四分位数から求める歪み（-1 から 1。四分位範囲が 0 ならエラー）、`median_skewness(list)` で平均と中央値の差から求める歪み（一定の値だけならエラー）、`herfindahl_index(list)` で割合の 2 乗の合計の集中度（0 以上の数値だけ。均等なら要素数の逆数、1 つに集まれば 1）、`simpson_diversity(list)` で 1 から集中度を引いた多様さ、`top_share(list, 個数)` で大きい方から数えた上位の合計が全体に占める割合（個数は 1 以上で要素数以下）が分かります。順位は `kendall_tau(list, list)` で組ごとの大小の向きから求める順位相関（同点は分母で割り引く。どちらかが全部同点ならエラー。組の数は 1000000 まで）、`mann_whitney_u(list, list)` で 1 つ目の値が大きい組み合わせの数（同じ値は 0.5 と数える）、`cliffs_delta(list, list)` で大きい組み合わせと小さい組み合わせの差の割合（-1 から 1。組み合わせは 1000000 まで）が得られます。2 つの集まりの比較は `hedges_g(list, list)` で要素数が少ないときの偏りを補正した効果量（`cohens_d` より少し小さく、長さは違っていてもよく、どちらも 2 個以上が必要）が求められます。予測は `linear_predict(list, list, 値)` で回帰直線による縦軸の予測値（横軸が一定の値だけならエラー）が得られます。対象は数値だけの空でないリストで、元のリストは並び替わりません。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#77）
- 🧪 サンプル `examples/comparing.asl` を追加

### 変更

- 🔢 バージョンを `1.73.0` から `1.74.0` に更新（`asl --version` の表示も `asl 1.74.0` になる）

## v1.73.0（2026-12-24）

### 追加

- 🔐 符号化とハッシュの拡充 4（Phase 76）：ハッシュは `hash_sha512_224(文字列)` で 56 桁、`hash_sha512_256(文字列)` で 64 桁が求められます（SHA-512 を切り詰めた方式で、SHA-224 / SHA-256 とは別の値。`hash_matches(文字列, ハッシュ値, 方式)` と `is_valid_hash(ハッシュ値, 方式)` の方式には `"sha512_224"` / `"sha512_256"` も書けます）。変換は `encode_ascii85(文字列)` / `decode_ascii85(文字列)` の Ascii85 との往復（4 バイトを 5 文字にし、使う文字は ! から u まで。復号では長さが 5 の倍数より 1 多い形、使えない文字、値が大きすぎる組、0 の組を表す z の略記など、同じバイト列に複数の書き方がある形は受け付けない）、`base32_hex_to_hex(文字列)` / `hex_to_base32_hex(文字列)` と `base85_to_hex(文字列)` / `hex_to_base85(文字列)` の文字列に戻さない形同士の変換、`encode_quoted_printable(文字列)` / `decode_quoted_printable(文字列)` のメール向けの符号化との往復（読める ASCII はそのまま残し、空白・タブ・改行・= とそれ以外は =XX にする。行の折り返しは入れず、復号では = の後ろに 16 進数 2 桁が必要で、途中の改行は受け付けない）ができます。判定は `is_valid_ascii85(文字列)` で形として読めるかが分かります（中身が文字列として読めるかは見ない）。照合は `hmac_sha256(文字列, 鍵)` で 64 桁、`hmac_sha512(文字列, 鍵)` で 128 桁の鍵付きハッシュが求められます（鍵を知らない相手は同じ値を再現できないため改ざんの確認に使える。空の鍵はエラー）。形の違う入力・文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#76）
- 🧪 サンプル `examples/signing.asl` を追加

### 変更

- 🔢 バージョンを `1.72.0` から `1.73.0` に更新（`asl --version` の表示も `asl 1.73.0` になる）

## v1.72.0（2026-12-24）

### 追加

- 🔎 正規表現の拡充 4（Phase 75）：抽出は `pattern_longest_match(文字列, パターン)` / `pattern_shortest_match(文字列, パターン)` で最長・最短の一致（同点は先に現れた一致で、一致が無ければ空の文字列）、`pattern_unique_matches(文字列, パターン)` で重複を除いた一致（現れた順を保つ）、`pattern_lines_without_matching(文字列, パターン)` で一致しない行（分け方は `split_lines` と同じ）、`pattern_join_matches(文字列, パターン, 区切り)` で一致同士を区切りでつないだ文字列（区切りは空でもよく、一致が無ければ空の文字列）が得られます。集計は `pattern_match_lengths(文字列, パターン)` で一致ごとの文字数、`pattern_total_match_length(文字列, パターン)` でその合計、`pattern_match_ratio(文字列, パターン)` で一致した文字数の合計を文字列の長さで割った割合（空の文字列は 0.0）が求められます。置換は `pattern_remove_nth(文字列, パターン, 何番目か)` で n 番目（1 始まり）の一致だけを取り除けます（無ければそのまま）。位置とグループは `pattern_find_all_from(文字列, パターン, 開始位置)` / `pattern_count_from(文字列, パターン, 開始位置)` で指定した位置（0 始まり、文字列の長さまで）から探した一致の全件と件数（位置より前に始まる一致は対象にしない）、`pattern_group_span(文字列, パターン, グループ)` で最初の一致の指定グループ（番号か名前。0 は全体）の開始・終了位置の組（終了位置の文字は含まない。一致しない場合と任意のグループが一致しなかった場合は空のリスト）、`pattern_has_group(パターン, グループ)` でパターンにそのグループがあるか（無いグループは `false`）が分かります。指定（`"i"` / `"m"` / `"s"`）は最後の引数に書けます。指定や上限・重いパターンの拒否などの決まりは Phase 27 と同じです。区切り・何番目か・開始位置・グループの形の違い、無いグループ、文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#75）
- 🧪 サンプル `examples/highlighting.asl` を追加

### 変更

- 🔢 バージョンを `1.71.0` から `1.72.0` に更新（`asl --version` の表示も `asl 1.72.0` になる）

## v1.71.0（2026-12-24）

### 追加

- 🧾 データ形式の拡充 4（Phase 74）：TOML は `parse_toml(文字列)` で辞書に（日付・時刻は ISO 形式の文字列に直し、有限でない数値はエラー）、`to_toml(dict)` でその逆にできます（値だけの組を先に書き、辞書は `[表]`、辞書のリストは `[[表]]` の見出しで書く。空の辞書は空の文字列）。`is_valid_toml(文字列)` で TOML として読めるかが分かります（文字列でない引数はエラー）。変換は `ini_to_json(文字列[, 幅])` / `json_to_ini(文字列)` で INI と JSON、`key_values_to_json(文字列[, 幅])` / `json_to_key_values(文字列)` でキーと値の行と JSON を行き来できます（字下げの幅は 0 から 8、省略時 2。JSON 側は辞書だけ）。整形は `format_ini(文字列)` で INI の形をそろえ、`sort_ini(文字列)` でセクションとキーを文字コード順に並び替え、`sort_key_values(文字列)` でキーと値の行をキーの順に、`format_query_string(文字列)` でクエリ文字列をキーの順にそろえられます。抽出は `csv_column(文字列, 列[, 区切り])` で見出しの列（名前か 0 始まりの位置）の値を残りの行から順に取り出し、`markdown_table_shape(文字列)` で Markdown 表の行数と列数を`{"rows": 行数, "columns": 列数}` で返します（行数は見出し行も含める）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#74）
- 🧪 サンプル `examples/bottling.asl` を追加

### 変更

- 🔢 バージョンを `1.70.0` から `1.71.0` に更新（`asl --version` の表示も `asl 1.71.0` になる）

## v1.70.0（2026-12-24）

### 追加

- 📁 ファイルとパスの拡充 5（Phase 73）：判定は `is_valid_file_name(名前)` で区切りを含まない 1 つの名前として使えるか（使えない文字・末尾の点や空白・予約名は `false`、文字列でない引数はエラー）、`is_readable_path(パス)` / `is_writable_path(パス)` で読み書きできるか（無いものは `false`）が分かります。変換は `ensure_extension(パス, 拡張子)` でその拡張子で終わっていなければ付け（別の拡張子が付いていればその後ろへ付ける。点付きでも可）、`remove_extension(パス)` で最後の拡張子だけを取り除き（隠しファイルの先頭の点は名前の一部として残す）、`with_path_stem(パス, 名前)` で拡張子を保ったまま名前の本体を付け替え、`expand_home_path(パス)` で先頭の `~` をホームフォルダへ広げられます（`~名前` の形はエラー）。取得は `current_folder()` で作業フォルダ、`home_folder()` でホームフォルダが得られます。一覧は `list_files_with_extension(フォルダ, 拡張子)` で直下の通常ファイルのうちその拡張子の名前を文字コード順に返し（リンクは入れず、大文字・小文字は区別する）、`count_entries([フォルダ])` でリンクや隠しものも含めた直下の件数が分かります（引数なしは作業フォルダ）。選択は `oldest_file(フォルダ)` で直下の通常ファイルのうち更新日時が最も古いもの、`smallest_file(フォルダ)` で最も小さいものの名前を返します（同点は名前の小さい方。無ければ `None`）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#73）
- 🧪 サンプル `examples/filing.asl` を追加

### 変更

- 🔢 バージョンを `1.69.0` から `1.70.0` に更新（`asl --version` の表示も `asl 1.70.0` になる）

## v1.69.0（2026-12-24）

### 追加

- 📅 日付と時刻の拡充 5（Phase 72）：判定は `is_valid_time(文字列)` で時刻だけの形（時:分、または時:分:秒）か（範囲外や形違いは `false`、文字列でない引数はエラー）、`is_same_month(日付, 日付)` / `is_same_year(日付, 日付)` で同じ月・同じ年か（時刻は見ない）が分かります。抽出は `time_of_day(日時)` で時刻部分を「時:分:秒」、`seconds_since_midnight(日時)` でその日の 0 時からの秒数が得られます（日付だけの入力は 0 時として扱う）。変換は `half_year(日付)` で半期（1〜6 月が 1、7〜12 月が 2）、`start_of_fiscal_year(日付)` / `end_of_fiscal_year(日付)` で 4 月始まりの年度の初め（4 月 1 日）と終わり（翌年 3 月 31 日）が求められます（日時入力は時刻を保ち、日付の範囲を超える場合はエラー）。集計は `weekday_count_in_month(年, 月, 曜日番号)` でその月にその曜日が何回あるか（曜日番号は月曜が 1・日曜が 7）、`business_days_in_month(年, 月)` で土日を除く営業日の数（祝日は見ない）が分かります。`days_remaining_in_month(日付)` / `days_remaining_in_year(日付)` で月末・年末までの残り日数（その日自身は数えず、月末・年末その日は 0）、`iso_week_text(日付)` でISO 週表記「年-W週-曜日番号」（年の境目では ISO の年が暦の年とずれることがある）が得られます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#72）
- 🧪 サンプル `examples/scheduling.asl` を追加

### 変更

- 🔢 バージョンを `1.68.0` から `1.69.0` に更新（`asl --version` の表示も `asl 1.69.0` になる）

## v1.68.0（2026-12-24）

### 追加

- 🔤 文字列の拡充 6（Phase 71）：変換は `pascal_case(文字列)` で単語の先頭を大文字にしてつなぐ PascalCase、`constant_case(文字列)` で大文字を下線でつなぐ CONSTANT_CASE へそろえられます（単語分けは `snake_case` と同じで、単語が無ければ空の文字列）。`sentence_case(文字列)` は前後の空白を取り除き、先頭の文字だけを大文字に、残りを小文字にそろえます。抽出は `initials(文字列[, 区切り])` で各単語の先頭の文字を大文字にして区切り（省略時は無し）でつなぎ、`first_word(文字列)` / `last_word(文字列)` で最初・最後の単語、`longest_word(文字列)` / `shortest_word(文字列)` で最長・最短の単語が得られます（単語分けは `split_words` と同じ。同点は先に現れた単語で、単語が無ければ空の文字列）。集計は `char_counts(文字列)` で文字ごとの出現回数の辞書（最初に現れた順。空の文字列は空の辞書）、`most_common_char(文字列)` で最も多く現れる文字（同点は先に現れた文字。空の文字列はエラー）が求められます。判定は `edit_distance(文字列, 文字列)` で 1 文字の挿入・削除・置換を 1 手とする編集距離（長さの積が 1000000 までの文字列が対象）、`contains_any(文字列, 候補)` / `contains_all(文字列, 候補)` で候補のどれか・全部を含むかが分かります（候補は空でない文字列のリスト。空のリストなら前者は `false`、後者は `true`）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#71）
- 🧪 サンプル `examples/wording.asl` を追加

### 変更

- 🔢 バージョンを `1.67.0` から `1.68.0` に更新（`asl --version` の表示も `asl 1.68.0` になる）

## v1.67.0（2026-12-24）

### 追加

- 📖 辞書の拡充 5（Phase 70）：変換は `reverse_dict(dict)` で並びを逆転し、`strip_key_suffix(dict, 接尾辞)` で接尾辞で終わるキーだけを短くできます（空になるキーと変換後の重なりはエラー。空の接尾辞はそのまま）。抽出は `take_entries(dict, 個数)` / `drop_entries(dict, 個数)` で先頭から指定の個数を取り出す・落とし（個数は 0 以上で、要素数より多ければある分だけ）、`filter_key_prefix(dict, 接頭辞)` / `filter_key_suffix(dict, 接尾辞)` でキーの始まり・終わりで絞り込めます（空の接頭辞・接尾辞は全部残る）。集計は `keys_by_value(dict)` で文字列の値ごとにキーを集め（値の並びは最初に現れた順）、`add_dicts(dict, dict)` / `subtract_dicts(dict, dict)` で有限の数値だけの辞書をキーごとに加減できます（片方にしかないキーはもう片方を 0 として計算し、並びは左の順のまま右だけのキーが後ろに付く）。`normalize_values(dict)` で 0 以上の数値の合計が 1 になる割合に直し（空の辞書、負の値、合計 0 はエラー）、`range_values(dict)` で最大と最小の差、`variance_values(dict)` で母分散、`stddev_values(dict)` で標準偏差が求められます（対象は有限の数値だけの空でない辞書で、要素が 1 個なら分散と標準偏差は 0）。元の辞書は変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#70）
- 🧪 サンプル `examples/stocking.asl` を追加

### 変更

- 🔢 バージョンを `1.66.0` から `1.67.0` に更新（`asl --version` の表示も `asl 1.67.0` になる）

## v1.66.0（2026-12-24）

### 追加

- 🧺 リストの拡充 5（Phase 69）：抽出は `take_while_value(list, 値)` / `drop_while_value(list, 値)` で先頭から同じ値が続く分を取り出す・落とす（途中で別の値になったらそこで止まる）、`every_nth(list, 間隔[, 開始位置])` で間隔を空けて取り出せます（間隔は 1 以上、開始位置は省略時 0 で要素数以上なら空のリスト）。変換は `pad_start_list(list, 長さ, 値)` / `pad_end_list(list, 長さ, 値)` で指定の長さまで前後を埋め（すでに長ければ切り詰めず、長さは 0 から 1000000 まで）、`remove_range(list, 開始位置, 終了位置)` で範囲を除き（終了位置の要素は残る。範囲外はエラー）、`insert_list_at(list, 位置, list)` で位置へリストを挿入できます（位置は要素数と同じ末尾も可）。集計は `arg_min(list)` / `arg_max(list)` で最小・最大の要素の位置（0 始まり、同点は最初の位置。対象は数値だけか文字列だけの空でないリスト）、`longest_run(list)` で最長の連続を `[値, 個数]` で（同点は最初の連続。空のリストはエラー）、`all_equal(list)` で全部同じか（空のリストと要素 1 個は `true`）が分かります。変換は `prefixes(list)` で空のリストから全体まで先頭からの部分リストを短い順に返し（要素の合計は 1000000 個まで）、`flatten_deep(list)` で入れ子のリストを深さに関係なく平らにできます（辞書は要素として残し、自分自身を含むリストはエラー。結果は 1000000 個まで）。値の比べ方は `==` と同じ（1 と 1.0 は同じ、1 と `true` は別）。元のリストは変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#69）
- 🧪 サンプル `examples/queuing.asl` を追加

### 変更

- 🔢 バージョンを `1.65.0` から `1.66.0` に更新（`asl --version` の表示も `asl 1.66.0` になる）

## v1.65.0（2026-12-24）

### 追加

- 🔢 整数と割合の拡充 3（Phase 68）：判定は `is_triangular_number(整数)` で三角数か（負の数は `false`）、`is_perfect_number(整数)` で完全数か（0 以下は `false`、1000000000000 以下）、`is_palindrome_number(整数)` で回文数か（負の数は `false`）が分かります。計算は `triangular_number(整数)` で三角数（0 から 1000000 まで）、`combinations(全体, 選ぶ個数)` / `permutations(全体, 選ぶ個数)` で組み合わせと順列（全体は 0 から 1000 まで、選ぶ個数は 0 から全体まで）、`totient(整数)` でその数以下で互いに素な数の個数（1 から 1000000000000 まで）、`divisor_count(整数)` / `divisor_sum(整数)` で約数の個数と合計（0 でない 1000000000000 以下の整数で、負の数は絶対値）が求められます。変換は `digital_root(整数)` で桁の和を 1 桁になるまで繰り返した値（符号は見ず、0 は 0）、`reverse_digits(整数)` で桁を逆転した値（符号は保ち、末尾の 0 は消える）、`fraction_to_percent(分子, 分母)` で分数を割合へ（分母に 0 は渡せない）、`percent_difference(a, b)` で 2 つの値の割合の差（絶対値の平均で割り、どちらを基準にしても同じ。どちらも 0 なら 0）が得られます。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#68）
- 🧪 サンプル `examples/tallying.asl` を追加

### 変更

- 🔢 バージョンを `1.64.0` から `1.65.0` に更新（`asl --version` の表示も `asl 1.65.0` になる）

## v1.64.0（2026-12-24）

### 追加

- 🎲 乱数の拡充 4（Phase 67）：分布は `random_student_t(自由度)` の t 分布、`random_chi_squared(自由度)` のカイ二乗分布（0 以上）、`random_f_distribution(自由度, 自由度)` の F 分布（0 以上。自由度はどちらも正）、`random_pareto(形, 尺度)` のパレート分布（尺度以上で、まれに大きな値が出る。形は正、尺度は 0 以上）、`random_rayleigh(尺度)` のレイリー分布（0 以上）、`random_gumbel(位置, 尺度)` のガンベル分布、`random_logistic(位置, 尺度)` のロジスティック分布です（尺度は 0 以上で、0 なら位置そのもの）。抽選は `random_multinomial(回数, 確率)` で候補ごとの回数のリスト（合計は回数と一致。回数は 0 から 1000000 まで、確率は空でないリストの 0 以上の有限の数値で合計は正。合計が 1 でなくても割合に直す）、`random_dirichlet(α)` で合計が 1 になる割合のリスト（α は空でないリストの正の数値）が得られます。並び替えは `weighted_order(list, 重み)` で全候補の重み付き順列（重みは候補と同じ個数の 0 以上の有限の数値で合計は正。重み 0 の候補は元の順のまま最後）、`random_pairs(list)` で並び替えてから 2 つずつに分けた組（奇数個なら最後の組だけ 1 つ）、`random_rotation(list)` で開始位置だけをランダムにずらした回転（順序そのものは保つ）、`random_interleave(list, list)` でそれぞれの順序を保ちながら残りの個数に比例した確率で混ぜ合わせたリストです。どれも既存の乱数と同じ生成器の並びを使い、`seed` で種を固定すれば再現できる。元のリストは変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#67）
- 🧪 サンプル `examples/pairing.asl` を追加

### 変更

- 🔢 バージョンを `1.63.0` から `1.64.0` に更新（`asl --version` の表示も `asl 1.64.0` になる）

## v1.63.0（2026-12-24）

### 追加

- 📈 統計の拡充 4（Phase 66）：移動平均は `moving_average(list, 窓の大きさ)` で窓を 1 つずつずらした平均のリスト（個数は要素数 - 窓の大きさ + 1。窓は 1 以上で要素数以下）、`exponential_moving_average(list, 重み)` で指数移動平均（最初の値はそのまま、重みは 0 より大きく 1 以下で、1 なら元の並び）が求められます。回帰は `linear_slope(list, list)` / `linear_intercept(list, list)` で最小二乗法の直線の傾きと切片（1 つ目が横軸、2 つ目が縦軸。横軸が一定の値だけならエラー）、`r_squared(list, list)` で当てはまりの割合（0 から 1。縦軸が一定なら直線がぴったり重なるため 1）、`spearman_correlation(list, list)` で順位に直してから求める相関（同点は占める順位の平均。どちらかが一定の値だけならエラー）が得られます。分布は `gini_coefficient(list)` で偏り（0 以上の数値だけ。全部同じ・全部 0 なら 0、1 つに集まるほど 1 に近づく）、`shannon_entropy(list)` で割合に直したときの散らばり（ビット単位。0 の要素は数えず、合計が 0 ならエラー）、`standard_error(list)` で平均の標準誤差（標本の標準偏差 ÷ 要素数の平方根。2 個以上が必要で、一定の値だけなら 0）が分かります。2 つの集まりの比較は `pooled_standard_deviation(list, list)` でばらつきをまとめた標準偏差、`cohens_d(list, list)` で平均の差をそれで割った効果量（1 つ目の平均が大きいと正。長さは違っていてもよく、どちらも 2 個以上が必要。どちらも一定で平均が同じなら 0、違うならエラー）が求められます。順位は `dense_ranks(list)` で同点の次も 1 つだけ進む順位（1、2、2、3）、`competition_ranks(list)` で同点の人数分だけ次が飛ぶ順位（1、2、2、4）が得られます（どちらも小さい順に 1 から数え、元の順で返す）。対象は数値だけの空でないリストで、元のリストは並び替わりません。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#66）
- 🧪 サンプル `examples/following.asl` を追加

### 変更

- 🔢 バージョンを `1.62.0` から `1.63.0` に更新（`asl --version` の表示も `asl 1.63.0` になる）

## v1.62.0（2026-12-24）

### 追加

- 🔐 符号化とハッシュの拡充 3（Phase 65）：ハッシュは `hash_sha3_224(文字列)` で 56 桁、`hash_sha3_384(文字列)` で 96 桁、`hash_blake2s(文字列)` で 64 桁、`hash_blake2b(文字列)` で 128 桁が求められます（方式は名前に含め、同じ桁数でも方式が違えば別の値。`hash_matches(文字列, ハッシュ値, 方式)` の方式には `"sha3_224"` / `"sha3_384"` / `"blake2s"` / `"blake2b"` も書けます）。検証は `is_valid_hash(ハッシュ値[, 方式])` でハッシュ値の形として読めるかが分かります（方式を書かない場合は対応する方式のどれかの桁数、56 / 64 / 96 / 128 桁の 16 進数なら `true`。前後の空白は取り除き、大文字・小文字は区別しない。方式の書き違いはエラー）。変換は `encode_base85(文字列)` / `decode_base85(文字列)` の Base85 との往復（4 バイトを 5 文字にし、Base64 より短くなる。復号では長さが 5 の倍数より 1 多い形、使えない文字、値が大きすぎる組、同じバイト列に複数の書き方がある形は受け付けない）、`encode_base32_hex(文字列)` / `decode_base32_hex(文字列)` の Base32hex との往復（文字は 0 から 9 と A から V で、並び順が元のバイト列の順とそろう。復号では小文字と埋め無しも可で、埋めの個数が合わない形と末尾の余りビットが 0 でない形は受け付けない）、`base32_to_hex(文字列)` / `hex_to_base32(文字列)` の文字列に戻さない形同士の変換ができます。判定は `is_valid_base85(文字列)` / `is_valid_base32_hex(文字列)` で形として読めるかが分かります（中身が文字列として読めるかは見ない）。形の違う入力・文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#65）
- 🧪 サンプル `examples/binding.asl` を追加

### 変更

- 🔢 バージョンを `1.61.0` から `1.62.0` に更新（`asl --version` の表示も `asl 1.62.0` になる）

## v1.61.0（2026-12-23）

### 追加

- 🔎 正規表現の拡充 3（Phase 64）：判定は `pattern_matches_at(文字列, パターン, 位置)` で指定した位置（0 始まり、文字列の長さまで）から始まる一致があるか、`pattern_any_line_matches(文字列, パターン)` / `pattern_all_lines_match(文字列, パターン)` でいずれかの行・すべての行に一致するか（行の分け方は `split_lines` と同じで、行の無い空の文字列はどちらも `false`）、`pattern_group_count(パターン)` でグループの個数（全体は数えない）、`pattern_group_names(パターン)` で名前付きグループの名前を番号の順に求められます。抽出は `pattern_before(文字列, パターン)` / `pattern_after(文字列, パターン)` で最初の一致より前・後ろ（一致が無ければ前は文字列全体、後ろは空の文字列）、`pattern_group_all(文字列, パターン, グループ)` で全一致の指定グループ（番号か名前。一致しなかった任意のグループは空の文字列）、`pattern_find_nth(文字列, パターン, 何番目か)` で n 番目（1 始まり）の一致（無ければ空の文字列）が得られます。置換は `pattern_replace_nth(文字列, パターン, 置き換える文字列, 何番目か)` で n 番目の一致だけ、`pattern_remove_first(文字列, パターン)` / `pattern_remove_last(文字列, パターン)` で最初・最後の一致だけを取り除き、`pattern_wrap_matches(文字列, パターン, 前に付ける文字列, 後ろに付ける文字列)` で一致した部分を前後から囲めます（空の部分への一致も囲む）。指定（`"i"` / `"m"` / `"s"`）は最後の引数に書けます。指定や上限・重いパターンの拒否などの決まりは Phase 27 と同じです。位置や何番目か・グループの形の違い、無いグループ、文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#64）
- 🧪 サンプル `examples/marking.asl` を追加

### 変更

- 🔢 バージョンを `1.60.0` から `1.61.0` に更新（`asl --version` の表示も `asl 1.61.0` になる）

## v1.60.0（2026-12-23）

### 追加

- 🧾 データ形式の拡充 3（Phase 63）：検証は `is_valid_query_string(文字列)` / `is_valid_key_values(文字列)` / `is_valid_markdown_table(文字列)` / `is_valid_ini(文字列)` でそれぞれの形式として読めるかが分かります（読み取りと同じ決まりで、重なったキーなどは `false`。文字列でない引数はエラー）。INI は `parse_ini(文字列)` でセクション名をキー、キーと値の辞書を値とする辞書に（空行と `#` / `;` で始まる行は読み飛ばし、前後の空白は取り除く。値は文字列のまま。セクションの外のキーや重なったセクション・キーはエラー）、`to_ini(dict)` でその逆にできます（セクションの間には空行を 1 行入れ、空の辞書は空の文字列。値に書けるのは文字列・数値・真偽値だけ）。変換は `json_lines_to_json(文字列[, 幅])` で JSON Lines を字下げした JSON のリストに（字下げの幅は 0 から 8、省略時 2。空の文字列は `[]`）、`json_to_json_lines(文字列)` でリストの JSON を JSON Lines に（空のリストは空の文字列）、`csv_to_markdown_table(文字列[, 区切り])` / `markdown_table_to_csv(文字列[, 区切り])` で CSV と Markdown 表を行き来できます（空の CSV は空の文字列）。CSV は `format_csv(文字列[, 区切り])` で引用符や改行の形をそろえて整形し（空の CSV は空の文字列）、`sort_csv(文字列, 列[, 区切り])` で見出しの列（名前か 0 始まりの位置）の文字列の文字コード順に残りの行を並び替えられます（同じ値の行は元の順のまま）。`json_depth(値)` は値の入れ子の深さで、数値・文字列・真偽値は 0、空のリスト・辞書は 1 です。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#63）
- 🧪 サンプル `examples/packing.asl` を追加

### 変更

- 🔢 バージョンを `1.59.0` から `1.60.0` に更新（`asl --version` の表示も `asl 1.60.0` になる）

## v1.59.0（2026-12-23）

### 追加

- 📁 ファイルとパスの拡充 4（Phase 62）：パス操作は `absolute_path(パス)` で作業フォルダを基準にした絶対パス（`.` や `..` を字面のまま整理し、リンク先の解決はしない）、`split_path(パス)` で `[フォルダ, 名前]` の 2 分割（フォルダ部分が無ければ空の文字列、ルートは `["/", ""]`）、`with_path_folder(パス, フォルダ)` で置き場所の付け替え（フォルダが `.` なら名前だけ）、`add_path_prefix(パス, 付け足す部分)` で名前の先頭への付け足し（隠しファイルの先頭の点は名前の一部として残す）、`is_path_root(パス)` でルートそのものかが求められます。一覧は `list_folders([フォルダ])` で直下のフォルダ名、`list_regular_files([フォルダ])` で直下の通常ファイル名を文字コード順に返し（引数なしは作業フォルダ。リンクはどちらの一覧にも入れない）、判定は `is_empty_folder(パス)` / `is_empty_file(パス)` で空のフォルダ・空のファイルか、`is_symlink_path(パス)` でリンクか（無いものや種類の違うものは `false`）、`read_link(パス)` でリンク先の文字列が得られます（リンクでなければエラー）。選択は `newest_file(フォルダ)` で直下の通常ファイルのうち更新日時が最も新しいもの、`largest_file(フォルダ)` で最も大きいものの名前を返し（同点は名前の小さい方。無ければ `None`）。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#62）
- 🧪 サンプル `examples/labeling.asl` を追加

### 変更

- 🔢 バージョンを `1.58.0` から `1.59.0` に更新（`asl --version` の表示も `asl 1.59.0` になる）

## v1.58.0（2026-12-23）

### 追加

- 📅 日付と時刻の拡充 4（Phase 61）：暦は `month_calendar(年, 月)` で月曜始まりの週ごとの日付の並び（月の外の日は 0 で埋める）、`days_in_year(日付)` でその年の日数（うるう年は 366）、`next_weekday(日付, 曜日番号)` / `prev_weekday(日付, 曜日番号)` でその日を含めない前後の同じ曜日（曜日番号は月曜が 1・日曜が 7。日時入力は時刻を保つ）が求められます。年度は `fiscal_year(日付)` / `fiscal_quarter(日付)` で 4 月始まりの年度とその四半期（4〜6 月が 1、1〜3 月が 4）が分かります。表示は `japanese_era(日付)` で元号（改元の日から切り替え、1 年目は元年。明治より前はエラー）、`eto(日付)` で干支（年の初めで切り替え、立春は見ない）、`zodiac_sign(日付)` で星座、`season(日付)` で季節（3〜5 月が春、12〜2 月が冬）、`relative_day_text(日付, 基準日)` で今日・明日・明後日・昨日・一昨日・何日後・何日前の言い方が得られます。期間は `overlap_days(開始, 終了, 開始, 終了)` で両端を含む期間同士の重なりの日数（重ならなければ 0）、`month_range(開始, 終了)` で両端の月を含む「年-月」の並び（逆向きは空のリスト）が求められます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#61）
- 🧪 サンプル `examples/seasons.asl` を追加

### 変更

- 🔢 バージョンを `1.57.0` から `1.58.0` に更新（`asl --version` の表示も `asl 1.58.0` になる）

## v1.57.0（2026-12-23）

### 追加

- 🔤 文字列の拡充 5（Phase 60）：変換は `snake_case(文字列)` / `camel_case(文字列)` / `kebab_case(文字列)` で識別子の形式へそろえられます（空白・記号の区切りと、大文字で始まる単語の境目で分ける。`HTTPServer` は `http_server` になり、単語が無ければ空の文字列）。`normalize_text(文字列[, 形式])` は Unicode 正規化（形式は `"NFC"` / `"NFD"` / `"NFKC"` / `"NFKD"` で省略時は `"NFC"`）、`strip_accents(文字列)` はアクセントや濁点の除去（`café` は `cafe`、`が` は `か` になる）、`squeeze_chars(文字列[, 対象文字])` は同じ文字の連続の圧縮（対象文字を書いた場合はその文字だけ）、`rotate_text(文字列, 文字数)` は先頭の文字を末尾へ回す回転（負の数は逆向き、文字数以上の指定は一周分を差し引く）です。分割は `split_chunks(文字列, 文字数)` で指定の文字数ずつの塊（最後の塊は短くなることがあり、空の文字列は空のリスト）、`split_sentences(文字列)` で文末の記号（。！？.!?）ごとの文（記号は文に残り、数字に挟まれたピリオドは区切りにせず、文の前後の空白は取り除く）、`partition_text(文字列, 区切り)` / `rpartition_text(文字列, 区切り)` で区切りの最初・最後の場所での `[前, 区切り, 後ろ]` の 3 分割（区切りが無ければ区切りと片側が空の文字列）です。判定は `is_ascii(文字列)` で ASCII の文字だけか（空の文字列は `true`）、`is_alphanumeric(文字列)` で文字と十進数字だけか（空の文字列は `false`）が分かります。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#60）
- 🧪 サンプル `examples/naming.asl` を追加

### 変更

- 🔢 バージョンを `1.56.0` から `1.57.0` に更新（`asl --version` の表示も `asl 1.57.0` になる）

## v1.56.0（2026-12-23）

### 追加

- 📖 辞書の拡充 4（Phase 59）：変換は `map_keys(dict, "lower")` でキーの変換（変換は `"upper"` / `"lower"` / `"trim"` で指定し、変換後のキーが空になったり重なったりしたらエラー）、`suffix_keys(dict, 接尾辞)` で全てのキーへの接尾辞付け、`strip_key_prefix(dict, 接頭辞)` で接頭辞の付いたキーだけ接頭辞を外す（付いていないキーはそのまま。接頭辞だけのキーと、外した後の重なりはエラー）、`unflatten_dict(dict[, 区切り])` で平ら化したキーを区切り（省略時は `.`）で分けて入れ子に戻すことができます（空の部分や、値と入れ子の衝突はエラー）。集計は `value_counts(dict)` で文字列の値ごとの件数（文字列でない値はキー名付きで知らせる）、`median_values(dict)` で値の中央値（空の辞書はエラー）、`product_values(dict)` で値の積（空の辞書は 1）が求められます。検索は `top_entries(dict, 個数)` / `bottom_entries(dict, 個数)` で値の大きい順・小さい順の上位・下位の`key` / `value` の組のリスト（数値だけ・文字列だけの辞書が対象で、同点は元の順。個数が要素数より多ければある分だけ）、`has_path(dict, パス)` で入れ子のパスがあるか、`set_path(dict, パス, 値)` でパスへ値を置いた新しい辞書（途中の辞書が無ければ作り、途中が辞書でない値ならエラー）、`remove_path(dict, パス)` でパスの先を取り除いた新しい辞書（空になった親は残る）、`dict_diff(dict, dict)` で `added` / `removed` / `changed` のキー一覧の辞書が得られます。集計は有限の数値だけが対象で、値の比べ方は `==` と同じです。どれも元の辞書は変えず、中身の値は参照で受け渡します。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#59）
- 🧪 サンプル `examples/cabinet.asl` を追加

### 変更

- 🔢 バージョンを `1.55.0` から `1.56.0` に更新（`asl --version` の表示も `asl 1.56.0` になる）

## v1.55.0（2026-12-23）

### 追加

- 🧺 リストの拡充 4（Phase 58）：変換は `dedupe_adjacent(list)` で隣り合って同じ値が続く分だけを 1 個に圧縮（離れた場所の同じ値は残る）、`runs_of(list)` で同じ値の連続を `[値, 個数]` の組のリストにできます。分割は `split_by_value(list, 値)` で区切りの値の場所で分け（区切り自体は除き、先頭・末尾・連続した区切りの前後には空のリストが残る。空のリストは空のリスト 1 個のリストになる）、`pair_up(list)` で先頭から 2 個ずつの組に分けられます（奇数個なら最後の組は 1 個だけ）。検索は `indices_of(list, 値)` で値が現れる位置（0 始まり）をすべて返し（無ければ空のリスト）、`starts_with_list(list, list)` / `ends_with_list(list, list)` で先頭・末尾がその並びで始まる・終わるか（空のリストはどちらにも一致し、相手の方が長ければ `false`）、`common_prefix(list)` / `common_suffix(list)` でリストのリストに共通する先頭・末尾の部分が求められます（要素は最初のリストのものを返し、空のリストを渡したら空のリスト。要素がリストでなければエラー）。移動は `move_to_front(list, 位置)` / `move_to_back(list, 位置)` で位置（0 始まり）の要素を先頭・末尾へ移せます（範囲外はエラー）。並びは `is_sorted_list(list[, 向き])` で小さい順に並んでいるかを確認でき（向きは `"desc"` で大きい順、同じ値が並んでいても並んでいるとみなす）、`insert_sorted(list, 値)` で小さい順に並んだリストへ並びを保つ位置へ値を入れられます（同じ値がある場合はその後ろへ入る。並んでいないリストはエラー）。並びの対象は数値だけか文字列だけのリストで、値の比べ方は `==` と同じ（1 と 1.0 は同じ、1 と `true` は別）。元のリストは変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#58）
- 🧪 サンプル `examples/lining.asl` を追加

### 変更

- 🔢 バージョンを `1.54.0` から `1.55.0` に更新（`asl --version` の表示も `asl 1.55.0` になる）

## v1.54.0（2026-12-23）

### 追加

- 🔢 整数と割合の拡充 2 の組み込み（Phase 57、#57）：整数の性質は `is_perfect_square(整数)` で平方数か（負の数は `false`）、`is_perfect_cube(整数)` で立方数か（負の立方数も `true`）、`integer_sqrt(整数)` で平方根の切り捨て（0 以上）が分かります。素数は `next_prime(整数)` でその数より大きい最小の素数、`prev_prime(整数)` でその数より小さい最大の素数（無ければ `None`、どちらも 1000000000000 以下）、`prime_count(整数)` でその数以下の素数の個数（0 から 10000000 まで）が求められます。進数は `to_base(整数, 進数)` で 2 から 36 進数の文字列へ（英字は小文字、負の数は符号付き）、`from_base(文字列, 進数)` でその逆（大文字も可。接頭辞・空白・下線入りは受け付けない）、`digits_of(整数[, 進数])` で大きい桁から並べた桁のリスト（符号は見ず、0 は `[0]`、進数の省略時は 10）、`from_digits(list[, 進数])` で桁のリストから整数へ戻せます（桁は 0 から進数-1 まで、空のリストはエラー）。割合は `simplify_fraction(分子, 分母)` で約分した分数を`[分子, 分母]` のリストで返し（分母は正にそろえ、0 は渡せない）、`percent_to_fraction(割合)` で割合を分数へ直し（12.5% は `[1, 8]`）、`compound_percent(値, 割合, 回数)` で割合の増減を繰り返したあとの値（回数は 0 から 100000 まで）が求められます。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/reckoning.asl` を追加

### 変更

- 🔢 バージョンを `1.53.0` から `1.54.0` に更新（`asl --version` の表示も `asl 1.54.0` になる）

## v1.53.0（2026-12-23）

### 追加

- 🎲 乱数の拡充 3 の組み込み（Phase 56、#56）：`weighted_choices(list, 重み, 個数)` で重み付きの復元抽出（個数は 0 から 1000000 まで）、`weighted_sample(list, 重み, 個数)` で重み付きの重複なし抽出（個数は重みのある候補の数まで、引いた順に返す）ができます（重みは候補と同じ個数の 0 以上の有限の数値で、合計は正。重み 0 の候補は選ばれない）。並び替えは `random_partition(list, グループ数)` で並び替えてから順番に配るグループ分け（グループ数は 1 から 10000 まで、各グループの個数の差は最大でも 1）、`random_derangement(list)` でどの要素も元の位置に残らない並び替え（要素 1 個のリストはエラー、同じ値が複数あっても位置で判定）、`random_order(個数)` で 0 から個数-1 までの位置の順列（個数は 0 から 1000000 まで）です。分布は `random_lognormal(平均, 標準偏差)` の対数正規分布（対数を取るとその平均・標準偏差の正規分布になる）、`random_beta(α, β)` の 0 から 1 までのベータ分布（α・β は正）、`random_gamma(形, 尺度)` のガンマ分布（形は正、尺度は 0 以上）、`random_weibull(形, 尺度)` のワイブル分布（形は正、尺度は 0 以上）、`random_cauchy(位置, 尺度)` のコーシー分布、`random_laplace(位置, 尺度)` のラプラス分布（尺度は 0 以上）、`random_negative_binomial(成功回数, 確率)` の負の二項分布（指定回数成功するまでの失敗の回数で、成功回数は 0 から 1000000 まで、確率は 0 より大きい）、`random_hypergeometric(全体, 当たり, 引く個数)` の超幾何分布（戻さずに引いたときの当たりの個数で、引く個数は 1000000 まで）です。どれも既存の乱数と同じ生成器の並びを使い、`seed` で種を固定すれば再現できる。元のリストは変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/teams.asl` を追加

### 変更

- 🎲 バージョンを `1.52.0` から `1.53.0` に更新（`asl --version` の表示も `asl 1.53.0` になる）

## v1.52.0（2026-12-23）

### 追加

- 📈 統計の拡充 3 の組み込み（Phase 55、#55）：`skewness(list)` で歪度、`excess_kurtosis(list)` で超過尖度（どちらも母集団のモーメントで、一定の値だけのリストはエラー）、`midrange(list)` / `midhinge(list)` / `trimean(list)` で中点系の代表値、`quintiles(list)` で五分位数、`ranks(list)` で順位（同じ値は占める順位の平均）、`percentile_rank(list, 値)` で百分位順位（同じ値の半分を数え、範囲外の値は 0 と 100）、`z_scores(list)` で標準化（一定の値だけなら全部 0）、`winsorized_mean(list, 割合)` でウィンザー化平均（割合は 0 以上 50 未満、寄せる個数は切り捨て）、`weighted_mean(list, 重み)` で重み付き平均（重みは 0 以上で合計は正）、`histogram_counts(list, 区間数)` で区間ごとの個数（区間数は 1 から 10000 までの整数、最大値は最後の区間に入る）、`iqr_outliers(list)` で四分位範囲の 1.5 倍を超えた外れ値（元の順）が求められます。対象は数値だけの空でない有限のリストで、元のリストは並び替わりません。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/standings.asl` を追加

### 変更

- 📈 バージョンを `1.51.0` から `1.52.0` に更新（`asl --version` の表示も `asl 1.52.0` になる）

## v1.51.0（2026-12-23）

### 追加

- 🔐 符号化とハッシュの拡充 2 の組み込み（Phase 54、#54）：`hash_sha224(文字列)` で 56 桁、`hash_sha3_256(文字列)` で 64 桁、`hash_sha3_512(文字列)` で 128 桁のハッシュが求められます（方式は名前に含め、64 桁でも SHA-256 と SHA3-256 は別の値）。判定は `is_valid_base64_url(文字列)` / `is_valid_base32(文字列)` で形として読めるかが分かります（中身が文字列として読めるかは見ない）。変換は `encode_base32(文字列)` / `decode_base32(文字列)` の Base32 との往復（大文字と数字 2 から 7 で書き `=` の埋めを付け、復号では小文字と埋め無しも可。埋めの個数が合わない形と末尾の余りビットが 0 でない形は受け付けない）、`base64_to_base64_url(文字列)` / `base64_url_to_base64(文字列)` / `hex_to_base64_url(文字列)` / `base64_url_to_hex(文字列)` の文字列に戻さない形同士の変換、`encode_url_plus(文字列)` / `decode_url_plus(文字列)` の空白を `+` にするフォーム形式の URL 符号化（`+` そのものは `%2B` で、既存の `encode_url` / `decode_url` の決まりは変わらない）ができます。照合は `checksum_matches(文字列, 数[, 種類])` でチェックサムと比べ（種類は `"crc32"` / `"adler32"` で省略時は CRC32。比べる数は 0 から 4294967295 までの整数）、`hash_matches(文字列, ハッシュ値, 方式)` の 3 つ目の引数で方式（`"sha224"` / `"sha256"` / `"sha384"` / `"sha512"` / `"sha3_256"` / `"sha3_512"`）を指定できます（方式を書かない場合は従来どおり長さから SHA-256 / SHA-384 / SHA-512 を決める）。形の違う入力・文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/stamping.asl` を追加

### 変更

- 🔐 バージョンを `1.50.0` から `1.51.0` に更新（`asl --version` の表示も `asl 1.51.0` になる）

## v1.50.0（2026-12-23）

### 追加

- 🔎 正規表現の拡充 2 の組み込み（Phase 53、#53）：`pattern_starts_with(文字列, パターン)` で先頭から一致するか、`pattern_ends_with(文字列, パターン)` で末尾で終わる一致があるか（重なった一致も見落とさない）、`pattern_matches_empty(パターン)` で空の文字列に一致するかが分かります。抽出は `pattern_find_from(文字列, パターン, 開始位置)` で位置を指定した最初の一致（開始位置は 0 から文字列の長さまで。無ければ空の文字列）、`pattern_positions(文字列, パターン)` ですべての一致の開始位置、`pattern_spans(文字列, パターン)` で開始・終了位置の組（終了位置の文字は含まない）、`pattern_named_groups_all(文字列, パターン)` で名前付きグループの辞書のリスト、`pattern_group(文字列, パターン, グループ)` で番号（0 は全体）か名前で指定したグループ 1 件、`pattern_lines_matching(文字列, パターン)` で一致する行（分け方は `split_lines` と同じ）、`pattern_split_keep(文字列, パターン)` で区切りを残した分割ができます。一致しない抽出は空の文字列か空のリストで、一致しなかったグループは空の文字列です。置換は `pattern_replace_last(文字列, パターン, 置き換える文字列)` で最後の 1 件だけ、`pattern_replace_group(文字列, パターン, グループ, 置き換える文字列)` で各一致の指定したグループだけ（置き換える文字列の `$1` などは一致全体を基準にし、一致しなかった任意のグループはそのまま）、`pattern_mask(文字列, パターン[, 伏せる文字])` で一致した部分を同じ文字数の伏せ字（省略時は `*`、伏せる文字は 1 文字、空の部分への一致はそのまま）にできます。指定（`"i"` / `"m"` / `"s"`）は最後の引数に書けますが、`pattern_mask` で指定を書く場合は伏せる文字も書きます。指定や上限・重いパターンの拒否などの決まりは Phase 27 と同じです。開始位置やグループの形の違い、無いグループ、伏せる文字の形の違い、文字列でない引数や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/finding.asl` を追加

### 変更

- 🔎 バージョンを `1.49.0` から `1.50.0` に更新（`asl --version` の表示も `asl 1.50.0` になる）

## v1.49.0（2026-12-23）

### 追加

- 🧾 データ形式の拡充 2（Phase 52）：`is_valid_json_lines(文字列)` で JSON Lines として読めるか（空の文字列と空行だけは `true`、`null` を含む行は `false`）、`sort_json(文字列[, 幅])` / `to_json_sorted(値[, 幅])` で入れ子の辞書も含めてキーを文字コード順に並び替えた JSON（字下げの幅は 0 から 8、省略時 2。元の辞書の順は変わらない）、`json_keys(文字列)` で辞書の JSON のキー一覧が分かります。CSV は `csv_shape(文字列[, 区切り])` で見出し行も含めた行数と列数を `{"rows": 行数, "columns": 列数}` で返し（空の CSV はどちらも 0）、`csv_to_json(文字列[, 区切り])` で見出し行を使う辞書のリストを字下げした JSON に、`json_to_csv(文字列[, 区切り])` で辞書のリストか行のリストの JSON を CSV に変換できます（空のリストは空の文字列。値が入れ子の場合はエラー）。クエリ文字列は `parse_query_string(文字列)` で辞書に（先頭の `?` は読み飛ばし、`+` は空白、`=` の無い組は空の値）、`to_query_string(dict)` で辞書から作れます（空白は `+`、空の辞書は空の文字列）。キーと値の行は `parse_key_values(文字列)` で「キー=値」の行を辞書に（空行と `#` で始まる行は読み飛ばし、前後の空白は取り除く）、`to_key_values(dict)` で各行に改行を付けた文字列にできます。Markdown 表は `to_markdown_table(行のリスト)` で 1 行目を見出しにした表に（セル中の `|` は `\|`、空のリストは空の文字列）、`parse_markdown_table(文字列)` で行のリストに戻せます（前後の空行は読み飛ばし、両端の `|` は有っても無くてもよい）。重なったキー、列数の違い、形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#52）
- 🧪 サンプル `examples/exchange.asl` を追加

### 変更

- 🧾 バージョンを `1.48.0` から `1.49.0` に更新（`asl --version` の表示も `asl 1.49.0` になる）

## v1.48.0（2026-12-23）

### 追加

- 📁 ファイルとパスの拡充 3（Phase 51）：`path_ancestors(パス)` で近い順の親フォルダのリスト（`.` や `..` を字面のまま整理してから求め、`.` 自身は空のリスト）、`path_depth(パス)` でルートを除く部分の数（`.` は 0）が分かります。拡張子は `path_extensions(パス)` で点なしの拡張子のリスト（`archive.tar.gz` は `["tar", "gz"]`、隠しファイルの先頭の点は拡張子にしない）、`strip_extensions(パス)` で拡張子をすべて取り除いたパス（隠しファイルの先頭の点は名前の一部として残す）が求められます。判定は `is_relative_path(パス)` で相対パスか、`is_hidden_path(パス)` で途中に隠し部分（`.` や `..` 以外で点から始まる部分）があるか、`has_extension(パス[, 拡張子])` で拡張子の有無や指定の拡張子かどうか（点付きでも可、大文字・小文字は区別する）が分かります。比較は `is_same_path(a, b)` で整理後に同じ場所か（絶対パスと相対パスは `false`）、`is_path_inside(パス, フォルダ)` でフォルダの中にあるか（フォルダ自身は含まない）、`common_path(a, b)` で共通の置き場所（絶対パス同士・相対パス同士だけ、共通部分がなければ相対パスでは `.`、絶対パスではルート）が求められます。名前の整理は `with_path_name(パス, 名前)` で最後の名前の付け替え、`add_path_suffix(パス, 部分)` で最後の拡張子の前への付け足しができます。どれも実在は確かめず、リンク先や大文字・小文字の同一視はしません。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される（#51）
- 🧪 サンプル `examples/shelving.asl` を追加

### 変更

- 📁 バージョンを `1.47.0` から `1.48.0` に更新（`asl --version` の表示も `asl 1.48.0` になる）

## v1.47.0（2026-12-23）

### 追加

- 📅 日付と時刻の拡充 3（Phase 50）：`is_valid_date(文字列)` / `is_valid_datetime(文字列)` で日付だけの形・時刻つきの形として読めるかを判定でき（存在しない日付・時刻は `false`、文字列でない引数はエラー）、`is_before(a, b)` / `is_after(a, b)` で時刻まで比べた前後（日付だけの入力は 0 時で、同じ時刻はどちらも `false`）、`is_same_day(a, b)` で日付部分が同じ日かどうかが分かります。範囲は `is_between_dates(値, 下限, 上限)` で両端を含む判定、`clamp_date(値, 下限, 上限)` で範囲への寄せ（選ばれた側の形のまま返し、下限が上限より後はエラー）、`date_range(開始, 終了)` で日付部分だけを見た両端を含む日付の並び（開始が終了より後は空のリスト、結果は 1000000 個まで）が求められます。暦は `nth_weekday_of_month(年, 月, 曜日番号, 何番目か)` で第何曜日（曜日番号は月曜が 1・日曜が 7、何番目かは 1 から 5 または末尾から数える -1 から -5 で、その月にない曜日はエラー）、`start_of_quarter(日付)` / `end_of_quarter(日付)` で四半期の初めと終わり（日付だけの入力は日付のまま、日時入力は時刻を保って日時で返す）、`age_on(誕生日, 対象日)` で満年齢（日付部分だけを見て、対象日が誕生日より前はエラー。2 月 29 日生まれはうるう年でない年は3 月 1 日に年を取るものとして数える）が求められます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/almanac.asl` を追加

### 変更

- 📅 バージョンを `1.46.0` から `1.47.0` に更新（`asl --version` の表示も `asl 1.47.0` になる）

## v1.46.0（2026-12-23）

### 追加

- 🔤 文字列の拡充 4 の組み込み（Phase 49、#49）：`is_blank(文字列)` で空か空白だけか、`is_digits(文字列)` で全角を含む十進数字だけか、`is_letters(文字列)` で仮名・漢字・アルファベットなどの文字だけか、`is_palindrome(文字列)` で回文かを確認でき、`capitalize_text(文字列)` で先頭の 1 文字だけを大文字に、`title_case(文字列)` で単語ごとに先頭を大文字・残りを小文字に、`swap_case(文字列)` で大文字と小文字を入れ替え、`reverse_text(文字列)` で文字の並びを逆にできます。`collapse_spaces(文字列)` は空白（改行や全角空白を含む）の連続を半角空白 1 つにそろえて前後を取り除き、`truncate_text(文字列, 文字数[, 省略記号])` は省略記号（省略時は `…`）を含めて指定の文字数に切り詰め（収まる場合はそのまま）、`ensure_prefix(文字列, 部分)` / `ensure_suffix(文字列, 部分)` は先頭・末尾にその部分が無ければ付けます。空の文字列は `is_blank` と `is_palindrome` だけ `true` で、数字だけ・文字だけとは言いません。回文は大小・空白も含めてそのまま比べます。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/nameplates.asl` を追加

### 変更

- 🔤 バージョンを `1.45.0` から `1.46.0` に更新（`asl --version` の表示も `asl 1.46.0` になる）

## v1.45.0（2026-12-23）

### 追加

- 📖 辞書の拡充 3 の組み込み（Phase 48、#48）：`sum_values(dict)` で値の合計（空の辞書は 0）、`average_values(dict)` で平均（空の辞書はエラー）、`min_entry(dict)` / `max_entry(dict)` で最小・最大の `key` / `value` の組（数値だけ・文字列だけの辞書が対象で、同点は先に現れたキー）、`type_counts(dict)` で `type_of` と同じ日本語の型名ごとの件数、`common_keys(dict, dict)` で共通のキー、`diff_keys(dict, dict)` で左だけにあるキー、`changed_keys(dict, dict)` で共通だが値の違うキー（比べ方は `==` と同じで、並びは左の順）、`deep_merge(dict, dict)` で両方とも辞書のキーは中まで結合する深い結合、`flatten_dict(dict[, 区切り])` で入れ子を区切り（省略時は `.`）でつないだキーに平ら化（空の辞書とリストは値のまま残し、キーの重なりはエラー）、`prefix_keys(dict, 接頭辞)` で全てのキーへの接頭辞付け、`scale_values(dict, 倍率)` で全ての値への倍率変換ができます。集計と倍率変換は有限の数値だけが対象です。どれも元の辞書は変えず、中身の値は参照で受け渡します。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/pantry_totals.asl` を追加

### 変更

- 📖 バージョンを `1.44.0` から `1.45.0` に更新（`asl --version` の表示も `asl 1.45.0` になる）

## v1.44.0（2026-12-23）

### 追加

- 🧺 リストの拡充 3 の組み込み（Phase 47、#47）：`map_list(list, 変換)` で要素の変換（変換は `"text"` / `"number"` / `"upper"` / `"lower"` / `"trim"` / `"abs"` / `"negate"` の名前で指定）、`filter_list_type(list, 型)` で型による絞り込み（型は `type_of` と同じ日本語の型名）、`partition_value(list, 値)` で合うものと合わないものの2 つのリストへの分割（比べ方は `==` と同じ）、`split_at(list, 位置)` で位置での分割（位置の要素は後ろ側で、0 から要素数まで）、`windows(list, 大きさ)` で 1 つずつずらした窓のリスト（大きさが要素数より多ければ空）、`concat_lists(list, list, ...)` で 2 個以上のリストの結合（結果は 1000000 個まで）、`interleave(list, list)` で交互の結合（長さが違えば余りはそのまま後ろに付く）、`transpose(list)` で行と列の入れ替え（行の長さはそろえる）、`unzip_lists(list)` で 2 個の組のリストを1 つ目同士・2 つ目同士に分ける、`enumerate_list(list)` で 0 始まりの`index` と `value` の辞書のリスト、`cumulative_sum(list)` で累積和、`differences(list)` で隣との差が求められます。累積和と差は有限の数値だけのリストが対象です。どれも元のリストは変えず、中身の値は参照で受け渡します。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/arranging.asl` を追加

### 変更

- 🧺 バージョンを `1.43.0` から `1.44.0` に更新（`asl --version` の表示も `asl 1.44.0` になる）

## v1.43.0（2026-12-23）

### 追加

- 🔢 数値の拡充 3 の組み込み（Phase 46、#46）：`factorial(整数)` で階乗（0 から 1000 まで）、`is_prime(整数)` で素数判定（2 未満は `false`）、`divisors(整数)` で正の約数の小さい順のリスト（0 でない1000000000000 以下の整数が対象で、負の数は絶対値の約数）、`prime_factors(整数)` で重複も含めた素因数のリスト（1 は空のリスト、1 から 1000000000000 まで）、`digit_sum(整数)` / `digit_count(整数)` で各桁の和と桁数（符号は見ず、0 は和が 0 で桁数が 1）、`is_multiple_of(a, b)` で倍数判定（b に 0 は渡せない）、`is_coprime(a, b)` で互いに素かの判定ができます。割合は `percent_of(全体, 部分)` で部分が全体の何%か、`percent_change(もと, あと)` で変化率（もとの値の絶対値で割る）、`increase_by_percent(値, 割合)` / `decrease_by_percent(値, 割合)` で割合だけ増減した値が求められます（全体・もとの値に 0 は渡せない）。整数まわりは整数値の小数も受け付け、割合まわりは有限の数値だけを扱います。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/portioning.asl` を追加

### 変更

- 🔢 バージョンを `1.42.0` から `1.43.0` に更新（`asl --version` の表示も `asl 1.43.0` になる）

## v1.42.0（2026-12-23）

### 追加

- 🎲 乱数の拡充 2 の組み込み（Phase 45、#45）：`weighted_choice(list, 重み)` で重み付きの抽選（重みは候補と同じ個数の 0 以上の有限の数値で、合計は正。重み 0 の候補は選ばれない）、`random_choices(list, 個数)` で復元抽出（個数は 0 から 1000000 まで）、`random_chance(確率)` で確率判定（確率は 0 から 1 まで）。分布は `random_normal(平均, 標準偏差)` の正規分布（標準偏差は 0 以上）、`random_triangular(下限, 上限[, 最頻値])` の三角分布（最頻値の省略時は中央）、`random_exponential(平均)` の指数分布（平均は正）、`random_poisson(平均)` のポアソン分布（平均は 0 から 100 まで）、`random_binomial(回数, 確率)` の二項分布（回数は 0 から 1000000 まで）、`random_geometric(確率)` の幾何分布（初めて成功するまでの回数で、確率は 0 より大きい）。`roll_dice(個数, 面数)` はサイコロの出目のリスト（個数は 0 から 10000 まで）、`random_lottery(個数, 最大値)` は 1 から最大値までを重複なしで引いた小さい順のリスト、`random_walk(歩数)` は 0 から 1 歩ごとに +1 / -1 した位置のリスト（歩数は 0 から 1000000 まで）。どれも既存の乱数と同じ生成器の並びを使い、`seed` で種を固定すれば再現できる。元のリストは変えない。形の違う入力や引数の個数違いは行番号付きの日本語エラー（`try` / `rescue` で受け止められる）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/raffle.asl` を追加

### 変更

- 🔢 バージョンを `1.41.0` から `1.42.0` に更新（`asl --version` の表示も `asl 1.42.0` になる）

## v1.41.0（2026-12-23）

### 追加

- 📈 統計の拡充 2 の組み込み（Phase 44、#44）：`value_range(list)` で範囲（最大 - 最小）、`interquartile_range(list)` で四分位範囲（第 3 四分位数 - 第 1 四分位数）、`mean_absolute_deviation(list)` / `median_absolute_deviation(list)` で平均・中央値からの絶対偏差の平均・中央値、`coefficient_of_variation(list)` で変動係数（母集団の標準偏差 ÷ 平均の絶対値。平均が 0 のリストはエラー）が求められる。平均の種類は `geometric_mean(list)` / `harmonic_mean(list)` の幾何・調和平均（正の数値だけのリストが対象。すべて同じ値なら幾何平均もその値）、`root_mean_square(list)` の二乗平均（2 乗の平均の平方根）、`trimmed_mean(list, 割合)` の刈り込み平均（並び替えた両端から割合の分だけ切り取って平均する。割合は 0 以上 50 未満の有限の数値で、切り取る個数は割合から切り捨てて決めるため、要素が少ないと切り取らないことがある）。`deciles(list)` は 10% 刻みの十分位数 9 個のリスト（`percentile` と同じ線形補間）。2 つのリストの関係は `covariance(list, list)` / `sample_covariance(list, list)` の共分散（母集団は要素数、標本は要素数 - 1 で割る。標本は 2 個以上が必要）、`correlation(list, list)` の相関（-1 から 1。一定の値だけのリストを含むとエラー）で分かる。対象は数値だけ（真偽値は除く）の空でない有限のリストで、2 つのリストは同じ長さ。並び替えは写しに対して行い元のリストは変えない。空のリスト、数値でない・有限でない要素、正でない要素、割合の範囲外、長さの違うリスト、大きすぎる計算結果、リストでない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/distribution.asl` を追加

### 変更

- 🔢 バージョンを `1.40.0` から `1.41.0` に更新（`asl --version` の表示も `asl 1.41.0` になる）

## v1.40.0（2026-12-23）

### 追加

- 🔐 符号化とハッシュの拡充の組み込み（Phase 43、#43）：`hash_sha384(文字列)` で 96 桁のハッシュ、`checksum_crc32(文字列)` / `checksum_adler32(文字列)` で壊れていないかを確認する短い数（0 以上の整数）が分かる（チェックサムは改ざんの防止には使えない）。`is_valid_base64(文字列)` / `is_valid_hex(文字列)` / `is_valid_url_encoded(文字列)` は形として読めるかを `true` / `false` で返す（中身が文字列として読めるかは見ない。文字列でない引数はエラー）。`encode_base64_url(文字列)` / `decode_base64_url(文字列)` は URL に置ける Base64（`-` と `_` を使い `=` の埋めは付けない。復号では埋めが有ってもよく、標準の `+` と `/` は受け付けない）。`base64_to_hex(文字列)` / `hex_to_base64(文字列)` は文字列に戻さずバイト列のまま形だけ変える。`encode_html(文字列)` / `decode_html(文字列)` は HTML の中で文字として表示される形との往復。`hash_matches(文字列, ハッシュ値)` は長さ（64 / 96 / 128 桁）から方式（SHA-256 / SHA-384 / SHA-512）を決めて比べ、大文字・小文字は区別しない。形の違う入力・文字列でない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/sealing.asl` を追加

### 変更

- 🔢 バージョンを `1.39.0` から `1.40.0` に更新（`asl --version` の表示も `asl 1.40.0` になる）

## v1.39.0（2026-12-23）

### 追加

- 🔎 正規表現の拡充の組み込み（Phase 42、#42）：`pattern_count(文字列, パターン)` で一致の数、`pattern_find_last` で最後の一致（無ければ空の文字列）、`pattern_position` / `pattern_last_position` で最初・最後の一致の位置（0 始まり、無ければ -1）が分かる。`pattern_groups_all` はすべての一致をグループのリストのリストで、`pattern_named_groups` は最初の一致の名前付きグループを辞書で返す（一致しなければ空の辞書、一致しなかったグループは空の文字列）。置換は `pattern_replace_first`（最初の 1 件だけ）、`pattern_replace_times(文字列, パターン, 置き換える文字列, 回数)`（左から指定の回数まで。0 はそのまま、見つかった数より多い回数はある分だけ）、`pattern_remove`（一致をすべて取り除く）。`pattern_split_limit(文字列, パターン, 件数)` は件数の上限までで分け、残りは最後の要素にそのまま残す（1 はそのまま）。`pattern_escape(文字列)` は記号を文字そのものとして探せる形に変え、`is_valid_pattern(パターン)` は使えるパターンかを `true` / `false` で返す（空・長すぎる・形の誤り・重すぎる形・知らない指定は `false`。文字列でない引数はエラー）。指定（`"i"` / `"m"` / `"s"`）や上限・重いパターンの拒否などの決まりは Phase 27 と同じ。回数・件数の範囲外や整数でない値・文字列でない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/searching.asl` を追加

### 変更

- 🔢 バージョンを `1.38.0` から `1.39.0` に更新（`asl --version` の表示も `asl 1.39.0` になる）

## v1.38.0（2026-12-23）

### 追加

- 🧾 データ形式の拡充の組み込み（Phase 41、#41）：`is_valid_json(文字列)` で JSON として読めるかが分かる（言語に無い `null` を含む形や `NaN` のような定数は、読めないものとして `false`。文字列でない引数はエラー）。`format_json(文字列)` は字下げして整形し、`minify_json(文字列)` は空白を除いて圧縮する（どちらも `parse_json` と同じ決まりで読み、キーの順と日本語はそのまま）。`to_json_pretty(値)` は値を字下げして書く（整形の幅は 2 番目の引数で 0 から 8 の整数、省略時は 2。最後に改行は付けない）。1 行に 1 件の JSON Lines は `parse_json_lines(文字列)` で値のリストに、`to_json_lines(リスト)` で各行に改行を付けた文字列にできる（空行は読み飛ばし、読めない行は JSON Lines の中の行番号付きで知らせる。空のリストは空の文字列）。CSV は `is_valid_csv(文字列)` で列数のそろった形か（空の文字列は `true`）、`csv_header(文字列)` で最初の行（見出し）が分かる（空の CSV は空のリスト）。CSV の読み書き 4 件（`parse_csv` / `to_csv` / `parse_csv_records` / `to_csv_records`）は 2 番目の引数で区切り文字を指定できるようになった（省略時はカンマ。`";"` のような 1 文字か、タブ区切りの `"tab"`。引用符・改行などは区切りにできない。区切り文字を含む値は引用符で囲んで書く）。読めない JSON・`null`・字下げの幅の範囲外や整数でない幅・区切り文字の形の違い・文字列やリストでない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/ledger.asl` を追加

### 変更

- 🔢 バージョンを `1.37.0` から `1.38.0` に更新（`asl --version` の表示も `asl 1.38.0` になる）

## v1.37.0（2026-12-23）

### 追加

- 📁 ファイルとパスの拡充 2 の組み込み（Phase 40、#40）：`path_exists(パス)` で種類を問わない存在確認（壊れたリンクも「ある」ものとして数え、`file_exists` / `folder_exists` と役割を分ける）、`path_kind(パス)` で種類（「ファイル」/「フォルダ」/「リンク」/「その他」/「なし」。リンクはリンク先より先に見る）が分かる。`touch_file(パス)` は空のファイルを用意し（無ければ作り、あれば中身を変えず更新日時だけ今にする。親フォルダは作らず、フォルダや壊れたリンクはエラー）、`ensure_folder(パス)` は途中のフォルダまで用意し（すでにフォルダがあればそのまま成功し、途中にファイルがあればエラー。`make_folder` の「親は作らない」と役割を分ける）、`delete_folder(パス)` は空のフォルダだけを削除する（中身があるフォルダやリンクは消さずにエラー）。`list_files_recursive(フォルダ)` は入れ子のファイルの相対パス一覧（引数なしで作業フォルダ。文字コード順で、隠しファイルも含み、フォルダへのリンクはたどらず、結果は 1000000 件まで）、`folder_size(フォルダ)` は入れ子のファイルの大きさの合計（隠しファイルも含み、リンクは数えない）、`file_modified(パス)` は更新日時（`now` と同じ「2026-12-23 13:05:09」の形、ローカル時刻）を返す。パスの形だけを扱う操作は `replace_extension(パス, 拡張子)` で拡張子の付け替え（点なし・点付きどちらもよく、空の文字列で取り除く。隠しファイルの先頭の点は名前の一部として残し、末尾の点だけの名前は点を取り除く）、`path_parts(パス)` で部分のリスト、`normalize_path(パス)` で `.` や `..` の整理、`relative_path(パス, 基準フォルダ)` で基準からの相対パス（絶対パス同士・相対パス同士だけを比べ、同じ場所は `.`）ができる。見つからない対象・フォルダでない一覧対象・中身のあるフォルダ・区切りや点や空白を含む拡張子・名前の無いパスへの拡張子の付け替え・絶対パスと相対パスの混在・空や文字列でないパスや引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。相対パスは作業フォルダ基準で、対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/storage.asl` を追加

### 変更

- 🔢 バージョンを `1.36.0` から `1.37.0` に更新（`asl --version` の表示も `asl 1.37.0` になる）

## v1.36.0（2026-12-23）

### 追加

- 📅 日付と時刻の拡充 2 の組み込み（Phase 39、#39）：`weekday_short(日付)` で曜日の 1 文字（月・火・…・日）、`is_weekday(日付)` で平日（月曜から金曜）かどうか、`date_text(日付)` で「2026年12月23日（水曜日）」のような日本語表記（時刻は見ない）、`day_of_year(日付)` で年内の通日（1 月 1 日が 1）、`week_of_year(日付)` で ISO 週番号（月曜始まり。年初・年末は前年・翌年の週に属することがある）、`quarter(日付)` で四半期（1〜3 月が 1、10〜12 月が 4）が分かる。`start_of_week(日付)` / `end_of_week(日付)` は週（月曜始まり・日曜終わり。`weekday_number` と同じ流儀）の初めと終わり、`start_of_year(日付)` / `end_of_year(日付)` は年の初めと終わり（日付だけの入力は日付のまま、日時入力は時刻を保って日時で返す）。期間の長さは `minutes_between(開始, 終了)` / `hours_between(開始, 終了)` でまるごとの分・時間（秒の差から数え、まるごとでない分は 0 の側へ切り捨てる。日付だけの入力はその日の 0 時）、`weeks_between(開始, 終了)` でまるごとの週（日付部分だけを見て時刻は見ず、0 の側へ切り捨てる）、`duration_text(秒数)` で「1日1時間1分1秒」のような日本語表記（0 の単位は省き、0 秒は「0秒」、負の数は先頭に `-` を付ける）。営業日は `add_business_days(日付, 数)` で土日を飛ばした加減（着いた日が平日のときだけ数え、0 は週末でもそのまま返す）、`business_days_between(開始, 終了)` で開始の日を含まず終了の日を含む平日の数（逆向きは符号を変えた同じ数で、`add_business_days` と往復できる。時刻は見ない）。存在しない日付・形の違う文字列・文字列でない引数・整数でない数・日付の範囲（1 年から 9999 年）を超える計算や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/timetable.asl` を追加

### 変更

- 🔢 バージョンを `1.35.0` から `1.36.0` に更新（`asl --version` の表示も `asl 1.36.0` になる）

## v1.35.0（2026-12-23）

### 追加

- 🔤 文字列の拡充 3 の組み込み（Phase 38、#38）：`count_lines(文字列)` / `count_words(文字列)` で行数・単語数を数え上げられる（分け方は `split_lines` / `split_words` と同じで、空の文字列はどちらも 0、最後の改行の後ろに空の行は作らない）。`find_last_text(文字列, 部分)` は最後の出現位置（添字と同じ 0 始まり。無ければ `find_text` と同じく `-1`）。`replace_times(文字列, 探す文字列, 置き換える文字列, 回数)` は左から重ならないように指定した回数まで置き換える（0 回はそのまま、見つかった数より多い回数はある分だけ置き換える）。`remove_prefix(文字列, 部分)` / `remove_suffix(文字列, 部分)` は先頭・末尾にあるときだけ取り除き（無い場合と空の部分はそのまま返す）、`trim_left(文字列)` / `trim_right(文字列)` は片側だけの空白を取り除く。行の整形は `indent_lines(文字列, 行頭に付ける文字列)` で空でない行の字下げ（空行は空のまま）、`dedent_lines(文字列)` で空でない行に共通する先頭の空白（半角空白・タブ・全角空白）の取り除き（空白だけの行は空の行）、`number_lines(文字列)` で「1. 」のような行番号付け（空行は番号だけ）、`join_lines(行のリスト)` で改行による結合（`split_lines` の逆。最後の行の後ろに改行は付けず、空のリストは空の文字列）。行の整形は改行を LF にそろえ、最後の改行は付けない。空の探す文字列、負・整数でない回数、行頭に付ける文字列や行の要素への改行の混入、文字列でない行の要素、結果が 1000000 文字を超える形、文字列・リストでない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/memo.asl` を追加

### 変更

- 🔢 バージョンを `1.34.0` から `1.35.0` に更新（`asl --version` の表示も `asl 1.35.0` になる）

## v1.34.0（2026-12-23）

### 追加

- 📖 辞書の拡充 2 の組み込み（Phase 37、#37）：`map_values(dict, "text")` で全ての値を変換できる（変換は `"text"` / `"number"` / `"upper"` / `"lower"` / `"trim"` の名前で指定し、`text` / `number` は同名の組み込みと同じ変換、`upper` / `lower` / `trim` は文字列だけが対象。変換できない値はキー名付きで知らせる）。`filter_type(dict, "数値")` は型による絞り込み（型の名前は `type_of` と同じ日本語）、`keep_value(dict, 値)` / `drop_value(dict, 値)` は値による絞り込み。`invert_dict(dict)` はキーと値の反転（値は文字列だけ、重なった値はエラー）、`rename_keys(dict, {"旧": "新"})` はキーの改名（並びは元の位置のまま、無いキー・改名先の重なりはエラー）、`fill_defaults(dict, 既定値の辞書)` は無いキーだけを既定値で埋める。`get_path(dict, ["材料", "卵"])` は入れ子の取り出し、`get_path_or(dict, パス, 既定値)` は既定値付きの取り出し（無いキー・辞書でない途中では既定値を返し、パスの形の誤りは知らせる）。`has_value(dict, 値)` / `keys_with_value(dict, 値)` は値による検索、`zip_dict(キーのリスト, 値のリスト)` は対応付けによる辞書の作成（長さの違いとキーの重なりはエラー）、`sort_dict_by_key(dict)` / `sort_dict_by_value(dict)` はキー・値による並び替え（向きは省略・`"asc"` が小さい順、`"desc"` が大きい順。値の並び替えは数値だけ・文字列だけの辞書が対象で、同じ値の並びは元の順のまま）。値の比べ方は `==` と同じ（入れ子は中身で比べ、`1` と `1.0` は同じ、`1` と `true` は別）。どれも元の辞書は変えず、新しい辞書・リストや値を返し、中身の値は添字で取り出すのと同じく参照で受け渡す。形の違う入力や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/stockroom.asl` を追加

### 変更

- 🔢 バージョンを `1.33.0` から `1.34.0` に更新（`asl --version` の表示も `asl 1.34.0` になる）

## v1.33.0（2026-12-23）

### 追加

- 🧺 リストの拡充 2 の組み込み（Phase 36、#36）：`range_list(開始, 終了)` で両端を含む整数のリストが作れる（`range_list(開始, 終了, 刻み)` で刻みも指定でき、省略時は開始と終了の向きに合わせて 1 ずつ進む。終了にちょうど届かない刻みでは超える手前で止まる）。`rotate(list, 個数)` は回転（正の数は末尾の要素を先頭へ回し、負の数はその逆。要素数以上の回転は一周分を読み飛ばし、空のリストは空のまま）。位置を指定した操作は `insert_at(list, 位置, 値)` / `remove_at(list, 位置)` / `replace_at(list, 位置, 値)` / `swap_at(list, 位置, 位置)`（位置は添字と同じ 0 始まり。挿入だけは要素数と同じ位置で末尾へ足せる）。値による操作は `remove_value(list, 値)` で最初に見つかった 1 個の削除、`replace_value(list, 古い値, 新しい値)` で見つかった全部の置換、`count_value(list, 値)` で値の個数、`last_index_of(list, 値)` で最後に見つかった位置（無ければ `index_of` と同じく `-1`）。値の比べ方は `==` と同じ（入れ子は中身で比べ、`1` と `1.0` は同じ、`1` と `true` は別）。`slice_list(list, 開始位置, 終了位置)` は部分リスト（終了位置の要素は含めず、文字列の `slice` と同じ流儀。`take` / `drop` と違い範囲外は知らせる）、`repeat_value(値, 個数)` は同じ値を繰り返したリスト。どれも元のリストは変えず、新しいリストや値を返し、中身の値は添字で取り出すのと同じく参照で受け渡す。刻みが 0・向きが開始と終了に合わない、位置が範囲外（空のリストへの削除・置換・交換を含む）、無い値の削除・置換、部分リストの開始位置が負・開始位置が終了位置より大きい・終了位置が範囲外、範囲生成と値の繰り返しの結果が 1000000 個を超える、整数でない値、リスト・数値でない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/lineup.asl` を追加

### 変更

- 🔢 バージョンを `1.32.0` から `1.33.0` に更新（`asl --version` の表示も `asl 1.33.0` になる）

## v1.32.0（2026-12-23）

### 追加

- 🔢 数値の拡充 2 の組み込み（Phase 35、#35）：`divide_trunc(a, b)` で商を 0 の側へ切り捨て（`-7` を `2` で割ると `-3`。整数同士は大きな数でも正確に計算し、余りの符号を割る数に合わせる `%` とは役割を分ける）、`sign(数値)` で符号（正は `1`、負は `-1`、0 は `0`）、`clamp(値, 下限, 上限)` で範囲への収め（範囲内なら値そのまま、選ばれた値の整数・小数の別は保つ）、`between(値, 下限, 上限)` で両端を含む範囲の確認、`lerp(開始, 終了, 割合)` で線形補間（割合が 0 から 1 の外でも同じ直線で伸ばし、結果は小数）、`inverse_lerp(開始, 終了, 値)` で割合の取り出し、`map_range(値, 変換前の下限, 変換前の上限, 変換後の下限, 変換後の上限)` で範囲の変換（変換後の下限が上限より大きい逆向きも可）ができる。`gcd(a, b)` / `lcm(a, b)` は最大公約数と最小公倍数（負の数は絶対値で考え、`gcd(0, 0)` は `0`、0 との最小公倍数は `0`）、`is_even(整数)` / `is_odd(整数)` は偶奇、`round_to(数値, 桁数)` は小数点以下の桁数を指定した丸め（`round` と同じ四捨五入で、小数は表示と同じ十進の形から丸めるため `round_to(1.005, 2)` は `1.01`。負の桁数は十の位・百の位などへの丸めで整数を返す）。0 で割る、下限が上限より大きい、補間の開始と終了が同じ、変換前の下限と上限が同じ、最大公約数・最小公倍数・偶奇への整数でない値、桁数が整数でない・-100 から 100 の範囲外、大きすぎる計算結果、数値でない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/scaling.asl` を追加

### 変更

- 🔢 バージョンを `1.31.0` から `1.32.0` に更新（`asl --version` の表示も `asl 1.32.0` になる）

## v1.31.0（2026-12-23）

### 追加

- 📁 ファイル操作の拡充 2 の組み込み（Phase 34、#34）：`read_lines(パス)` でファイルを行のリストとして読み（改行は LF / CRLF / CR のどれでもよく、最後の改行の後ろに空の行は作らず、空のファイルは 0 行、途中の空行は残る。`split_lines` と同じ分け方）、`write_lines(パス, 行のリスト)` で各行の後ろに LF を付けて上書き（無ければ作る。空のリストは空のファイル）、`append_line(パス, 行)` / `append_lines(パス, 行のリスト)` で行を追記できる（無ければ作る。既存の末尾に改行が無ければ区切りの LF を先に足すので、前の行とくっつかない。空のリストの追記はファイルを作るだけで中身は変えない）。1 行は改行を含まない文字列で、内容を確かめてから開くため、形の誤りで既存の内容を消したり足したりすることはない。戻り値は `write_file` / `append_file` と同じく書いた値（行のリストは写し）。パス操作は `join_path(フォルダ, 名前, ...)` で 2 個以上の部分をつなぎ（2 つ目以降に絶対パスを書くと前の部分が消えてしまうためエラー）、`path_name(パス)` で名前（末尾の区切りは無視）、`path_folder(パス)` でフォルダ部分（無ければ空の文字列、ルート直下はルートそのもの）、`path_extension(パス)` で点なしの拡張子（最後の点の後ろ。隠しファイルの先頭の点や末尾の点は拡張子にせず空の文字列）、`path_stem(パス)` で拡張子を除いた名前（末尾の点だけの名前は点を取り除く）、`is_absolute_path(パス)` で絶対パスかどうかが分かる。パス操作は文字列だけを扱い、ファイルやフォルダの実在は確かめない。見つからないファイル・ディレクトリ・途中のフォルダが無い・権限が無い・UTF-8 でない内容・改行を含む行・文字列のリストでない行・空や文字列でないパスや引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。相対パスは作業フォルダ基準で、対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/journal.asl` を追加

### 変更

- 🔢 バージョンを `1.30.0` から `1.31.0` に更新（`asl --version` の表示も `asl 1.31.0` になる）

## v1.30.0（2026-12-23）

### 追加

- 🔤 文字列の拡充 2 の組み込み（Phase 33、#33）：`starts_with(文字列, 部分)` / `ends_with(文字列, 部分)` で先頭・末尾がその部分で始まる・終わるかを確認できる（空の部分はどの文字列でも `true`）。`count_text(文字列, 部分)` は部分の出現回数（重ならないように左から数えるので `"aaa"` の中の `"aa"` は 1 回）、`find_text(文字列, 部分)` は最初の出現位置（添字と同じ 0 始まり。無ければ `-1`）。`take_text(文字列, 文字数)` / `drop_text(文字列, 文字数)` は先頭からの切り取りと読み飛ばし（文字数より多く指定したらある分だけを返す。リストの `take` / `drop` と同じ流儀）。`split_words(文字列)` は空白（半角・全角の空白、タブ、改行）の連続を区切りに単語のリストにする（前後の空白は読み飛ばし、空の文字列・空白だけの文字列は空のリスト）。`wrap_text(文字列, 幅)` は指定した文字数で折り返した行のリストを返す（幅は表示幅ではなく文字数。元の改行は段落の区切りとして保ち空行は空の行のまま、段落の中では空白の連続を半角空白 1 つにそろえて単語の境目で折る。幅より長い単語は文字の境目で切り、最後の切れ端には次の単語を続けられる。空の文字列は空のリスト）。空の探す文字列、負・整数でない文字数、1 未満・1000000 を超える幅、文字列・数値でない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/notes.asl` を追加

### 変更

- 🔢 バージョンを `1.29.0` から `1.30.0` に更新（`asl --version` の表示も `asl 1.30.0` になる）

## v1.29.0（2026-12-23）

### 追加

- 📈 統計の拡充の組み込み（Phase 32、#32）：`median(list)` で中央値（偶数個なら真ん中 2 つの平均）、`mode(list)` / `modes(list)` で最頻値（1 と 1.0 は同じ値として数える。同点のとき `mode` は一番小さい値、`modes` は最も多い値を全部小さい順のリストで返す。すべて 1 回ずつなら `mode` は最小値、`modes` は全部の値）が求められる。ばらつきは `variance(list)` / `standard_deviation(list)` が母集団の分散と標準偏差（平均との差の 2 乗の平均。要素数で割る）、`sample_variance(list)` / `sample_standard_deviation(list)` が標本の分散と標準偏差（要素数 - 1 で割る。2 個以上が必要）。`quartiles(list)` は第 1 四分位数・中央値・第 3 四分位数のリスト（真ん中は `median` と一致）、`percentile(list, 百分位)` は百分位数（0 は最小値、100 は最大値。位置は（要素数 - 1）× 百分位 ÷ 100 で、要素と要素の間は線形補間し、ちょうど要素の上や隣り合う要素が同じ値ならその要素そのものを返す）、`minimum(list)` / `maximum(list)` はリストの最小と最大。対象は数値だけ（真偽値は除く）の空でないリストで、並び替えは写しに対して行い元のリストは変えない。空のリスト、数値でない・有限でない要素、標本の要素 1 個、0 から 100 の範囲外・数値でない百分位、大きすぎる計算結果、リストでない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/statistics.asl` を追加

### 変更

- 🔢 バージョンを `1.28.0` から `1.29.0` に更新（`asl --version` の表示も `asl 1.29.0` になる）

## v1.28.0（2026-12-23）

### 追加

- 📅 日時の拡充の組み込み（Phase 31、#31）：`add_weeks(日付, 数)` / `add_months(日付, 数)` / `add_years(日付, 数)` で週・月・年を足したり引いたりできる（月・年を足した先にその日が無ければその月の最後の日に寄せる。1 月 31 日の 1 か月後は 2 月末日、うるう年の 2 月 29 日の 1 年後は 2 月 28 日）。差は `months_between(開始, 終了)` / `years_between(開始, 終了)` で、まるごとの月・年の数を符号付きで返す（日付部分だけを見て時刻は見ない。月末への寄せは加算とそろえるので 1 月 31 日から 2 月 28 日までは 1 か月。逆向きは符号を変えた同じ数）。暦の確認は `weekday_number(日付)`（月曜が 1・日曜が 7）、`is_weekend(日付)`（土日かどうか）、`is_leap_year(日付)`（うるう年かどうか）、`days_in_month(日付)`（その月の日数）、`start_of_month(日付)` / `end_of_month(日付)`（月の初めと終わり）。日付だけの入力は日付のまま返し、日時入力は時刻を保って日時で返す。存在しない日付、形の違う文字列、文字列でない引数、整数でない数、日付の範囲（1 年から 9999 年）を超える加算、引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/monthly.asl` を追加

### 変更

- 🔢 バージョンを `1.27.0` から `1.28.0` に更新（`asl --version` の表示も `asl 1.28.0` になる）

## v1.27.0（2026-12-23）

### 追加

- 📖 辞書とリストの拡充の組み込み（Phase 30、#30）：辞書は `merge_dicts(a, b)` で結合でき（同じキーは右側の値になり、並びは左の順のまま新しいキーが後ろに付く。辞書同士の `+` と同じ）、`get_or(dict, "キー", 既定値)` で無いキーに既定値を返す取り出し、`pick(dict, ["キー", ...])` で指定したキーだけを指定した順に残す絞り込み、`omit(dict, ["キー", ...])` で指定したキーを取り除く絞り込み（元の並びを保つ。重なった指定は 1 回分）、`entries(dict)` で `{"key": キー, "value": 値}` のリストへの変換と `from_entries(組のリスト)` で辞書への復元ができる。リストは `first(list)` / `last(list)` で先頭と末尾の要素、`take(list, 個数)` / `drop(list, 個数)` で先頭からの切り取りと読み飛ばし（要素数より多く指定したらある分だけを返す）、`flatten(list)` で入れ子のリストを 1 段だけ平らに、`chunk(list, 大きさ)` で指定した大きさごとの分割（最後は短くなる場合がある）、`zip_lists(a, b)` で同じ位置同士の対応付け、`pluck(list, "キー")` で辞書のリストから同じキーの値を集められる。どれも元の辞書・リストは変えず、新しい辞書・リストや中身そのもの（参照）を返す。無いキー、文字列のリストでないキーの指定、形の違う要素・組（`key` / `value` 以外を持つ、キーが文字列でない）、重なったキー、空のリストの先頭・末尾、長さの違う `zip_lists`、負や整数でない個数・1 未満の大きさ、辞書・リストでない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/organizing.asl` を追加

### 変更

- 🔢 バージョンを `1.26.0` から `1.27.0` に更新（`asl --version` の表示も `asl 1.27.0` になる）

## v1.26.0（2026-12-23）

### 追加

- 🎲 乱数と種の拡充の組み込み（Phase 29、#29）：`random_decimal()` で 0 以上 1 未満の小数の乱数、`random_decimal_between(下限, 上限)` で下限以上・上限未満の小数の乱数が引ける（下限と上限が同じならその値を返し、生成器は 1 手進む）。リストからは `random_choice(list)` で要素を 1 つ選び、`random_sample(list, 個数)` で重複なしに抽出し（個数は 0 から要素数まで）、`random_shuffle(list)` で並び替えた新しいリストが得られる（元のリストは変わらず、要素そのものは参照で渡す。空・要素 1 つの並び替えと 0 個の抽出は生成器を進めない）。種は `seed(42)` の整数のほか `seed("言葉")` の文字列でも固定でき（文字列は UTF-8 の SHA-256 の先頭 8 バイトを状態にする。空の文字列も可）、渡した種をそのまま返す。整数・小数・選択のどれも既存の生成器（SplitMix64）の同じ並びを使うので、種を固定すれば呼び出しの順番どおりに再現でき、整数の種の既存の並びは変わらない。空のリストからの選択、個数の範囲外・整数でない個数、下限が上限より大きい範囲、有限でない・大きすぎる下限と上限、リスト・数値でない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/drawing.asl` を追加

### 変更

- 🔢 バージョンを `1.25.0` から `1.26.0` に更新（`asl --version` の表示も `asl 1.26.0` になる）

## v1.25.0（2026-12-23）

### 追加

- 🔐 ハッシュと符号化の組み込み（Phase 28、#28）：`hash_sha256(文字列)` / `hash_sha512(文字列)` で文字列（UTF-8）のハッシュを小文字の 16 進数で得られる（同じ文字列からは常に同じ値になり、少しでも違うと大きく変わる。元には戻せず、暗号化ではないため、パスワードの保存には使わない）。符号化は `encode_base64(文字列)` / `decode_base64(文字列)`（標準の文字と `=` の埋め、改行なし）、`encode_hex(文字列)` / `decode_hex(文字列)`（UTF-8 のバイトごとに 2 桁の小文字 16 進数。復号は大文字も可）、`encode_url(文字列)` / `decode_url(文字列)`（予約されていない文字 `A-Z a-z 0-9 - _ . ~` 以外を UTF-8 のバイトごとに `%XX` にし、空白は `%20`。復号では `+` を空白ではなく `+` そのものとして読む）。空の文字列は空の文字列と往復できる。復号では前後の空白だけ取り除き（URL はそのまま読む）、途中の空白・足りない `=` の埋め・奇数桁の 16 進数・`%` の後ろが 16 進数 2 桁でない形・UTF-8 として読めない中身は行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。入力と符号化の結果は 1000000 文字まで。文字列でない引数や引数の個数違いも同じく日本語エラー。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/fingerprint.asl` を追加

### 変更

- 🔢 バージョンを `1.24.0` から `1.25.0` に更新（`asl --version` の表示も `asl 1.25.0` になる）

## v1.24.0（2026-12-23）

### 追加

- 🔎 正規表現の組み込み（Phase 27、#27）：`pattern_matches(文字列, パターン)` で文字列のどこかに一致するか、`pattern_full_matches(文字列, パターン)` で全体が一致するかを確認できる。取り出しは `pattern_find`（最初の一致。無ければ空の文字列）、`pattern_find_all`（すべての一致を現れた順のリスト）、`pattern_groups`（全体・1 番目のグループ・2 番目…のリスト。一致しなければ空のリスト、一致しなかったグループは空の文字列）。`pattern_replace(文字列, パターン, 置き換える文字列)` は一致した部分をすべて置き換え、置き換える文字列では `$0` が一致全体、`$1` / `${1}` がグループ（`$10` は 1 番目のグループと文字の `0`）、`${名前}` が名前付きグループ、`$$` が `$` そのもの。`pattern_split(文字列, パターン)` は一致した部分を区切りに分け、空の部分も残し、グループの中身は結果に入れない。最後の引数に指定を書け、`"i"` は大小を区別しない、`"m"` は `^` `$` が行頭・行末にも一致、`"s"` は `.` が改行にも一致する。パターンは文字列リテラルにそのまま書ける（`\d` は数字、`\.` は点）。終わらなくなるほど重い形（2 回以上繰り返すグループの中の繰り返しや `|`、後方参照、先読み・後読み・条件分岐）は探し始める前に行番号付きの日本語実行エラーで止め、パターンは 500 文字、対象の文字列は 100000 文字、繰り返し回数は 1000、結果は 100000 件（置換結果は 1000000 文字）まで。パターンの形の誤り（パターンの中の位置付き）、空のパターン、知らない・重なった指定、無いグループを指す `$`、文字列でない引数や引数の個数違いも行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/pattern.asl` を追加

### 変更

- 🔢 バージョンを `1.23.0` から `1.24.0` に更新（`asl --version` の表示も `asl 1.24.0` になる）

## v1.23.0（2026-12-23）

### 追加

- 📊 CSV の読み書きの組み込み（Phase 26、#26）：`parse_csv(文字列)` で CSV を行（文字列のリスト）のリストに、`to_csv(行のリスト)` で CSV 文字列にできる。見出し行を使う形は `parse_csv_records(文字列)`（1 行目を見出しとして辞書のリストにする）と `to_csv_records(辞書のリスト)`（見出しはキーが最初に現れた順に集め、無いキーの場所は空の値）。区切りはカンマだけで、読んだ値は変換せずすべて文字列にする（数として使うときは `number` で変換）。書ける値は文字列・数値・真偽値だけ（真偽値は `true` / `false`）。引用符で囲んだ中のカンマ・引用符（2 つ重ね）・改行は値の一部として読み、書くときはカンマ・引用符・改行を含む値と前後に空白のある値だけ引用符で囲む。行の区切りは書くとき LF（最後の行にも付ける）で、読むときは LF / CRLF / CR のどれでもよく、先頭の BOM と空行は読み飛ばす（空の値 1 つだけの行は `""` と書く）。空の文字列は空のリスト、空のリストは空の文字列。列数が最初の行と違う行（CSV の中の行番号付き）、空・重なった見出し、引用符の対応違い、空の行、見出しになるキーの無い辞書のリスト、リスト・辞書の値、文字列・リストでない引数や引数の個数違いは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/stock_table.asl` を追加

### 変更

- 🔢 バージョンを `1.22.0` から `1.23.0` に更新（`asl --version` の表示も `asl 1.23.0` になる）

## v1.22.0（2026-12-23）

### 追加

- 📁 ファイル操作の拡充（一覧・削除など）（Phase 25、#25）：`list_files(フォルダ)` でフォルダ直下の名前の一覧を文字コード順のリストで受け取れる（引数なしは作業フォルダ。ファイルもフォルダも隠しファイルも含み、入れ子はたどらない）。`folder_exists(パス)` でフォルダの存在を確かめ、`make_folder(パス)` でフォルダを作れる（すでにフォルダがあればそのまま成功し、親フォルダは作らない）。`delete_file(パス)` でファイルを削除し、`rename_file(元, 先)` で名前変更・移動、`copy_file(元, 先)` で複写（内容はバイト列のまま）、`file_size(パス)` で大きさ（バイト数）を確かめられる。削除・名前変更・複写・大きさはファイルだけが対象で、フォルダは対象にしない（リンクはリンク自体が対象）。移動先・複写先にすでに何かあれば上書きせず、無い対象・フォルダでない一覧対象・同じ名前のファイルがあるフォルダ作成・空や文字列でないパスや引数の個数違いは行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。相対パスは作業フォルダ基準で、対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/shelf.asl` を追加

### 変更

- 🔢 バージョンを `1.21.0` から `1.22.0` に更新（`asl --version` の表示も `asl 1.22.0` になる）

## v1.21.0（2026-12-23）

### 追加

- 🔤 文字列の拡充（繰り返し・埋め・行分割）（Phase 24、#24）：`repeat_text(文字列, 回数)` で文字列を指定した回数だけ繰り返せる（0 回は空の文字列。回数は整数値の小数も可）。`pad_left(文字列, 幅)` / `pad_right(文字列, 幅)` / `pad_center(文字列, 幅)` で指定した文字数まで左・右・中央へ埋められ、埋める文字は 3 つ目の引数で 1 文字だけ指定できる（省略時は半角空白。すでに幅以上なら切り詰めずそのまま返し、中央で余りが奇数なら右側を 1 文字多くする）。幅は表示幅ではなく文字数で数える。`split_lines(文字列)` で改行（LF / CRLF / CR）ごとに分けてリストにできる（最後の改行の後ろに空の行は作らず、空の文字列は 0 行、途中の空行は残る）。繰り返しと埋めの結果は 100 万文字までで、大きすぎる結果・負の回数や幅・整数でない回数や幅・1 文字でない埋める文字・文字列でない引数や引数の個数違いは行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/labels.asl` を追加

### 変更

- 🔢 バージョンを `1.20.0` から `1.21.0` に更新（`asl --version` の表示も `asl 1.21.0` になる）

## v1.20.0（2026-12-23）

### 追加

- 📐 数学の拡充（三角関数・対数など）（Phase 23、#23）：定数は引数なしの組み込みレシピ `pi()`（円周率）/ `e()`（自然対数の底）/ `tau()`（円周率の 2 倍）で受け取れる（変数ではないため同名の変数・レシピと衝突しない）。三角関数は `sin(角度)` / `cos(角度)` / `tan(角度)`、逆三角関数は `asin(値)` / `acos(値)` / `atan(値)` / `atan2(y, x)`、斜辺は `hypot(a, b)` で求められ、角度はラジアンで書く（`radians(度)` で度から、`degrees(角度)` で度へ変換できる）。指数・対数は `exp(数値)`（e の累乗）、`log(数値)`（自然対数。`log(数値, 底)` で底の指定も可）、`log10(数値)` / `log2(数値)` が使える。結果は小数で、定義域の外（`asin` / `acos` の -1 から 1 の外、0 以下の対数、底が 1 や 0 以下）・大きすぎる入力や結果・数値でない引数や引数の個数違いは行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/geometry.asl` を追加

### 変更

- 🔢 バージョンを `1.19.0` から `1.20.0` に更新（`asl --version` の表示も `asl 1.20.0` になる）

## v1.19.0（2026-12-23）

### 追加

- 🧺 集計（グループ化・数え上げ）（Phase 22、#22）：`tally(list)` で値ごとの件数を `{"value": 値, "count": 件数}` のリストで受け取れる。辞書のリストは `group_by(list, "キー")` でキーの値ごとに `{"key": キーの値, "items": [要素...]}` へまとめられ、`count_by(list, "キー")` でキーごとの件数を `{"key": キーの値, "count": 件数}` のリストで数えられる。辞書のキーは文字列だけのため、数値や入れ子の値もそのまま扱えるよう結果は辞書のリストで返し、並びは最初に現れた順（組の中の要素も元の順）。比べ方は `==` と同じ（入れ子は中身で比べ、辞書はキーの並びが違っても同じ、`1` と `1.0` は同じ、`1` と `true` は別）で、キーの値は文字列でなくてもよく、自分自身を含む値同士でも止まらない。元のリストは変えず新しいリストを返し、中身は元の要素そのもの（参照で受け渡す既存の流儀）。空のリストは空のリストを返す。無いキー・辞書でない要素・キーが文字列でない・リストでない引数や引数の個数違いは行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/counting.asl` を追加

### 変更

- 🔢 バージョンを `1.18.0` から `1.19.0` に更新（`asl --version` の表示も `asl 1.19.0` になる）

## v1.18.0（2026-12-23）

### 追加

- 🧺 重複除去と集合演算（Phase 21、#21）：`unique(list)` で重複を取り除いた新しいリストを受け取れる（最初に現れた順のまま）。リスト同士は `union(a, b)`（どちらかにあるもの。左の要素を先に、右にだけある要素を後ろに並べる）、`intersection(a, b)`（両方にあるもの。左の順）、`difference(a, b)`（左にだけあるもの。左の順）、`symmetric_difference(a, b)`（どちらか一方にだけあるもの。左だけのものから右だけのものの順）で比べられる。比べ方は `==` と同じ（入れ子は中身で比べ、辞書はキーの並びが違っても同じ、`1` と `1.0` は同じ、`1` と `true` は別）で、自分自身を含むリスト同士でも止まらない。元のリストは変えず新しいリストを返し、中身は元の要素そのもの（参照で受け渡す既存の流儀）。リストでない引数や引数の個数違いは行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/gathering.asl` を追加

### 変更

- 🔢 バージョンを `1.17.0` から `1.18.0` に更新（`asl --version` の表示も `asl 1.18.0` になる）

## v1.17.0（2026-12-23）

### 追加

- 🧺 並び替えの指定（Phase 20、#20）：`sort(list, "desc")` で大きい順（降順）に並び替えられる（省略・`"asc"` は従来どおり小さい順）。辞書のリストは新しい組み込み `sort_by(list, "キー")` でキーの値の順に並び替えられ、`sort_by(list, "キー", "desc")` で降順にもできる。キーの値は数値だけ・文字列だけ（混ざった型・真偽値・入れ子は日本語エラー）で、無いキー・辞書でない要素・キーが文字列でない・向きの書き間違い・引数の個数違いは行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。元のリストは変えず新しいリストを返し、同じ値の並びは降順でも元の順のまま。中身の辞書は元の辞書そのもの（参照で受け渡す既存の流儀）。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/ranking.asl` を追加

### 変更

- 🔢 バージョンを `1.16.0` から `1.17.0` に更新（`asl --version` の表示も `asl 1.17.0` になる）

## v1.16.0（2026-12-23）

### 追加

- 🧾 文字列の整形の組み込み（Phase 19、#19）：`format("卵は{}個、合計{:.2f}円", 3, 123.4)` で書式文字列の `{}` に値を埋め込める。`{0}` の位置指定で並び替えや同じ値の繰り返しができ、`{{` / `}}` は波括弧そのものになる。書式指定は `[[埋める文字]寄せ方][符号][0][幅][,][.小数点以下の桁数][種類]` の形で、種類は `f`（小数）・`%`（百分率）・`d`（整数）・`s`（文字列）。小数と百分率は小数点以下の桁数を省略すると 2 桁で、丸めは `round` と同じ四捨五入（0 から離れる向き）。桁区切り・符号・0 埋め・幅と寄せ方（幅は文字数、数値は右寄せ・それ以外は左寄せが既定）・文字列の切り詰めも書ける。値が足りない・余る、`{}` と位置指定の混在、波括弧の対応違い、書式指定の誤り、数値でない値への数値用書式などは、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/plating.asl` を追加

### 変更

- 🔢 バージョンを `1.15.0` から `1.16.0` に更新（`asl --version` の表示も `asl 1.16.0` になる）

## v1.15.0（2026-12-23）

### 追加

- 🔍 型の確認の組み込み（Phase 18、#18）：`type_of(値)` で型名を日本語の文字列（数値・文字列・真偽値・リスト・辞書）で受け取れる。`is_number(値)` / `is_text(値)` / `is_boolean(値)` / `is_list(値)` / `is_dict(値)` で型ごとの判定もできる。数値は整数と小数を区別しない型のまま、`is_integer(値)` / `is_decimal(値)` で値の形だけを確かめられる（`2.0` は整数、`2.5` は小数。真偽値は数値ではないため数値系の判定はすべて `false`）。引数の個数が違う場合は行番号付きの日本語実行エラー。対話モードでも同じで、`:help` に使い方を表示する。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/tasting_types.asl` を追加（ゴールデンテストは `ask` の入力を固定して実行する）

### 変更

- 🔢 バージョンを `1.14.0` から `1.15.0` に更新（`asl --version` の表示も `asl 1.15.0` になる）

## v1.14.0（2026-12-23）

### 追加

- ⏳ 時間待ちの組み込み（Phase 17、#17）：`wait(秒数)` で指定した秒数だけ待てる（`wait(0.5)` のように小数も書け、待った秒数をそのまま返すので文でも式でも使える）。待てるのは 0 秒から 3600 秒（1 時間）までで、負の数・上限超え・数値でない値（真偽値・文字列など）・引数の個数が違う場合は、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。待っている間の Ctrl-C は中断としてそのまま外へ出し、`try` / `rescue` では受け止めない（対話モードでは中断を表示して次の入力へ進む）。対話モードでも同じで、`:help` に使い方を表示する。待つ処理は評価器へ差し込めるので、テストでは実際に待たずに検証できる。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/resting.asl` を追加（ゴールデンテストは実際に少しだけ待つ）

### 変更

- 🔢 バージョンを `1.13.0` から `1.14.0` に更新（`asl --version` の表示も `asl 1.14.0` になる）

## v1.13.0（2026-12-23）

### 追加

- 🌡️ 環境変数の読み取りの組み込み（Phase 16、#16）：`env("名前")` で環境変数の値を文字列として受け取れる。設定されていなければ空の文字列で、`env("名前", "既定値")` の形で無いときの既定値を渡せる（空の文字列が設定されている場合は「ある」として扱い、既定値は使わない）。`has_env("名前")` は設定されているかを真偽値で返す。値は変換されず、数として使うときは `number(env("名前", "2"))` のように変換する。読み取り専用で、プログラムから環境変数を書き換える手段はない。対話モードでも同じで、`:help` に使い方を表示する。名前が文字列でない・空・`=` を含む、既定値が文字列でない、引数の個数が違う場合は、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/kitchen.asl` を追加（ゴールデンテストは環境変数を固定して実行）

### 変更

- 🔢 バージョンを `1.12.0` から `1.13.0` に更新（`asl --version` の表示も `asl 1.13.0` になる）

## v1.12.0（2026-12-23）

### 追加

- ⌨️ コマンドライン引数の組み込み（Phase 15、#15）：`asl run shopping.asl 卵 牛乳` のようにファイル名の後ろに書いた引数を、組み込みレシピ `args()` で文字列のリストとして受け取れる（書いた順、無ければ空のリスト）。引数は変換されず、数として使うときは `number(args()[0])` のように変換する。ファイル名の後ろは `-x` や `--help` のような `-` で始まるものもすべてそのまま渡り、先頭の `--` だけは区切りとして読み飛ばす（2 つ目以降はそのまま渡る）。対話モードでも `asl repl 卵 牛乳` の形で渡せ、セッションの間ずっと同じ引数を返す。`asl run --help` / `asl repl --help` と対話モードの `:help` に使い方の例を表示する。呼び出すたびに新しいリストを返すので、受け取ったリストを書き換えても次に受け取る引数は変わらない。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/shopping.asl` を追加（ゴールデンテストは引数を固定して実行）

### 変更

- 🔢 バージョンを `1.11.0` から `1.12.0` に更新（`asl --version` の表示も `asl 1.12.0` になる）

## v1.11.0（2026-12-23）

### 追加

- 🧺 リスト操作の拡充の組み込み（Phase 14、#14）：`sort(list)` は数値だけ・文字列だけのリストを小さい順（文字列は文字コード順）に並び替えた新しいリストを返し、`reverse(list)` は逆順の新しいリストを返す。どちらも元のリストは変えない（`push` / `pop` と違う点）。`index_of(list, 値)` は最初に見つかった位置（0 始まり、無ければ `-1`）、`contains(list, 値)` は含むかの真偽値を返し、比べ方は `==` と同じ（入れ子は中身で比べ、`1` と `true` は別）。`contains` の文字列対応は従来どおり。`sum(list)` は合計（空のリストは `0`、整数だけなら整数）、`average(list)` は平均（空のリストは日本語エラー）。混ざった型・真偽値・入れ子の並び替え、数値でない要素の合計・平均、リストでない引数は、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/scores.asl` を追加

### 変更

- 🔢 バージョンを `1.10.0` から `1.11.0` に更新（`asl --version` の表示も `asl 1.11.0` になる）

## v1.10.0（2026-12-23）

### 追加

- 🧾 JSON の読み書きの組み込み（Phase 13、#13）：`parse_json(文字列)` は JSON 文字列を値（辞書・リスト・文字列・数値・真偽値）にし、`to_json(値)` は値を JSON 文字列にする。往復しても `==` で等しく、ファイルの読み書きと組み合わせて辞書やリストをそのまま保存・復元できる。`to_json` はキーを入れた順に書き、日本語はそのまま、文字列の中の引用符・改行は JSON の決まりで逃がす。言語に無い `null`（入れ子の中も）は黙って別の値にせず日本語エラーにし、`NaN` / `Infinity`・大きすぎる数値・深すぎる入れ子・形の違う JSON も、JSON の中の行・列の目安付きの行番号付き日本語実行エラーで `try` / `rescue` で受け止められる。同じキーが重なったら後の値で上書きし、指数表記の数値も読める。自分自身を含むリスト・辞書は `to_json` できない（表示のような省略はしない。同じ値を 2 か所で使うだけなら書ける）。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/recipe_card.asl` を追加（ゴールデンテストは作業フォルダを一時フォルダにして実行）

### 変更

- 🔢 バージョンを `1.9.0` から `1.10.0` に更新（`asl --version` の表示も `asl 1.10.0` になる）

## v1.9.0（2026-12-23）

### 追加

- 📁 ファイルの読み書きの組み込み（Phase 12、#12）：`read_file(パス)` はファイルを文字列として読み、`write_file(パス, 内容)` は上書き（無ければ作る）、`append_file(パス, 内容)` は末尾へ追記（無ければ作る）し、どちらも書いた文字列をそのまま返す。`file_exists(パス)` はファイルとして存在するときだけ `true`（フォルダは `false`）。相対パスは作業フォルダを基準に扱い（コードの取り込みである `import` の「取り込むファイルのフォルダ基準」とは違う）、絶対パスも書ける。対話モードでも同じ。内容は UTF-8 の文字列で、改行の変換はしない（書いた内容をそのまま読み戻せる）。親フォルダは作らない。見つからないファイル・ディレクトリ・途中のフォルダが無い・権限が無い・UTF-8 でない内容・空のパス・文字列でないパスや内容は、行番号付きの日本語実行エラーで `try` / `rescue` で受け止められる。内容の型の誤りでは既存のファイルを消さない。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/notebook.asl` を追加（ゴールデンテストは作業フォルダを一時フォルダにして実行）

### 変更

- 🔢 バージョンを `1.8.0` から `1.9.0` に更新（`asl --version` の表示も `asl 1.9.0` になる）

## v1.8.0（2026-12-23）

### 追加

- 📅 日付・時刻の組み込み（Phase 11、#11）：日付は `"2026-12-23"`、日時は `"2026-12-23 13:05:09"` の文字列で表す（新しい値の型は作らない）。`today()` / `now()` は現在の日付・時刻（実行環境のローカル時刻）を返し、取得先は評価器へ差し込めるのでテストでは固定できる。`date(年, 月, 日)` / `datetime(年, 月, 日, 時, 分, 秒)` で作成（0 埋め固定。存在しない日付・時刻、整数でない引数は行番号付きの日本語エラー）、`year` / `month` / `day` / `hour` / `minute` / `second` で要素の取り出し（日付だけの文字列では時・分・秒は 0）、`weekday` は `"水曜日"` のような日本語の曜日を返す。`add_days` / `add_hours` / `add_minutes` / `add_seconds` で加算（負の数で戻せる。日付だけの入力へ日を足したら日付のまま、時刻を足したら日時で返す。範囲を超えたら日本語エラー）、`days_between`（日付部分だけの差）/ `seconds_between`（秒の差）で差を求め、`format_date(日時, 見本)` で整形する（見本の `YYYY` / `MM` / `DD` / `HH` / `mm` / `ss` は 0 埋め、`W` は曜日の 1 文字、それ以外の文字はそのまま）。受け付ける文字列は固定桁の形だけで（日時の区切りは空白か `T`）、形の違う文字列・文字列でない引数は日本語エラー。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/calendar.asl` を追加

### 変更

- 🔢 バージョンを `1.7.0` から `1.8.0` に更新（`asl --version` の表示も `asl 1.8.0` になる）

## v1.7.0（2026-12-23）

### 追加

- 📚 ファイル分割（Phase 10、#10）：`import "recipes.asl";` で別ファイルを取り込み、書いた場所でそのファイルの文をそのまま実行する（レシピ定義も変数も同じ場所に増える）。パスは文字列リテラルで書き、拡張子 `.asl` は省略できる（`import "recipes";`）。相対パスは作業フォルダではなく取り込むファイルのあるフォルダを基準に探し、入れ子の取り込みもそれぞれのファイルの場所が基準になる。絶対パスも書ける。同じファイルの二重取り込み（書き方が違っても、ひし形の取り込みでも）は 1 回だけで、2 回目は何もしない。循環取り込み（自分自身・相互）は経路付きの日本語エラー。見つからないファイル・ディレクトリ・UTF-8 でないファイル・空のパスは行番号付きの日本語エラー。取り込んだファイルで起きた構文エラー・実行エラーと、そのファイルで定義したレシピの中で起きたエラーは `ファイル名:行番号:` の形で場所が分かる（`try` / `rescue` で受け止めたメッセージも同じ形）。失敗した取り込みは取り込み済みにしないので、直してからもう一度取り込める。対話モードでも使え、相対パスは作業フォルダ基準で、セッション内では同じファイルは 1 回だけ取り込む
- 🧪 サンプル `examples/sharing.asl` と取り込み先の `examples/sauce_book.asl` を追加

### 変更

- 🔢 バージョンを `1.6.0` から `1.7.0` に更新（`asl --version` の表示も `asl 1.7.0` になる）
- 🔤 `import` が予約語になった（変数名には使えない）。`import` はプログラムの一番外側だけに書け、`if` / `repeat` / `while` / `try` / レシピの中では構文エラー

## v1.6.0（2026-12-23）

### 追加

- 🔢 数値まわりの組み込み（Phase 9、#9）：丸め `floor(数値)`（小さい側の整数）/ `ceil(数値)`（大きい側の整数）/ `trunc(数値)`（0 の側へ切り捨て）/ `round(数値)`（四捨五入。`2.5` は `3`、`-2.5` は `-3`）、`abs(数値)`（絶対値）、`min(a, b)` / `max(a, b)`、`sqrt(数値)`（平方根。負の数は日本語エラー）、`power(a, b)`（累乗。整数同士で指数が 0 以上なら整数、それ以外は小数。0 の負の累乗・負の数の小数乗・大きすぎる結果は日本語エラー）、`random(下限, 上限)`（両端を含む整数の乱数）と `seed(種)`（種を固定すると同じ並びを再現でき、渡した種をそのまま返す。既定の種は実行のたびに変わる）、余り演算子 `%`（`10 % 3` は `1`、`-10 % 3` は `2` と符号は割る数に合わせる。`*` / `/` と同じ優先順位で左結合、0 で割った余りは日本語エラー）。組み込みの引数は数値だけを受け付け、真偽値・文字列・下限が上限より大きい乱数・整数でない範囲は日本語エラー。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/measuring.asl` を追加（`seed` で乱数の並びを固定）

### 変更

- 🔢 バージョンを `1.5.0` から `1.6.0` に更新（`asl --version` の表示も `asl 1.6.0` になる）

## v1.5.0（2026-12-23）

### 追加

- 🔁 条件繰り返しと中断・継続（Phase 8、#8）：`while 条件 { ... }` は条件が成り立つ間繰り返す（条件は毎回評価し、真偽値でなければ日本語エラー。最初から成り立たなければ 0 回）。`break;` で繰り返しを途中で抜け、`continue;` で残りを飛ばして次の回へ進める。どちらも既存の `repeat` で使え、一番内側の繰り返しだけに効く（繰り返しの外・`if` や `try` だけの中・レシピの本体直下では構文エラー）。`try` の中の `break` / `continue` は `rescue` に受け止められず、`rescue` の中から `break` で抜けることもできる。`serve` は繰り返しの途中でも通常の戻りとして素通りする。無限ループへの備えとして、`while` 1 回の実行は 100 万回までとし、超えると日本語の実行エラーになる（`try` / `rescue` で受け止められる。入れ子の `while` では内側ごとに数え直し、回数の決まっている `repeat` には上限を付けない）
- 🧪 サンプル `examples/simmering.asl` を追加

### 変更

- 🔢 バージョンを `1.4.0` から `1.5.0` に更新（`asl --version` の表示も `asl 1.5.0` になる）
- 🔤 `while` / `break` / `continue` が予約語になった（変数名には使えない）

## v1.4.0（2026-12-23）

### 追加

- 🛟 エラー処理（Phase 7、#7）：`try { ... } rescue { ... }` で言語の実行エラー（0 除算・未定義の変数やレシピ・変換失敗・範囲外の添字・無いキーなど）を受け止めて代わりの処理へ進み、終わったら次の文を続ける。`rescue problem { ... }` と名前を書くと行番号付きのエラーメッセージを文字列として受け取れる（その名前は `rescue` の中だけ有効で、同名の変数は一時的に隠れて後で元に戻る）。エラーまでに実行された文の効果は残る。`repeat` の中で起きたエラーは繰り返しを止めて `rescue` へ進み、`try` を繰り返しの中に置けば各回で受け止めて続けられる。レシピの中で起きたエラーは呼び出し元の `try` でも受け止められ、`try` / `rescue` の中から `serve` で値を返すこともできる。`ask` の入力終了（EOF）も受け止められる
- 🧪 サンプル `examples/recovery.asl` を追加（ゴールデンテストは入力を固定して実行）

### 変更

- 🔢 バージョンを `1.3.0` から `1.4.0` に更新（`asl --version` の表示も `asl 1.4.0` になる）
- 🔤 `try` / `rescue` が予約語になった（変数名には使えない）。構文エラー・Ctrl-C による中断・深すぎる再帰は `try` の対象外で、従来どおりエラーとして表示される。`serve` はエラーではなく通常の戻りとして `try` を素通りする

## v1.3.0（2026-12-23）

### 追加

- 📖 辞書（Phase 6、#6）：`{"キー": 値}` リテラルと空の辞書 `{}`（キーは文字列だけ、式でも書ける。同じキーは後の値で上書き）、キー参照 `dict["キー"]`（無いキーは日本語エラー）と書き換え・追加 `dict["キー"] = 値;`（無いキーは新しい組が増える）、組み込みレシピ `keys(dict)` / `values(dict)`（入れた順の新しいリスト）/ `has(dict, キー)`（存在確認）/ `remove(dict, キー)`（取り除いた値を返す）/ `count(dict)`（組の数）。表示は `{"卵": 2}` 形式（自分自身を含む辞書は `{...}` と省略）、辞書同士の `+` は新しい辞書、`==` は並び順によらない中身の比較、受け渡しは参照。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/pantry.asl` を追加

### 変更

- 🔢 バージョンを `1.2.0` から `1.3.0` に更新（`asl --version` の表示も `asl 1.3.0` になる）

## v1.2.0（2026-12-23）

### 追加

- 🔤 文字列操作と数値変換（Phase 5、#5）：組み込みレシピ `number(文字列)`（数値リテラルと同じ見た目だけを変換し、`number(ask "個数は？")` のように入力を計算に使える。変換できない入力は日本語エラー）と `text(値)`（表示形式の文字列化）、`count(文字列)`（文字数）、`contains` / `replace` / `slice`（部分文字列、終了位置は含めない）/ `trim` / `upper` / `lower` / `split`（区切りでリスト化）/ `join`（リストを表示形式でつなぐ）。文字列への添字 `sauce[0]` は 1 文字の読み取り専用で、書き換えは日本語エラー。同名のレシピを定義した場合はそちらが優先される
- 🧪 サンプル `examples/seasoning.asl` を追加（ゴールデンテストは入力を固定して実行）

### 変更

- 🔢 バージョンを `1.1.0` から `1.2.0` に更新（`asl --version` の表示も `asl 1.2.0` になる）

## v1.1.0（2026-12-23）

### 追加

- 🍳 レシピ（Phase 2d、#2）：`recipe 名前(引数) { ... }` による関数定義、`名前(値)` による呼び出し（式・呼び出し文の両方）、`serve 値;` による戻り値。引数とレシピ内の変数はローカルで、外の変数は読めるが書き換えられない。再帰・相互呼び出しが可能。未定義のレシピ・引数の数の不一致・`serve` のないレシピを値として使う場合は日本語エラー
- 🧪 サンプル `examples/pancake.asl` を追加
- 💬 対話（Phase 3、#3）：`ask "質問"` で入力を文字列として受け取る式と、対話モード `asl repl`（変数・レシピを保持、複数行ブロック、式の値表示、末尾の `;` 省略、`:quit` / `:help`、エラー後も継続）。入力が終わっていた場合はファイル実行では日本語の実行エラー、対話モードではセッション終了として扱う
- 🧪 サンプル `examples/chat.asl` を追加（ゴールデンテストは入力を固定して実行）
- 🧺 リスト（Phase 4、#4）：`[1, 2, 3]` リテラルと空リスト `[]`、添字参照 `list[0]`（0 始まり、入れ子・呼び出し結果にも可）と要素の書き換え `list[0] = 値;`、組み込みレシピ `count(list)` / `push(list, 値)` / `pop(list)`。表示は `[1, "卵", true]` 形式、リスト同士の `+` は新しいリスト、`==` は中身の比較、受け渡しは参照。添字の誤りは日本語エラー
- 🧪 サンプル `examples/basket.asl` を追加

### 変更

- 🔢 バージョンを `1.0.0` から `1.1.0` に更新（`asl --version` の表示も `asl 1.1.0` になる）

## v1.0.0（2026-11-29）

### 追加

- 🧪 サンプルのゴールデン出力テスト（`tests/test_examples_golden.py`）と、言語仕様の境界ケーステスト（`tests/test_language_edges.py`）
- 🧭 設計と判断記録（`DESIGN.md`）：再作成のパリティ棚卸しと判断を記録
- ⚙️ CI に手動実行（workflow_dispatch）を追加

### 変更

- ♻️ リポジトリをゼロから再作成（再実装）。言語仕様・CLI・エラーメッセージ・サンプルの出力は従来と同一
- 🔢 バージョンを `0.1.0.dev0` から `1.0.0` にリセット（`asl --version` の表示も `asl 1.0.0` になる）
- 📘 `ARCHITECTURE.md` を言語仕様の正本文書として書き直し
- 🤝 `CONTRIBUTING.md` を統一開発フロー（Issue → ブランチ → PR → Rebase and merge、英語 Conventional Commits）の文書に統一

## 2026-11-25（ドキュメント）

- README・CHANGELOG を新ドキュメント設計（2026-11-25）に合わせて再構成（メタ表の追加、節構成と見出し形式の統一）。内容の事実は変更なし。

## [Unreleased]（旧バージョンでの記録）

### 追加

- 🛠️ 開発、貢献、テスト、セキュリティ、アーキテクチャ、リリース、ロードマップ文書
- 🧪 CI とローカル検証方針
- 🇯🇵 日本語・絵文字を基本とするユーザー向け表示方針
- 📊 カバレッジ計測（pytest-cov、下限 90%）
- 🧪 CLI の E2E テスト（正常系・ファイルなし・構文エラー・バージョン表示）
- 🔍 依存関係監査（pip-audit）を `scripts/verify.py` に組み込み
- ℹ️ `asl --version` によるバージョン表示
- 🥕 変数と計算（Phase 2a）：`add` による変数宣言、代入による書き換え、数値・四則演算・括弧・文字列結合
- 🧪 サンプル `examples/ingredients.asl` を追加
- 🍳 条件分岐（Phase 2b）：`if` / `else`、比較演算子 `== != < <= > >=`、真偽値 `true` / `false`（条件は真偽値必須）
- 🧪 サンプル `examples/tasting.asl` を追加
- 🔁 繰り返し（Phase 2c）：`repeat N { ... }`（回数は数値リテラル・変数・式、0 なら 0 回、負数・小数・文字列はエラー）
- 🧪 サンプル `examples/stirring.asl` を追加

### 変更

- 🖥️ CLI のエラー表示：トレースバックではなく日本語の短いメッセージと終了コード 1 で返す
- 🧪 `scripts/verify.py`：ruff / pip-audit を `python -m` 経由で呼ぶようにし、venv 未アクティブでも動作する
- 🖥️ `say` が文字列だけでなく数値・変数・計算結果も受け取るように
- 🖥️ 構文エラーのメッセージを日本語化（`';' が必要です` など）
- 🔤 Lexer が未知の単語をエラーにしていたのを、識別子（変数名）として扱うように
- 🖥️ 真偽値は `true` / `false` と表示する（Python の `True` / `False` ではない）

### 修正

- 🐛 数値と真偽値の等値比較：`1 == true` が真になっていた（Python の bool が int のサブクラスのため）。真偽値とそれ以外は等しくないものとして扱う
- 🐛 `repeat` の回数が無限大・NaN のとき `int()` 変換でトレースバックになっていた問題を修正（`float.is_integer()` で判定）
- 🐛 巨大な整数と小数の混合演算・割り算で `OverflowError` のトレースバックになっていた問題を修正（実行エラーとして表示）
- 🐛 上付き数字（`²` など `int()` で変換できない文字）を数値リテラルとして拾い、Parser でトレースバックになっていた問題を修正（数字は ASCII のみ）
- 🐛 桁数の大きすぎる数値リテラルがトレースバックになったり、小数リテラルが無言で `inf` になっていた問題を修正（構文エラー「数値が大きすぎます」として表示）
- 🐛 深すぎる入れ子で英語の `maximum recursion depth exceeded` が表示されていた問題を修正（日本語メッセージで表示）
- 🐛 `scripts/verify.py` が venv 未アクティブ時に `FileNotFoundError: ruff` で失敗する不具合を修正
- 🔧 開発依存関係に `build` を追加し、`pip install -e ".[dev]"` だけで `scripts/verify.py` が完走するようにした
- 🔗 README のアーキテクチャ文書へのリンク切れ（`docs/ARCHITECTURE.md` → `ARCHITECTURE.md`）を修正

変更時は `Added`、`Changed`、`Fixed`、`Security` のいずれかで追記してください。
