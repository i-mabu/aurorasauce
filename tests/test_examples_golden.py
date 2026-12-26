"""examples/ の全サンプルのゴールデン出力テスト。

各サンプルの標準出力を 1 文字単位で固定し、言語の振る舞いが
意図せず変わらないことを保証する。期待値は再作成前の実装で
実際に確認した出力と一致している。
"""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# 💬 ask を使うサンプルは入力を固定して実行する。
# ⌨️ コマンドライン引数を使うサンプルは引数を固定して実行する。
# 🌡️ 環境変数を使うサンプルは環境変数を固定して実行する。
ARGS = {
    "shopping.asl": ["卵", "牛乳"],
}

ENVIRON = {
    "kitchen.asl": {"ASL_CHEF": "オーロラ", "ASL_SERVINGS": "3"},
}

STDIN = {
    "chat.asl": "オーロラ\nオーロラ\n",
    "seasoning.asl": "3\n",
    "recovery.asl": "たくさん\n",
    "tasting_types.asl": "3\n",
}

EXPECTED = {
    "hello.asl": "AURORA: Hello, Aurora!\n",
    "first_steps.asl": (
        "AURORA: こんにちは、オーロラ！\n"
        "AURORA: 5\n"
        "AURORA: 甘めです\n"
        "AURORA: かき混ぜる\n"
        "AURORA: かき混ぜる\n"
        "AURORA: かき混ぜる\n"
    ),
    "shopping_list.asl": (
        "AURORA: 3\n"
        "AURORA: 卵\n"
        "AURORA: 200\n"
        'AURORA: ["卵", "牛乳"]\n'
        "AURORA: false\n"
    ),
    "tasting_safely.asl": (
        "AURORA: 分けられませんでした\n"
        "AURORA: line 3: 0 で割ることはできません\n"
        "AURORA: 続きをどうぞ\n"
    ),
    "ingredients.asl": (
        "AURORA: 100\n"
        "AURORA: 150\n"
        "AURORA: 350\n"
        "AURORA: 合計: 350g\n"
        "AURORA: 2.5\n"
    ),
    "tasting.asl": (
        "AURORA: 甘い！\n" "AURORA: ぴったり\n" "AURORA: true\n" "AURORA: true\n"
    ),
    "pancake.asl": (
        "AURORA: 生地たっぷり！\n"
        "AURORA: かき混ぜる\n"
        "AURORA: かき混ぜる\n"
        "AURORA: かき混ぜる\n"
        "AURORA: 300\n"
        "AURORA: こんにちは、オーロラ\n"
    ),
    # 💬 ask の質問は改行なしで表示されるため、出力にもそのまま続く。
    "chat.asl": (
        "名前を教えてください: AURORA: こんにちは、オーロラ！"
        "\n好きなソースは？ AURORA: 同じですね！\n"
    ),
    "basket.asl": (
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        "AURORA: 3\n"
        "AURORA: 卵\n"
        "AURORA: 豆乳\n"
        "AURORA: 小麦粉\n"
        "AURORA: 小麦粉\n"
        'AURORA: ["卵", "豆乳"]\n'
    ),
    # 🔤 ask の質問は改行なしで表示されるため、出力にもそのまま続く。
    "seasoning.asl": (
        "卵は何個？ AURORA: 卵は全部で150gです\n"
        "AURORA: Aurora Sauce\n"
        "AURORA: AURORA SAUCE\n"
        "AURORA: true\n"
        "AURORA: Aurora ソース\n"
        "AURORA: 4\n"
        "AURORA: オ\n"
        "AURORA: オー\n"
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        "AURORA: 卵と牛乳と小麦粉\n"
    ),
    "pantry.asl": (
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        "AURORA: 2\n"
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        "AURORA: [5, 1, 3]\n"
        "AURORA: false\n"
        "AURORA: 3\n"
        "AURORA: 卵は5個\n"
        "AURORA: 牛乳は1個\n"
        "AURORA: 小麦粉は3個\n"
        "AURORA: 1\n"
        'AURORA: {"卵": 5, "小麦粉": 3, "砂糖": 1}\n'
        'AURORA: {"卵": 5, "小麦粉": 3}\n'
    ),
    # 🛟 ask の質問は改行なしで表示されるため、出力にもそのまま続く。
    "recovery.asl": (
        "卵は何個？ AURORA: 数にできなかったので、2個にします\n"
        "AURORA: line 4: 'たくさん' を数値に変換できません\n"
        "AURORA: 卵は2個です\n"
        "AURORA: 0人では分けられません\n"
        "AURORA: 最後まで作れました\n"
    ),
    "simmering.asl": (
        "AURORA: 塩をひとつまみ（1回目）\n"
        "AURORA: 塩をひとつまみ（2回目）\n"
        "AURORA: 塩をひとつまみ（3回目）\n"
        "AURORA: 味が整いました\n"
        "AURORA: 味見 1 回目\n"
        "AURORA: 味見 3 回目\n"
        "AURORA: あと2分煮込む\n"
        "AURORA: あと1分煮込む\n"
        "AURORA: 完成です\n"
    ),
    "measuring.asl": (
        "AURORA: 238\n"
        "AURORA: 4\n"
        "AURORA: 2\n"
        "AURORA: 5\n"
        "AURORA: 17\n"
        "AURORA: 12\n"
        "AURORA: 5\n"
        "AURORA: 8\n"
        "AURORA: 9.0\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
    ),
    # 📚 レシピ集は単独では何も表示せず、sharing.asl から取り込む。
    "sauce_book.asl": "",
    "sharing.asl": (
        "AURORA: 100\n"
        "AURORA: 200\n"
        "AURORA: こんにちは、オーロラ\n"
    ),
    "calendar.asl": (
        "AURORA: 2026年12月23日（水）\n"
        "AURORA: 水曜日\n"
        "AURORA: 仕込みは 12/20 から\n"
        "AURORA: 3\n"
        "AURORA: 開始は 18:00\n"
        "AURORA: 終了は 20:00\n"
        "AURORA: 5400\n"
    ),
    # 📁 作業フォルダ（一時フォルダ）にメモを書いて読み戻す。
    "notebook.asl": (
        "AURORA: 卵 2個、牛乳 1本\n"
        "AURORA: true\n"
        "AURORA: そのメモはまだありません\n"
    ),
    # 🧾 作業フォルダ（一時フォルダ）に JSON を書いて読み戻す。
    "recipe_card.asl": (
        'AURORA: {"名前": "オーロラソース", "卵": 2, '
        '"材料": ["牛乳", "小麦粉"]}\n'
        "AURORA: オーロラソース\n"
        "AURORA: 牛乳\n"
        "AURORA: true\n"
        "AURORA: その JSON は読めません\n"
    ),
    "scores.asl": (
        "AURORA: [70, 80, 95, 95]\n"
        "AURORA: [95, 70, 95, 80]\n"
        "AURORA: [80, 95, 70, 95]\n"
        "AURORA: 1\n"
        "AURORA: false\n"
        "AURORA: 340\n"
        "AURORA: 85.0\n"
        'AURORA: ["卵", "小麦粉", "牛乳"]\n'
        "AURORA: true\n"
    ),
    "shopping.asl": (
        "AURORA: 買うものは2つです\n"
        "AURORA: 卵\n"
        "AURORA: 牛乳\n"
        "AURORA: 卵と牛乳\n"
    ),
    "kitchen.asl": (
        "AURORA: 今日の担当はオーロラです\n"
        "AURORA: 3人分を作ります\n"
        "AURORA: true\n"
        "AURORA: \n"
    ),
    # ⏳ wait(0.1) は実際に少しだけ待つ。
    "resting.asl": (
        "AURORA: ソースを煮込みます\n"
        "AURORA: 少し休ませました\n"
        "AURORA: 0\n"
        "AURORA: できました\n"
    ),
    # 🔍 ask の質問は改行なしで表示されるため、出力にもそのまま続く。
    "tasting_types.asl": (
        "AURORA: 数値\n"
        "AURORA: 数値\n"
        "AURORA: 文字列\n"
        "AURORA: 真偽値\n"
        "AURORA: リスト\n"
        "AURORA: 辞書\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "卵は何個？ AURORA: 数に直してから計算します\n"
        "AURORA: 4\n"
    ),
    "plating.asl": (
        "AURORA: オーロラソースは卵3個を使います\n"
        "AURORA: 合計は1,234.50円です\n"
        "AURORA: 達成率は87.5%です\n"
        "AURORA: オーロラソース、もう一度オーロラソース\n"
        "AURORA: |     卵|牛乳    |  砂糖  |\n"
        "AURORA: 番号は0007です\n"
        "AURORA: 波括弧は{}と書きます\n"
    ),
    "ranking.asl": (
        "AURORA: [95, 80, 70]\n"
        "AURORA: [80, 95, 70]\n"
        "AURORA: 卵\n"
        "AURORA: 牛乳\n"
        "AURORA: 小麦粉\n"
        "AURORA: 牛乳\n"
    ),
    "gathering.asl": (
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉", "砂糖"]\n'
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: ["小麦粉"]\n'
        'AURORA: ["小麦粉", "砂糖"]\n'
        'AURORA: ["卵", "牛乳", "卵", "小麦粉"]\n'
    ),
    "counting.asl": (
        'AURORA: [{"value": "卵", "count": 3}, '
        '{"value": "牛乳", "count": 2}, '
        '{"value": "小麦粉", "count": 1}]\n'
        'AURORA: [{"key": "冷蔵庫", "count": 2}, '
        '{"key": "棚", "count": 2}]\n'
        'AURORA: [{"key": "冷蔵庫", "items": '
        '[{"名前": "卵", "置き場": "冷蔵庫"}, '
        '{"名前": "牛乳", "置き場": "冷蔵庫"}]}, '
        '{"key": "棚", "items": '
        '[{"名前": "小麦粉", "置き場": "棚"}, '
        '{"名前": "砂糖", "置き場": "棚"}]}]\n'
        "AURORA: 卵\n"
        'AURORA: ["卵", "牛乳", "卵", "小麦粉", "卵", "牛乳"]\n'
    ),
    "geometry.asl": (
        "AURORA: 円周率は約3.14\n"
        "AURORA: 直角の sin は1.0\n"
        "AURORA: 45 度の tan は約1.00\n"
        "AURORA: 3 と 4 の斜辺は5.0\n"
        "AURORA: 180 度は約3.14 ラジアン\n"
        "AURORA: 半円は180 度\n"
        "AURORA: e の 1 乗は約2.72\n"
        "AURORA: log2(8) は3\n"
        "AURORA: log10(1000) は3\n"
        "AURORA: 底 2 の対数 log(8, 2) は3\n"
    ),
    "labels.asl": (
        "AURORA: ------------\n"
        "AURORA: 007\n"
        "AURORA: 卵・・・\n"
        "AURORA: ==献立==\n"
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        "AURORA: 3\n"
        "AURORA: 卵と牛乳と小麦粉\n"
    ),
    "lining.asl": (
        'AURORA: ["りんご", "みかん", "りんご"]\n'
        'AURORA: [["りんご", 2], ["みかん", 1], ["りんご", 1]]\n'
        'AURORA: [["a"], ["b"], ["c"]]\n'
        "AURORA: [0, 1, 3]\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: [1, 2]\n"
        "AURORA: [2, 3]\n"
        'AURORA: ["みかん", "りんご", "りんご", "りんご"]\n'
        'AURORA: ["りんご", "みかん", "りんご", "りんご"]\n'
        "AURORA: [1, 3, 4, 5]\n"
        "AURORA: true\n"
        "AURORA: true\n"
        'AURORA: [["a", "b"], ["c", "d"], ["e"]]\n'
        "AURORA: 並んでいないリストには挿入できません\n"
    ),
    "cabinet.asl": (
        'AURORA: {"egg": 12, "milk": 4}\n'
        'AURORA: {"卵個": 12, "牛乳個": 4, "小麦粉個": 9, '
        '"砂糖個": 4}\n'
        'AURORA: {"卵": 12, "牛乳": 4}\n'
        'AURORA: {"材料": {"卵": 12, "牛乳": 4}, '
        '"名前": "ケーキ"}\n'
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        "AURORA: 6.5\n"
        "AURORA: 12\n"
        'AURORA: [{"key": "卵", "value": 12}, '
        '{"key": "小麦粉", "value": 9}]\n'
        'AURORA: [{"key": "牛乳", "value": 4}, '
        '{"key": "砂糖", "value": 4}]\n'
        "AURORA: true\n"
        'AURORA: {"材料": {"卵": 2, "牛乳": 1}}\n'
        'AURORA: {"材料": {}}\n'
        'AURORA: {"材料": {"卵": 2}}\n'
        'AURORA: {"added": ["砂糖"], "removed": ["卵"], '
        '"changed": ["牛乳"]}\n'
        "AURORA: 変換後のキーが重なっています\n"
    ),
    "labeling.asl": (
        "AURORA: true\n"
        'AURORA: ["journal/2026", "memo.txt"]\n'
        'AURORA: ["", "memo.txt"]\n'
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: archive/2026/memo.txt\n"
        "AURORA: memo.txt\n"
        "AURORA: journal/2026/old_memo.txt\n"
        "AURORA: old_.hidden\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: リンクではありません\n"
    ),
    "packing.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        'AURORA: {"買い物": {"名前": "卵", "個数": "2"}, '
        '"メモ": {"店": "市場"}}\n'
        "AURORA: [買い物]\n名前=卵\n個数=2\n\n"
        "[メモ]\n店=市場\n\n"
        "AURORA: true\n"
        "AURORA: [\n{\n"
        '"名前": "卵"\n},\n{\n'
        '"名前": "牛乳"\n}\n]\n'
        'AURORA: {"名前": "卵"}\n{"名前": "牛乳"}\n\n'
        "AURORA: | 名前 | 個数 |\n| --- | --- |\n"
        "| 牛乳 | 1 |\n| 卵 | 2 |\n\n"
        "AURORA: 名前\t個数\n牛乳\t1\n卵\t2\n\n"
        "AURORA: 名前,個数\n牛乳,1\n卵,2\n\n"
        "AURORA: 名前,個数\n卵,2\n牛乳,1\n\n"
        "AURORA: 3\n"
        "AURORA: セクションが必要です\n"
    ),
    "binding.asl": (
        "AURORA: 56\n"
        "AURORA: 96\n"
        "AURORA: 64\n"
        "AURORA: 128\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: <&Cu\n"
        "AURORA: 卵\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: SM6RA===\n"
        "AURORA: 卵\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: e58db5\n"
        "AURORA: 4WG3K===\n"
        "AURORA: 方式の名前が違います\n"
    ),
    "following.asl": (
        "AURORA: [6, 8, 7, 9, 8, 10]\n"
        "AURORA: [7.0, 8.0, 8.0, 9.0]\n"
        "AURORA: [6.0, 7.0, 7.0, 8.0, 8.0, 9.0]\n"
        "AURORA: 0.6285714285714286\n"
        "AURORA: 5.8\n"
        "AURORA: 0.6914285714285714\n"
        "AURORA: 0.8116794499134278\n"
        "AURORA: 0.09027777777777768\n"
        "AURORA: 0.8112781244591328\n"
        "AURORA: 0.5773502691896257\n"
        "AURORA: 1.0\n"
        "AURORA: 2.0\n"
        "AURORA: [3, 1, 4, 1, 2, 5, 1, 3]\n"
        "AURORA: [5, 1, 7, 1, 4, 8, 1, 5]\n"
        "AURORA: [6, 8, 7, 9, 8, 10]\n"
        "AURORA: 傾きは求められません\n"
    ),
    "queuing.asl": (
        'AURORA: ["卵", "卵"]\n'
        'AURORA: ["牛乳", "卵", "小麦粉"]\n'
        "AURORA: [10, 30, 50]\n"
        "AURORA: [20, 40]\n"
        "AURORA: [0, 0, 3, 4]\n"
        "AURORA: [3, 4, 0, 0]\n"
        "AURORA: [3, 4]\n"
        "AURORA: [1, 5]\n"
        "AURORA: [1, 2, 3, 4]\n"
        "AURORA: 1\n"
        "AURORA: 0\n"
        'AURORA: ["卵", 2]\n'
        "AURORA: true\n"
        'AURORA: [[], ["a"], ["a", "b"], ["a", "b", "c"]]\n'
        'AURORA: [1, 2, 3, 4, {"卵": 2}]\n'
        "AURORA: 間隔は 1 以上で書いてください\n"
    ),
    "tallying.asl": (
        "AURORA: true\n"
        "AURORA: 55\n"
        "AURORA: 120\n"
        "AURORA: 720\n"
        "AURORA: 4\n"
        "AURORA: 6\n"
        "AURORA: 28\n"
        "AURORA: true\n"
        "AURORA: 2\n"
        "AURORA: 21\n"
        "AURORA: true\n"
        "AURORA: 12.5\n"
        "AURORA: 22.22222222222222\n"
        "AURORA: 選ぶ個数が多すぎます\n"
    ),
    "pairing.asl": (
        'AURORA: ["ほし", "そら", "うみ", "かぜ", "あお"]\n'
        'AURORA: [["あお", "かぜ"], ["ほし", "そら"], ["うみ"]]\n'
        'AURORA: ["ほし", "あお", "そら", "うみ", "かぜ"]\n'
        'AURORA: ["A", "B", "1", "2", "C"]\n'
        "AURORA: [3, 2, 5]\n"
        "AURORA: [0.06154497355773027, 0.48244767105300934, "
        "0.45600735538926035]\n"
        "AURORA: -0.06090178237661285\n"
        "AURORA: 8.496960281204522\n"
        "AURORA: 1.0534336628020204\n"
        "AURORA: 1.079899690557019\n"
        "AURORA: 2.3713916185772685\n"
        "AURORA: 3.470302282671999\n"
        "AURORA: -0.5400898222090107\n"
        'AURORA: ["あお", "そら", "うみ", "かぜ", "ほし"]\n'
        "AURORA: α は正の数値が必要です\n"
    ),
    "marking.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 2\n"
        'AURORA: ["year", "month"]\n'
        "AURORA: 卵\n"
        "AURORA: 個、牛乳3本、卵2個\n"
        'AURORA: ["12", "01"]\n'
        "AURORA: 3\n"
        "AURORA: 卵12個、牛乳○本、卵2個\n"
        "AURORA: 12個、牛乳3本、卵2個\n"
        "AURORA: 卵12個、牛乳3本、2個\n"
        "AURORA: 卵【12】個、牛乳【3】本、卵【2】個\n"
        "AURORA: 何番目かは 1 以上です\n"
    ),
    "scheduling.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 13:05:09\n"
        "AURORA: 47109\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 2\n"
        "AURORA: 2026-04-01\n"
        "AURORA: 2027-03-31\n"
        "AURORA: 5\n"
        "AURORA: 23\n"
        "AURORA: 8\n"
        "AURORA: 8\n"
        "AURORA: 2026-W53-5\n"
        "AURORA: 曜日番号は月曜が 1、日曜が 7 です\n"
    ),
    "filing.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: memo.txt\n"
        "AURORA: memo.md.txt\n"
        "AURORA: archive.tar\n"
        "AURORA: journal/note.txt\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: 拡張子が必要です\n"
    ),
    "bottling.asl": (
        "AURORA: {\"名前\": \"卵\", \"個数\": 2, \"店\": {\"場所\": \"市場\"}}\n"
        "AURORA: \"名前\" = \"卵\"\n"
        "\"個数\" = 2\n"
        "\n"
        "[\"店\"]\n"
        "\"場所\" = \"市場\"\n"
        "\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: {\n"
        "\"買い物\": {\n"
        "\"名前\": \"卵\",\n"
        "\"個数\": \"2\"\n"
        "}\n"
        "}\n"
        "AURORA: [買い物]\n"
        "名前=卵\n"
        "\n"
        "AURORA: {\n"
        "\"名前\": \"卵\",\n"
        "\"個数\": \"2\"\n"
        "}\n"
        "AURORA: 名前=卵\n"
        "\n"
        "AURORA: [買い物]\n"
        "名前=卵\n"
        "\n"
        "AURORA: [店]\n"
        "名前=朝市\n"
        "場所=市場\n"
        "\n"
        "[買い物]\n"
        "個数=2\n"
        "\n"
        "AURORA: 個数=2\n"
        "名前=卵\n"
        "\n"
        "AURORA: %E5%80%8B%E6%95%B0=2&%E5%90%8D%E5%89%8D=%E5%8D%B5\n"
        "AURORA: [\"牛乳\", \"卵\"]\n"
        "AURORA: {\"rows\": 3, \"columns\": 2}\n"
        "AURORA: TOML として読めません\n"
    ),
    "seasons.asl": (
        "AURORA: [[0, 1, 2, 3, 4, 5, 6], "
        "[7, 8, 9, 10, 11, 12, 13], "
        "[14, 15, 16, 17, 18, 19, 20], "
        "[21, 22, 23, 24, 25, 26, 27], "
        "[28, 29, 30, 31, 0, 0, 0]]\n"
        "AURORA: 366\n"
        "AURORA: 365\n"
        "AURORA: 2026-12-28\n"
        "AURORA: 2026-12-18\n"
        "AURORA: 2026\n"
        "AURORA: 2026\n"
        "AURORA: 4\n"
        "AURORA: 令和8年\n"
        "AURORA: 令和元年\n"
        "AURORA: 丙午\n"
        "AURORA: 山羊座\n"
        "AURORA: 冬\n"
        "AURORA: 明日\n"
        "AURORA: 3日前\n"
        "AURORA: 3\n"
        'AURORA: ["2026-11", "2026-12", "2027-01", "2027-02"]\n'
        "AURORA: 明治より前は元号で書けません\n"
    ),
    "naming.asl": (
        "AURORA: egg_milk_http_server\n"
        "AURORA: eggMilkPowder\n"
        "AURORA: egg-milk-powder\n"
        "AURORA: カタカナ\n"
        "AURORA: cafe かっこう\n"
        "AURORA: たまご\n"
        "AURORA: aabcc\n"
        "AURORA: まごた\n"
        "AURORA: ごたま\n"
        'AURORA: ["たまご", "と牛乳"]\n'
        'AURORA: ["卵を割る。", "牛乳を入れる！", '
        '"よく混ぜる"]\n'
        'AURORA: ["材料", ": ", "卵: 2個"]\n'
        'AURORA: ["材料: 卵", ": ", "2個"]\n'
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 塊の文字数は 1 以上です\n"
    ),
    "lineup.asl": (
        "AURORA: [1, 2, 3, 4, 5]\n"
        "AURORA: [10, 7, 4, 1]\n"
        'AURORA: ["卵", "卵", "牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "砂糖", "牛乳", "小麦粉", "卵"]\n'
        'AURORA: ["牛乳", "小麦粉", "卵"]\n'
        'AURORA: ["卵", "豆乳", "小麦粉", "卵"]\n'
        'AURORA: ["小麦粉", "牛乳", "卵", "卵"]\n'
        'AURORA: ["牛乳", "小麦粉", "卵"]\n'
        'AURORA: ["うずらの卵", "牛乳", "小麦粉", "うずらの卵"]\n'
        "AURORA: 2\n"
        "AURORA: 3\n"
        'AURORA: ["牛乳", "小麦粉"]\n'
        'AURORA: ["塩", "塩", "塩"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉", "卵"]\n'
        "AURORA: その材料はありません\n"
    ),
    "stockroom.asl": (
        'AURORA: {"卵": 2, "牛乳": 1, "小麦粉": 3}\n'
        'AURORA: {"卵": "2", "牛乳": "1", "小麦粉": "3", '
        '"メモ": " 要確認 "}\n'
        'AURORA: {"卵": 2}\n'
        'AURORA: {"牛乳": 1, "小麦粉": 3}\n'
        'AURORA: {"egg": "卵", "milk": "牛乳"}\n'
        'AURORA: {"たまご": 2, "牛乳": 1, "小麦粉": 3}\n'
        'AURORA: {"卵": 2, "牛乳": 1, "小麦粉": 3, "砂糖": 1}\n'
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: true\n"
        'AURORA: ["卵"]\n'
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        'AURORA: {"卵": 2, "小麦粉": 3, "牛乳": 1}\n'
        'AURORA: {"小麦粉": 3, "卵": 2, "牛乳": 1}\n'
        'AURORA: {"卵": "2", "牛乳": "1", "小麦粉": "3", '
        '"メモ": " 要確認 "}\n'
        "AURORA: 反転できません\n"
    ),
    "memo.asl": (
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 5\n"
        "AURORA: たまごと牛乳と卵\n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
        "AURORA: 卵  \n"
        "AURORA:   卵\n"
        "AURORA: > 卵\n"
        "\n"
        "> 牛乳\n"
        "AURORA: 卵\n"
        "  牛乳\n"
        "小麦粉\n"
        "AURORA: 1. 卵\n"
        "2.\n"
        "3. 牛乳\n"
        "AURORA: 卵\n"
        "牛乳\n"
        "小麦粉\n"
        "AURORA: 回数が合いません\n"
    ),
    "timetable.asl": (
        "AURORA: 2026年12月23日（水曜日）\n"
        "AURORA: 水\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 357\n"
        "AURORA: 52\n"
        "AURORA: 4\n"
        "AURORA: 2026-12-21\n"
        "AURORA: 2026-12-27\n"
        "AURORA: 2026-01-01\n"
        "AURORA: 2026-12-31\n"
        "AURORA: 90\n"
        "AURORA: 26\n"
        "AURORA: 3\n"
        "AURORA: 1時間30分\n"
        "AURORA: 2026-12-28\n"
        "AURORA: 1\n"
        "AURORA: その先は数えられません\n"
    ),
    # 📁 作業フォルダ（一時フォルダ）に棚を作って整理する。
    "shelf.asl": (
        'AURORA: ["egg.txt"]\n'
        "AURORA: shelf/memo.txt\n"
        "AURORA: shelf/shopping.txt\n"
        'AURORA: ["egg.txt", "shopping.txt"]\n'
        "AURORA: 8\n"
        "AURORA: memo.txt\n"
        "AURORA: false\n"
        "AURORA: もう消えています\n"
    ),
    # 📊 作業フォルダ（一時フォルダ）に CSV を書いて読み戻す。
    # say は CSV の末尾の改行の後ろにも改行を付ける。
    "stock_table.asl": (
        "AURORA: 名前,個数,メモ\n"
        '卵,2,"冷蔵庫, 上段"\n'
        "牛乳,1,開封済み\n"
        "\n"
        "AURORA: 卵\n"
        "AURORA: 3\n"
        'AURORA: ["名前", "個数", "メモ"]\n'
        "AURORA: 列数が合いません\n"
    ),
    "pattern.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 12\n"
        'AURORA: ["12", "3"]\n'
        'AURORA: ["2026-12-23", "2026", "12", "23"]\n'
        "AURORA: 2026年12月23日\n"
        "AURORA: 2026年12月23日\n"
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        "AURORA: true\n"
        "AURORA: そのパターンは使えません\n"
    ),
    "fingerprint.asl": (
        "AURORA: d232af0ae1a267ac59d6244a55f722968ef9de13a1442952f039ee4590dd89b3\n"
        "AURORA: false\n"
        "AURORA: 5Y21IDLlgIs=\n"
        "AURORA: 卵 2個\n"
        "AURORA: e58db5\n"
        "AURORA: 卵\n"
        "AURORA: %E5%8D%B5%20%E7%89%9B%E4%B9%B3\n"
        "AURORA: 卵 牛乳\n"
        "AURORA: その形は読めません\n"
    ),
    # 🎲 文字列の種で並びを固定している。
    "drawing.asl": (
        "AURORA: 小麦粉\n"
        'AURORA: ["牛乳", "卵"]\n'
        'AURORA: ["卵", "牛乳", "砂糖", "小麦粉"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉", "砂糖"]\n'
        "AURORA: 0.30\n"
        "AURORA: 1.15\n"
        "AURORA: 選べるものがありません\n"
    ),
    "ordering.asl": (
        "AURORA: [30, 20, 10]\n"
        "AURORA: [1, 4, 3, 2, 5]\n"
        "AURORA: [2]\n"
        "AURORA: [2, 3]\n"
        "AURORA: 2\n"
        "AURORA: [1, 2, 2]\n"
        "AURORA: [4, 3, 3, 1]\n"
        "AURORA: [[1, 3], [2, 2, 5]]\n"
        "AURORA: [[5, 3], [4, 4, 1]]\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: [3, 5]\n"
        "AURORA: [6, 12]\n"
        "AURORA: 位置が範囲外です\n"
    ),
    "organizing.asl": (
        'AURORA: {"卵": 2, "牛乳": 2, "小麦粉": 3, "砂糖": 1}\n'
        'AURORA: {"卵": 2, "牛乳": 1, "小麦粉": 3}\n'
        'AURORA: {"砂糖": 1, "卵": 2}\n'
        'AURORA: {"卵": 2, "小麦粉": 3, "砂糖": 1}\n'
        "AURORA: 0\n"
        'AURORA: [{"key": "卵", "value": 2}, '
        '{"key": "砂糖", "value": 1}]\n'
        "AURORA: true\n"
        "AURORA: 卵\n"
        "AURORA: 塩\n"
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: ["砂糖", "塩"]\n'
        'AURORA: [["卵", "牛乳"], ["小麦粉", "砂糖"], ["塩"]]\n'
        'AURORA: ["卵", "牛乳", "小麦粉", "砂糖", "塩"]\n'
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        'AURORA: [["卵", 2], ["牛乳", 1]]\n'
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        "AURORA: 6\n"
        "AURORA: 塩はまだありません\n"
    ),
    "monthly.asl": (
        "AURORA: 開始は 2026年01月31日（土）\n"
        "AURORA: 2026-02-28\n"
        "AURORA: 2027-01-31\n"
        "AURORA: 2027-01-31\n"
        "AURORA: 2026-02-14\n"
        "AURORA: 2026-01-01\n"
        "AURORA: 2026-02-28\n"
        "AURORA: 29\n"
        "AURORA: true\n"
        "AURORA: 3\n"
        "AURORA: true\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: その先は数えられません\n"
    ),
    "statistics.asl": (
        "AURORA: [8, 6, 9, 6, 7, 10, 6, 8]\n"
        "AURORA: 7.5\n"
        "AURORA: 7.5\n"
        "AURORA: 6\n"
        "AURORA: [6]\n"
        "AURORA: 2.0\n"
        "AURORA: 1.4142135623730951\n"
        "AURORA: 2.2857142857142856\n"
        "AURORA: [6, 7.5, 8.25]\n"
        "AURORA: 9.3\n"
        "AURORA: 6\n"
        "AURORA: 10\n"
        "AURORA: [8, 6, 9, 6, 7, 10, 6, 8]\n"
        "AURORA: 点数がまだありません\n"
    ),
    "notes.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 卵と牛\n"
        "AURORA: 乳と卵\n"
        'AURORA: ["卵", "牛乳", "小麦粉"]\n'
        "AURORA: 3\n"
        'AURORA: ["今日の献立は", "卵と牛乳を使", "います"]\n'
        "AURORA: 卵 牛乳 / 小麦粉 / 砂糖\n"
    ),
    # 📁 作業フォルダ（一時フォルダ）に行単位で書いて読み戻す。
    "journal.asl": (
        "AURORA: journal/shopping.txt\n"
        'AURORA: ["卵", "牛乳", "小麦粉", "砂糖", ""]\n'
        "AURORA: 5\n"
        "AURORA: shopping.txt\n"
        "AURORA: journal\n"
        "AURORA: txt\n"
        "AURORA: shopping\n"
        "AURORA: false\n"
    ),
    # 📁 作業フォルダ（一時フォルダ）に保存場所を作って確かめる。
    "storage.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: フォルダ\n"
        "AURORA: ファイル\n"
        "AURORA: なし\n"
        'AURORA: ["beans.txt", "dry/rice.txt", "empty.txt"]\n'
        "AURORA: 10\n"
        "AURORA: storage/beans.md\n"
        "AURORA: storage/beans\n"
        'AURORA: ["storage", "dry", "rice.txt"]\n'
        "AURORA: storage/beans.txt\n"
        "AURORA: dry/rice.txt\n"
        "AURORA: storage/empty_box\n"
        "AURORA: 中身があるので消せません\n"
    ),
    "ledger.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: {\n"
        '  "名前": "パンケーキ",\n'
        '  "材料": [\n'
        '    "卵",\n'
        '    "牛乳"\n'
        "  ]\n"
        "}\n"
        'AURORA: {"名前":"パンケーキ","材料":["卵","牛乳"]}\n'
        "AURORA: [\n"
        "    1,\n"
        "    [\n"
        "        2,\n"
        "        3\n"
        "    ]\n"
        "]\n"
        'AURORA: {"名前": "パンケーキ", "材料": ["卵", "牛乳"]}\n'
        '{"名前": "サラダ", "材料": ["レタス"]}\n'
        "\n"
        "AURORA: 2\n"
        "AURORA: true\n"
        'AURORA: ["名前", "個数"]\n'
        "AURORA: 牛乳\n"
        "AURORA: 名前\t個数\n"
        "小麦粉\t3\n"
        "\n"
        "AURORA: 区切り文字は1文字です\n"
    ),
    "searching.asl": (
        "AURORA: 2\n"
        "AURORA: 2個\n"
        "AURORA: 5\n"
        "AURORA: 10\n"
        'AURORA: [["2026-12-23", "2026", "12", "23"], '
        '["2027-01-01", "2027", "01", "01"]]\n'
        'AURORA: {"year": "2026", "month": "12", "day": "23"}\n'
        "AURORA: たまご12個、牛乳3本、卵2個\n"
        "AURORA: 卵○個、牛乳○本、卵2個\n"
        "AURORA: 卵個、牛乳本、卵個\n"
        'AURORA: ["卵", "牛乳", "小麦粉、砂糖"]\n'
        "AURORA: 1\\+1=2\\?\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 回数は0以上です\n"
    ),
    "distribution.asl": (
        "AURORA: [8, 6, 9, 6, 7, 10, 6, 8]\n"
        "AURORA: 4\n"
        "AURORA: 2.25\n"
        "AURORA: 1.25\n"
        "AURORA: 1.5\n"
        "AURORA: 0.1885618083164127\n"
        "AURORA: 4.0\n"
        "AURORA: 2.6666666666666665\n"
        "AURORA: 3.5355339059327378\n"
        "AURORA: 3.0\n"
        "AURORA: [10, 20, 30, 40, 50, 60, 70, 80, 90]\n"
        "AURORA: 2.5\n"
        "AURORA: 2.857142857142857\n"
        "AURORA: 0.9205746178983234\n"
        "AURORA: [8, 6, 9, 6, 7, 10, 6, 8]\n"
        "AURORA: 相関は求められません\n"
    ),
    "standings.asl": (
        "AURORA: [8, 6, 9, 6, 7, 10, 6, 8]\n"
        "AURORA: 0.397747564417433\n"
        "AURORA: -1.140625\n"
        "AURORA: 8.0\n"
        "AURORA: 7.125\n"
        "AURORA: 7.3125\n"
        "AURORA: [20, 40, 60, 80]\n"
        "AURORA: [5.5, 2, 7, 2, 4, 8, 2, 5.5]\n"
        "AURORA: 62.5\n"
        "AURORA: [-1.224744871391589, 0.0, 1.224744871391589]\n"
        "AURORA: 3.0\n"
        "AURORA: 17.5\n"
        "AURORA: [2, 2, 2, 2, 3]\n"
        "AURORA: [100]\n"
        "AURORA: [8, 6, 9, 6, 7, 10, 6, 8]\n"
        "AURORA: 歪度は求められません\n"
    ),
    "teams.asl": (
        'AURORA: ["かぜ", "そら", "そら", "うみ"]\n'
        'AURORA: ["あお", "うみ"]\n'
        'AURORA: [["うみ", "そら", "ほし"], ["あお", "かぜ"]]\n'
        'AURORA: ["かぜ", "うみ", "そら", "ほし", "あお"]\n'
        "AURORA: [4, 2, 0, 3, 1]\n"
        "AURORA: 0.7295074471192029\n"
        "AURORA: 0.41123280140111457\n"
        "AURORA: 6.629983980810037\n"
        "AURORA: 2.055030269199466\n"
        "AURORA: 1.2256027351691774\n"
        "AURORA: 0.32166408116611667\n"
        "AURORA: 0\n"
        "AURORA: 2\n"
        'AURORA: ["あお", "そら", "うみ", "かぜ", "ほし"]\n'
        "AURORA: 重みのある候補が足りません\n"
    ),
    "reckoning.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 12\n"
        "AURORA: 101\n"
        "AURORA: 97\n"
        "AURORA: 25\n"
        "AURORA: ff\n"
        "AURORA: 255\n"
        "AURORA: [2, 0, 2, 6]\n"
        "AURORA: 2026\n"
        "AURORA: [3, 4]\n"
        "AURORA: [1, 8]\n"
        "AURORA: 11025.0\n"
        "AURORA: 2 進数では使えない文字です\n"
    ),
    "raffle.asl": (
        "AURORA: 参加賞\n"
        'AURORA: ["銀賞", "金賞", "金賞", "銀賞", "金賞"]\n'
        "AURORA: true\n"
        "AURORA: 8.076747102768008\n"
        "AURORA: 4.475379226452804\n"
        "AURORA: 0.687869069810888\n"
        "AURORA: 4\n"
        "AURORA: 6\n"
        "AURORA: 2\n"
        "AURORA: [2, 2, 4]\n"
        "AURORA: [2, 11, 21, 24, 33, 42]\n"
        "AURORA: [1, 2, 1, 2, 1, 2, 3, 2]\n"
        'AURORA: ["金賞", "銀賞", "参加賞"]\n'
        "AURORA: 重みの個数が合いません\n"
    ),
    "sealing.asl": (
        "AURORA: 96\n"
        "AURORA: 4243722085\n"
        "AURORA: 2266565866\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 5Y21P-eJm-S5sw\n"
        "AURORA: 卵?牛乳\n"
        "AURORA: e58db5\n"
        "AURORA: 5Y21\n"
        "AURORA: &lt;卵&gt; &amp; 牛乳\n"
        "AURORA: <卵> & 牛乳\n"
        "AURORA: ハッシュ値の形が違います\n"
    ),
    "stamping.asl": (
        "AURORA: 56\n"
        "AURORA: 64\n"
        "AURORA: 128\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 4WG3K===\n"
        "AURORA: 卵\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: -_8\n"
        "AURORA: +/8=\n"
        "AURORA: -_8\n"
        "AURORA: fbff\n"
        "AURORA: %E5%8D%B5+2%E5%80%8B%2B%E7%89%9B%E4%B9%B3\n"
        "AURORA: 卵 2個+牛乳\n"
        "AURORA: 方式の名前が違います\n"
    ),
    "scaling.asl": (
        "AURORA: 3\n"
        "AURORA: -1\n"
        "AURORA: 10\n"
        "AURORA: true\n"
        "AURORA: 125.0\n"
        "AURORA: 0.5\n"
        "AURORA: 50.0\n"
        "AURORA: 6\n"
        "AURORA: 12\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: 1.01\n"
        "AURORA: 1200\n"
        "AURORA: 範囲の書き方が違います\n"
    ),
    "portioning.asl": (
        "AURORA: 120\n"
        "AURORA: true\n"
        "AURORA: [1, 2, 3, 4, 6, 12]\n"
        "AURORA: [2, 2, 3, 5]\n"
        "AURORA: 11\n"
        "AURORA: 3\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 25.0\n"
        "AURORA: 25.0\n"
        "AURORA: 1100.0\n"
        "AURORA: 900.0\n"
        "AURORA: 全体に 0 は渡せません\n"
    ),
    "arranging.asl": (
        "AURORA: [100, 250, 80]\n"
        "AURORA: [1, 2.5]\n"
        "AURORA: [[1, 1], [2, 3]]\n"
        'AURORA: [["a", "b"], ["c", "d"]]\n'
        "AURORA: [[1, 2, 3], [2, 3, 4]]\n"
        "AURORA: [1, 2, 3, 4, 5]\n"
        'AURORA: ["a", 1, "b", 2, 3]\n'
        "AURORA: [[1, 4], [2, 5], [3, 6]]\n"
        'AURORA: [["a", "b"], [1, 2]]\n'
        'AURORA: [{"index": 0, "value": "卵"}, '
        '{"index": 1, "value": "牛乳"}]\n'
        "AURORA: [10, 30, 60]\n"
        "AURORA: [15, -5]\n"
        "AURORA: 位置が範囲外です\n"
    ),
    "pantry_totals.asl": (
        "AURORA: 6\n"
        "AURORA: 2.0\n"
        'AURORA: {"key": "牛乳", "value": 1}\n'
        'AURORA: {"key": "小麦粉", "value": 3}\n'
        'AURORA: {"数値": 2, "文字列": 1, "真偽値": 1}\n'
        'AURORA: ["卵", "牛乳"]\n'
        'AURORA: ["小麦粉"]\n'
        'AURORA: ["卵"]\n'
        'AURORA: {"材料": {"卵": 3, "牛乳": 1, "砂糖": 1}, '
        '"名前": "パンケーキ"}\n'
        'AURORA: {"材料.卵": 2, "材料.牛乳": 1, '
        '"名前": "パンケーキ"}\n'
        'AURORA: {"材料/卵": 2, "材料/牛乳": 1, '
        '"名前": "パンケーキ"}\n'
        'AURORA: {"在庫:卵": 2, "在庫:牛乳": 1, '
        '"在庫:小麦粉": 3}\n'
        'AURORA: {"卵": 4, "牛乳": 2, "小麦粉": 6}\n'
        'AURORA: {"卵": 2, "牛乳": 1, "小麦粉": 3}\n'
        "AURORA: 空の辞書の平均は求められません\n"
    ),
    "nameplates.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: Milk\n"
        "AURORA: Egg And Milk\n"
        "AURORA: eGG\n"
        "AURORA: 乳牛と卵\n"
        "AURORA: 卵 と 牛乳\n"
        "AURORA: 小麦粉と砂…\n"
        "AURORA: 卵\n"
        "AURORA: 材料: 卵\n"
        "AURORA: 材料: 卵\n"
        "AURORA: 卵です\n"
        "AURORA: 省略記号より短くはできません\n"
    ),
    "almanac.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 2026-12-31\n"
        'AURORA: ["2026-12-23", "2026-12-24", "2026-12-25"]\n'
        "AURORA: 2026-12-23\n"
        "AURORA: 2026-12-25\n"
        "AURORA: 2026-10-01\n"
        "AURORA: 2026-12-31\n"
        "AURORA: 26\n"
        "AURORA: 25\n"
        "AURORA: その曜日はありません\n"
    ),
    "shelving.asl": (
        'AURORA: ["journal/2026", "journal", "."]\n'
        "AURORA: 3\n"
        'AURORA: ["tar", "gz"]\n'
        "AURORA: journal/archive\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: journal\n"
        "AURORA: .\n"
        "AURORA: journal/2026/note.md\n"
        "AURORA: journal/2026/memo_old.txt\n"
        "AURORA: journal/archive.tar_old.gz\n"
        "AURORA: 名前だけを書いてください\n"
    ),
    "exchange.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: {\n"
        '  "名前": "パンケーキ",\n'
        '  "材料": {\n'
        '    "卵": 2\n'
        "  },\n"
        '  "牛乳": 1\n'
        "}\n"
        "AURORA: {\n"
        '"名前": "パンケーキ",\n'
        '"材料": {\n'
        '"卵": 2\n'
        "},\n"
        '"牛乳": 1\n'
        "}\n"
        'AURORA: ["牛乳", "名前", "材料"]\n'
        'AURORA: {"rows": 3, "columns": 2}\n'
        "AURORA: [\n"
        "  {\n"
        '    "名前": "卵",\n'
        '    "個数": "2"\n'
        "  },\n"
        "  {\n"
        '    "名前": "牛乳",\n'
        '    "個数": "1"\n'
        "  }\n"
        "]\n"
        "AURORA: 名前\t個数\n"
        "卵\t2\n"
        "牛乳\t1\n"
        "\n"
        'AURORA: {"名前": "卵 牛乳", "個数": "2", "メモ": ""}\n'
        "AURORA: %E5%90%8D%E5%89%8D=%E5%8D%B5+%E7%89%9B%E4%B9%B3"
        "&%E5%80%8B%E6%95%B0=2\n"
        'AURORA: {"名前": "パンケーキ", "個数": "2"}\n'
        "AURORA: 名前=パンケーキ\n"
        "個数=2\n"
        "\n"
        "AURORA: | 名前 | 個数 |\n"
        "| --- | --- |\n"
        "| 卵 | 2 |\n"
        "| 牛乳\\|豆乳 | 1 |\n"
        "\n"
        'AURORA: [["名前", "個数"], ["卵", "2"], '
        '["牛乳|豆乳", "1"]]\n'
        "AURORA: キーは重ねられません\n"
    ),
    "finding.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 3\n"
        "AURORA: [1, 7, 11]\n"
        "AURORA: [[1, 3], [7, 8], [11, 12]]\n"
        'AURORA: [{"year": "2026", "month": "12", "day": "23"}, '
        '{"year": "2027", "month": "01", "day": "01"}]\n'
        "AURORA: 12\n"
        'AURORA: ["卵", "卵焼き"]\n'
        'AURORA: ["卵", "、", "牛乳", "、", "小麦粉"]\n'
        "AURORA: 卵、卵、たまご\n"
        "AURORA: 2026-○○-23、2027-○○-01\n"
        "AURORA: 電話は***-****-****です\n"
        "AURORA: そのグループはありません\n"
    ),
    "stirring.asl": (
        "AURORA: かき混ぜる\n"
        "AURORA: かき混ぜる\n"
        "AURORA: かき混ぜる\n"
        "AURORA: もう一度\n"
        "AURORA: もう一度\n"
    ),
    "stocking.asl": (
        'AURORA: {"砂糖": 4, "材料_小麦粉": 9, '
        '"材料_牛乳": 4, "材料_卵": 12}\n'
        'AURORA: {"材料_卵": 12, "材料_牛乳": 4}\n'
        'AURORA: {"砂糖": 4}\n'
        'AURORA: {"材料_卵": 12, "材料_牛乳": 4, '
        '"材料_小麦粉": 9, "砂糖": 4}\n'
        'AURORA: {"材料_卵": 12, "材料_牛乳": 4, '
        '"材料_小麦粉": 9}\n'
        'AURORA: {"材料_小麦粉": 9}\n'
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 4}\n'
        'AURORA: {"卵": ["朝", "夜"], "牛乳": ["昼"]}\n'
        'AURORA: {"卵": 15, "牛乳": 4, "砂糖": 1}\n'
        'AURORA: {"卵": 9, "牛乳": 4, "砂糖": -1}\n'
        'AURORA: {"卵": 0.75, "牛乳": 0.25}\n'
        "AURORA: 8\n"
        "AURORA: 2.6666666666666665\n"
        "AURORA: 1.632993161855452\n"
        "AURORA: 合計が 0 の辞書は割合に直せません\n"
    ),
    "wording.asl": (
        "AURORA: EggMilkPowder\n"
        "AURORA: EGG_MILK_HTTP_SERVER\n"
        "AURORA: Egg milk\n"
        "AURORA: EMP\n"
        "AURORA: E.M\n"
        "AURORA: 卵\n"
        "AURORA: 砂糖\n"
        "AURORA: powder\n"
        "AURORA: egg\n"
        'AURORA: {"た": 2, "ま": 1, "ご": 1}\n'
        "AURORA: た\n"
        "AURORA: 3\n"
        "AURORA: 0\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 空の文字列には使えません\n"
    ),
    "highlighting.asl": (
        "AURORA: 100\n"
        "AURORA: 3\n"
        'AURORA: ["卵", "牛乳"]\n'
        "AURORA: [2, 1, 1, 3]\n"
        "AURORA: 7\n"
        "AURORA: 0.5\n"
        'AURORA: ["牛乳"]\n'
        "AURORA: 12-3-2-100\n"
        "AURORA: 卵12個、牛乳3本、2個、砂糖100g\n"
        'AURORA: ["3", "2", "100"]\n'
        "AURORA: 3\n"
        "AURORA: [0, 4]\n"
        "AURORA: false\n"
        "AURORA: 何番目かは 1 以上です\n"
    ),
    "signing.asl": (
        "AURORA: 56\n"
        "AURORA: 64\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 64\n"
        "AURORA: false\n"
        "AURORA: 128\n"
        "AURORA: jc-Y\n"
        "AURORA: 卵\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: e58db5\n"
        "AURORA: SM6RA===\n"
        "AURORA: e58db5\n"
        "AURORA: <&Cu\n"
        "AURORA: =E5=8D=B5=20=3D\n"
        "AURORA: 卵 =\n"
        "AURORA: 鍵が必要です\n"
    ),
    "comparing.asl": (
        "AURORA: [6, 8, 7, 9, 8, 10]\n"
        "AURORA: [6.0, 7.0, 7.0, 7.5, 7.6, 8.0]\n"
        "AURORA: [6, 7.25, 8, 8.75, 10]\n"
        "AURORA: 0.75\n"
        "AURORA: 0.3333333333333333\n"
        "AURORA: 0.9486832980505138\n"
        "AURORA: 0.625\n"
        "AURORA: 0.375\n"
        "AURORA: 0.3958333333333333\n"
        "AURORA: 0.6900655593423543\n"
        "AURORA: 8.5\n"
        "AURORA: 0.8888888888888888\n"
        "AURORA: 1.6\n"
        "AURORA: 10.2\n"
        "AURORA: [6, 8, 7, 9, 8, 10]\n"
        "AURORA: 歪みは求められません\n"
    ),
    "casting.asl": (
        'AURORA: ["そら", "うみ", "かぜ", "ほし"]\n'
        'AURORA: ["そら"]\n'
        'AURORA: [["あお", "そら", "うみ", "かぜ", "ほし"], []]\n'
        'AURORA: ["あお", "そら", "かぜ", "うみ", "ほし"]\n'
        'AURORA: ["あお", "そら", "うみ", "ほし", "かぜ"]\n'
        "AURORA: 1\n"
        "AURORA: -1\n"
        "AURORA: 0.19304613365152404\n"
        "AURORA: 0.5974956989667463\n"
        "AURORA: 1.4458965579513203\n"
        "AURORA: 0.07560742077381664\n"
        "AURORA: 0.5268466380130675\n"
        "AURORA: 1.0312032853130666\n"
        "AURORA: 0.9726339255304108\n"
        'AURORA: ["あお", "そら", "うみ", "かぜ", "ほし"]\n'
        "AURORA: 形は正の数値が必要です\n"
    ),
    "apportioning.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: 16\n"
        "AURORA: 28\n"
        "AURORA: -1\n"
        "AURORA: 0\n"
        "AURORA: -1\n"
        "AURORA: -1\n"
        "AURORA: 9\n"
        "AURORA: 3\n"
        "AURORA: 4\n"
        "AURORA: 3\n"
        "AURORA: 0.75\n"
        "AURORA: 5.0\n"
        "AURORA: 0.125\n"
        "AURORA: 85.0\n"
        "AURORA: 0 は渡せません\n"
    ),
    "inventory.asl": (
        'AURORA: {"砂糖": 4, "塩": 1}\n'
        'AURORA: {"材料_卵": 12, "材料_牛乳": 4}\n'
        'AURORA: {"key": "材料_卵", "value": 12}\n'
        'AURORA: {"key": "塩", "value": 1}\n'
        'AURORA: {"key": "材料_牛乳", "value": 4}\n'
        'AURORA: {"材料_卵": 12, "材料_牛乳": 4}\n'
        'AURORA: {"卵": 0, "牛乳": 0}\n'
        'AURORA: {"材料_卵": 24, "塩": 3}\n'
        'AURORA: {"卵": 10, "牛乳": 5}\n'
        'AURORA: {"卵": 1.01, "牛乳": 2.5}\n'
        'AURORA: {"材料_卵": 12, "材料_牛乳": 16, '
        '"砂糖": 20, "塩": 21}\n'
        'AURORA: {"材料_卵": 1, "材料_牛乳": 2, '
        '"砂糖": 2, "塩": 4}\n'
        "AURORA: [12, 4, 1]\n"
        "AURORA: 空の辞書では求められません\n"
    ),
    "inventorying.asl": (
        'AURORA: ["牛乳", "小麦粉"]\n'
        'AURORA: ["卵", "小麦粉"]\n'
        'AURORA: {"牛乳": 5}\n'
        'AURORA: {"牛乳": 5, "小麦粉": 3}\n'
        'AURORA: {"a": 1, "c": 3}\n'
        'AURORA: {"a": 1, "c": 3, "b": 2, "d": 4}\n'
        'AURORA: {"卵": "【2個】", "牛乳": "【1本】"}\n'
        'AURORA: {"a": -2, "b": 3, "c": 0}\n'
        'AURORA: {"a": 2, "b": 3, "c": 0}\n'
        'AURORA: {"a": 0.5, "b": 0.25}\n'
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 1\n"
        "AURORA: 2.5\n"
        "AURORA: 0 の逆数は求められません\n"
    ),
    "captioning.asl": (
        "AURORA: g\n"
        "AURORA: gg\n"
        'AURORA: ["milk"]\n'
        'AURORA: ["milk", "sugar"]\n'
        "AURORA: egg sugar\n"
        "AURORA: sgr\n"
        'AURORA: ["sugar", "flour"]\n'
        'AURORA: ["egg", "milk"]\n'
        'AURORA: ["egg", "milk", "sugar"]\n'
        "AURORA: sagur\n"
        "AURORA: gge klim\n"
        "AURORA: 【egg】 【milk】\n"
        "AURORA: 7\n"
        "AURORA: 4\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 中央の文字はありません\n"
    ),
    "phrasing.asl": (
        "AURORA: egg.milk.http.server\n"
        "AURORA: Egg-Milk-Powder\n"
        "AURORA: 砂糖 牛乳 卵\n"
        'AURORA: ["egg", "milk", "sugar"]\n'
        "AURORA: 牛乳\n"
        "AURORA: 朝ごはん\n"
        "AURORA: 晩ごはん\n"
        'AURORA: {"卵": 2, "牛乳": 1}\n'
        "AURORA: 卵\n"
        "AURORA: ま\n"
        "AURORA: 4.333333333333333\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
        "AURORA: その番目の単語はありません\n"
    ),
    "cataloging.asl": (
        "AURORA: 買い物_メモ_.txt\n"
        "AURORA: CON_.txt\n"
        "AURORA: _\n"
        "AURORA: journal/Memo.txt\n"
        "AURORA: journal/memo.TXT\n"
        "AURORA: journal/memo.txt\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: フォルダがありません\n"
    ),
    "daybook.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 2026-07-01\n"
        "AURORA: 2026-12-31\n"
        "AURORA: 92\n"
        "AURORA: 8\n"
        "AURORA: 98\n"
        "AURORA: 261\n"
        "AURORA: 8\n"
        "AURORA: 104\n"
        "AURORA: 2024-02-29\n"
        "AURORA: 13:05:09\n"
        "AURORA: その秒数は時刻にできません\n"
    ),
    "filtering.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        'AURORA: ["100", "12", "2", "3"]\n'
        'AURORA: ["100", "2", "3", "12"]\n'
        'AURORA: ["12", "100"]\n'
        'AURORA: ["12", "3", "2"]\n'
        'AURORA: ["個、牛乳", "本、卵", "個、砂糖"]\n'
        "AURORA: [4, 3, 4]\n"
        "AURORA: 卵12個、牛乳3本、卵2個、砂糖\n"
        "AURORA: g\n"
        'AURORA: ["2026", "2027"]\n'
        "AURORA: 牛乳\n"
        "AURORA: その名前のグループはありません\n"
    ),
    "converting.asl": (
        'AURORA: ["食材"]\n'
        '"名前" = "卵"\n'
        '"個数" = "2"\n'
        '\n'
        'AURORA: [食材]\n'
        '名前=卵\n'
        '個数=2\n'
        '\n'
        'AURORA: ["食材"]\n'
        'AURORA: 名前=卵\n'
        '個数=2\n'
        '\n'
        'AURORA: %E5%90%8D%E5%89%8D=%E5%8D%B5&%E5%80%8B%E6%95%B0=2\n'
        'AURORA: 名前=卵\n'
        '個数=2\n'
        '\n'
        'AURORA: {"名前": "卵"}\n'
        '[1, 2]\n'
        '\n'
        'AURORA: {"a": 1}\n'
        '{"b": 2}\n'
        '\n'
        'AURORA: | 名前 | 牛乳 | 卵 |\n'
        '| --- | --- | --- |\n'
        '| 個数 | 1 | 2 |\n'
        '\n'
        'AURORA: | 名前 | 個数 |\n'
        '| --- | --- |\n'
        '| 卵 | 2 |\n'
        '| 牛乳 | 1 |\n'
        '\n'
        'AURORA: 2\n'
        'AURORA: 個数,名前\n'
        '1,牛乳\n'
        '2,卵\n'
        '\n'
        'AURORA: 2\n'
        'AURORA: 表が必要です\n'
    ),
    "tabulating.asl": (
        'AURORA: {\n"個数": 2,\n"名前": "卵"\n}\n'
        'AURORA: "名前" = "卵"\n"個数" = 2\n\n'
        'AURORA: "個数" = 2\n"名前" = "卵"\n\n'
        'AURORA: {\n"個数": "2",\n"名前": "卵"\n}\n'
        "AURORA: %E5%90%8D%E5%89%8D=%E5%8D%B5&"
        "%E5%80%8B%E6%95%B0=2\n"
        'AURORA: [\n{\n"名前": "牛乳",\n"個数": "1"\n},\n'
        '{\n"名前": "卵",\n"個数": "2"\n}\n]\n'
        "AURORA: | 名前 | 個数 |\n| --- | --- |\n"
        "| 卵 | 2 |\n| 牛乳 | 1 |\n\n"
        'AURORA: ["1", "2"]\n'
        "AURORA: 名前,牛乳,卵\n個数,1,2\n\n"
        "AURORA: 名前,個数\n卵,2\n牛乳,1\n\n"
        "AURORA: 辞書の JSON が必要です\n"
    ),
    "tidying.asl": (
        'AURORA: [["卵", "牛乳", "小麦粉"], ["牛乳", "小麦粉"], '
        '["小麦粉"], []]\n'
        'AURORA: ["小麦粉", "卵"]\n'
        'AURORA: ["卵", "牛乳", "卵"]\n'
        'AURORA: ["卵"]\n'
        'AURORA: ["牛乳", "卵", "小麦粉", "卵"]\n'
        'AURORA: ["塩", "胡椒", "塩", "胡椒"]\n'
        'AURORA: ["卵", "豆乳", "小麦粉", "卵"]\n'
        "AURORA: 3\n"
        "AURORA: 卵\n"
        "AURORA: 牛乳\n"
        "AURORA: 0.6\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 空のリストでは求められません\n"
    ),
    "grading.asl": (
        "AURORA: [6, 8, 7, 9, 8, 10]\n"
        "AURORA: [2, 6, 24]\n"
        "AURORA: [6, 8, 8, 9, 9, 10]\n"
        "AURORA: [6, 6, 6, 6, 6, 6]\n"
        "AURORA: [2, -1, 2, -1, 2]\n"
        "AURORA: 0.2708333333333333\n"
        "AURORA: [[1, 0.2], [2, 0.6], [3, 0.2]]\n"
        "AURORA: 188\n"
        "AURORA: 4.242640687119285\n"
        "AURORA: 6\n"
        "AURORA: 0.9839695816006758\n"
        "AURORA: 1.9183673469387756\n"
        "AURORA: 1.385051387833237\n"
        "AURORA: 2.0\n"
        "AURORA: [6, 8, 7, 9, 8, 10]\n"
        "AURORA: 向きは決められません\n"
    ),
    "collecting.asl": (
        "AURORA: 1\n"
        "AURORA: 3\n"
        "AURORA: 2\n"
        "AURORA: -1\n"
        "AURORA: [1, 9, 9]\n"
        "AURORA: [1]\n"
        'AURORA: ["a", "b"]\n'
        'AURORA: ["c"]\n'
        'AURORA: ["a", "b"]\n'
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: [[1, 2], [2, 3]]\n"
        'AURORA: ["a", "a", "b"]\n'
        "AURORA: 30\n"
        "AURORA: 10\n"
        "AURORA: 探す並びは空にできません\n"
    ),
    "reordering.asl": (
        'AURORA: ["卵", "牛乳", "砂糖"]\n'
        'AURORA: {"key": "牛乳", "value": 4}\n'
        'AURORA: {"key": "砂糖", "value": 4}\n'
        "AURORA: {}\n"
        "AURORA: 2\n"
        "AURORA: true\n"
        'AURORA: {"卵": 4, "牛乳": 12, "砂糖": 4, "名前": "朝"}\n'
        'AURORA: {"名前": "朝", "卵": 12, "牛乳": 4, "砂糖": 4}\n'
        'AURORA: {"名前": "朝", "卵": 12, "牛乳": 4, "砂糖": 4}\n'
        'AURORA: {"aaa": 1, "cc": 3, "b": 2}\n'
        'AURORA: {"卵": 4.0}\n'
        'AURORA: {"卵": 12, "砂糖": 7}\n'
        "AURORA: 4.0\n"
        "AURORA: 3.2\n"
        'AURORA: {"卵": 12, "牛乳": 4, "砂糖": 4, "名前": "朝"}\n'
        "AURORA: 0 では割れません\n"
    ),
    "sequences.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 55\n"
        "AURORA: 42\n"
        "AURORA: 945\n"
        "AURORA: 210\n"
        "AURORA: 7\n"
        "AURORA: 12.5\n"
        "AURORA: 10.0\n"
        "AURORA: [1, 2]\n"
        "AURORA: [1, 2]\n"
        "AURORA: 分母に 0 は渡せません\n"
    ),
    "shuffling.asl": (
        "AURORA: [\"あお\", \"そら\", \"うみ\", \"ほし\", \"かぜ\"]\n"
        "AURORA: [\"かぜ\", \"あお\", \"そら\", \"うみ\", \"ほし\"]\n"
        "AURORA: [\"あお\", \"そら\", \"うみ\", \"かぜ\", \"つき\", \"ほし\"]\n"
        "AURORA: [\"あお\", \"そら\", \"かぜ\", \"ほし\"]\n"
        "AURORA: [[], [\"あお\", \"うみ\"], [\"そら\", \"かぜ\", \"ほし\"]]\n"
        "AURORA: 2.322795301293347\n"
        "AURORA: 2.129872845059973\n"
        "AURORA: 1.3084514276382773\n"
        "AURORA: 5.446067472446934\n"
        "AURORA: 3.242743406561718\n"
        "AURORA: 1.7443688267876798\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: [\"あお\", \"そら\", \"うみ\", \"かぜ\", \"ほし\"]\n"
        "AURORA: 指数は 1 より大きい数値が必要です\n"
    ),
    "validating.asl": (
        "AURORA: 56\n"
        "AURORA: 96\n"
        "AURORA: 64\n"
        "AURORA: 128\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: e58db5\n"
        "AURORA: jc-Y\n"
        "AURORA: e58db5203d\n"
        "AURORA: =E5=8D=B5=20=3D\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 1lr\n"
        "AURORA: mnchen-3ya\n"
        "AURORA: 卵\n"
        "AURORA: münchen\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 照合できました\n"
    ),
    "selecting.asl": (
        'AURORA: ["12", "3"]\n'
        'AURORA: ["2", "100"]\n'
        'AURORA: ["3", "2"]\n'
        "AURORA: 卵12個、牛乳本、卵個、砂糖100g\n"
        "AURORA: 卵12個、牛乳X本、卵X個、砂糖100g\n"
        'AURORA: {"卵": 3, "牛乳": 2, "砂糖": 1}\n'
        "AURORA: 卵\n"
        "AURORA: 牛乳\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
        "AURORA: 卵\n"
        "AURORA: 卵焼き\n"
        "AURORA: [[0, 4], [11, 15]]\n"
        "AURORA: 終了は開始以上です\n"
    ),
    "lettering.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: ま\n"
        "AURORA: ご\n"
        "AURORA: \n"
        "AURORA: eGg MiLk\n"
        "AURORA: Uryyb, Nheben!\n"
        "AURORA: Hello, Aurora!\n"
        "AURORA: def ABC\n"
        "AURORA: abc XYZ\n"
        "AURORA: 0*********8\n"
        "AURORA: 090*****678\n"
        "AURORA: **\n"
        "AURORA: 牛乳\n"
        "卵\n"
        "牛乳\n"
        "砂糖\n"
        "AURORA: egg\n"
        "milk\n"
        "sugar\n"
        "AURORA: 牛乳\n"
        "\n"
        "卵\n"
        "  \n"
        "砂糖\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 残す文字数は 0 以上です\n"
    ),
    "quarterly.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 2026-04-30\n"
        "AURORA: 2026-06-23 13:05:09\n"
        "AURORA: 3\n"
        "AURORA: 182\n"
        "AURORA: 8\n"
        "AURORA: 366\n"
        "AURORA: 66\n"
        "AURORA: 26\n"
        "AURORA: 53\n"
        "AURORA: 2025-12-29\n"
        "AURORA: 2020-W53-7\n"
        "AURORA: その ISO 週はありません\n"
    ),
    "compartments.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: journal/2026\n"
        "AURORA: .\n"
        "AURORA: journal/2026/memo.txt\n"
        "AURORA: journal/memo.txt\n"
        "AURORA: notes/memo.txt\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: フォルダがありません\n"
    ),
    "transcribing.asl": (
        "AURORA: 56\n"
        "AURORA: 96\n"
        "AURORA: 56\n"
        "AURORA: 64\n"
        "AURORA: true\n"
        "AURORA: 2L74g\n"
        "AURORA: 卵\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 00616263\n"
        "AURORA: 1ZiCa\n"
        "AURORA: <=cVR\n"
        "AURORA: 卵a\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 61626364\n"
        "AURORA: vpA.S\n"
        "AURORA: 4バイトの倍数ではありません\n"
    ),
    "tagging.asl": (
        "AURORA: 64\n"
        "AURORA: 32\n"
        "AURORA: 22bfb040ceec7477\n"
        "AURORA: 64\n"
        "AURORA: 128\n"
        "AURORA: true\n"
        "AURORA: +0T14\n"
        "AURORA: 卵\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 00616263\n"
        "AURORA: 720WJC\n"
        "AURORA: 117dV\n"
        "AURORA: 卵\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 00616263\n"
        "AURORA: 0QmIN\n"
        "AURORA: バイト数が範囲外です\n"
    ),
    "archiving.asl": (
        'AURORA: {"key": "egg", "value": "3"}\n'
        '{"key": "milk", "value": "2"}\n\n'
        "AURORA: egg=3\nmilk=2\n\n"
        'AURORA: {"key": "egg", "value": "3"}\n'
        '{"key": "note", "value": "egg box"}\n\n'
        "AURORA: egg=3&note=egg+box\n"
        "AURORA: section,key,value\npantry,egg,3\nfridge,,\n\n"
        'AURORA: [pantry]\negg = "3"\n\n[fridge]\n\n'
        'AURORA: ["egg", "milk"]\n'
        'AURORA: ["egg", "milk"]\n'
        'AURORA: ["egg"]\n'
        'AURORA: ["egg", "milk"]\n'
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 見出しが違います\n"
    ),
    "gleaning.asl": (
        'AURORA: ["bb22", "ccc333"]\n'
        'AURORA: ["a1", "ccc333"]\n'
        'AURORA: ["bb22", "ccc333"]\n'
        "AURORA: ccc333\n"
        "AURORA: cba 123 ed\n"
        'AURORA: ["a1", "bb22", "ccc333", "dddd4444"]\n'
        "AURORA: a1 bb[22] ccc333 dddd4444\n"
        "AURORA: a1 bb** ccc*** dddd4444\n"
        "AURORA: 2\n"
        "AURORA: 4\n"
        "AURORA: 8\n"
        "AURORA: 2\n"
        "AURORA: 3\n"
        "AURORA: 間隔は 1 以上です\n"
    ),
    "parceling.asl": (
        "AURORA: 3858f62230ac3c915f300c664312c63f\n"
        "AURORA: 8843d7f92416211de9ebb963ff4ce28125932878\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 837857890\n"
        "AURORA: 3750802935296928194\n"
        "AURORA: 2789440269\n"
        "AURORA: true\n"
        "AURORA: dr/2s)uC\n"
        "AURORA: foobar\n"
        "AURORA: true\n"
        "AURORA: 666f6f626172\n"
        "AURORA: dr/2s)uC\n"
        "AURORA: &9F]O8F%R\n"
        "AURORA: foobar\n"
        "AURORA: true\n"
        "AURORA: Base91 の形ではありません\n"
    ),
    "typesetting.asl": (
        "AURORA: sug\n"
        "AURORA: arm\n"
        "AURORA: ilk\n"
        "AURORA: milk sugar flour\n"
        "AURORA: egg milk jam\n"
        "AURORA: egg jam milk\n"
        "AURORA: sugar flour milk\n"
        "AURORA: [2, 1, 0]\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: gar\n"
        "AURORA: 3\n"
        "AURORA: usrga\n"
        "AURORA: 個数が多すぎます\n"
    ),
    "chronicle.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 2000-01-01\n"
        "AURORA: 2099-12-31\n"
        "AURORA: 36525\n"
        "AURORA: 26671\n"
        "AURORA: 26089\n"
        "AURORA: 10436\n"
        "AURORA: 5218\n"
        "AURORA: 5217\n"
        "AURORA: 曜日番号は 1 から 7 です\n"
    ),
    "epochs.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 2000-01-01\n"
        "AURORA: 2999-12-31\n"
        "AURORA: 365243\n"
        "AURORA: 355389\n"
        "AURORA: 260887\n"
        "AURORA: 104356\n"
        "AURORA: 52178\n"
        "AURORA: 52177\n"
        "AURORA: 2020\n"
        "AURORA: 2000\n"
        "AURORA: 2000\n"
        "AURORA: 曜日番号は 1 から 7 です\n"
    ),
    "roaming.asl": (
        'AURORA: ["journal", "26"]\n'
        'AURORA: ["spring-notes", "memo.txt"]\n'
        'AURORA: ["archive", "2026"]\n'
        'AURORA: ["final"]\n'
        "AURORA: 4\n"
        "AURORA: 3\n"
        'AURORA: ["journal", "spring-notes", "memo.txt", '
        '"archive"]\n'
        'AURORA: ["26", "2026"]\n'
        "AURORA: [7, 12, 12, 8, 7, 5]\n"
        "AURORA: [2, 2, 8, 7, 4, 4]\n"
        "AURORA: [4.5, 7.0, 10.0, 7.5, 5.5, 4.5]\n"
        "AURORA: 境界は 0 以上です\n"
    ),
    "wandering.asl": (
        'AURORA: ["journal", "26"]\n'
        'AURORA: ["spring-notes", "memo.txt"]\n'
        'AURORA: ["archive"]\n'
        'AURORA: ["2026"]\n'
        'AURORA: ["final"]\n'
        'AURORA: ["journal", "spring-notes", "memo.txt", '
        '"archive"]\n'
        'AURORA: ["26", "2026", "final"]\n'
        'AURORA: ["journal", "archive"]\n'
        "AURORA: 2\n"
        "AURORA: [9, 14, 20, 15, 11, 9]\n"
        "AURORA: 境界は 0 以上です\n"
    ),
    "permuting.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 118\n"
        "AURORA: 124\n"
        "AURORA: 90\n"
        "AURORA: 44\n"
        "AURORA: 61\n"
        "AURORA: 1250.0\n"
        "AURORA: 1.25e-18\n"
        "AURORA: 1250.0\n"
        "AURORA: 1.25e-16\n"
        "AURORA: 1250.0\n"
        "AURORA: 大きすぎます\n"
    ),
    "seventhing.asl": (
        "AURORA: abc\n"
        "AURORA: def\n"
        "AURORA: gh\n"
        "AURORA: ij\n"
        "AURORA: kl\n"
        "AURORA: mn\n"
        "AURORA: op\n"
        'AURORA: ["a", "ccc", "e"]\n'
        "AURORA: 3\n"
        'AURORA: ["a", "", "ccc"]\n'
        "AURORA: 4\n"
        "AURORA: [6, 3, 4]\n"
        "AURORA: [12, 18, 9]\n"
        "AURORA: 境界は 0 以上で書いてください\n"
    ),
    "roving.asl": (
        'AURORA: ["journal", "26"]\n'
        'AURORA: ["spring-notes"]\n'
        'AURORA: ["memo.txt"]\n'
        'AURORA: ["archive"]\n'
        'AURORA: ["2026"]\n'
        'AURORA: ["final"]\n'
        'AURORA: ["26", "spring-notes", "memo.txt", '
        '"2026", "final"]\n'
        "AURORA: 5\n"
        "AURORA: 2\n"
        "AURORA: 12\n"
        "AURORA: [14, 24, 96, 56, 28, 20]\n"
        "AURORA: 境界は 0 以上です\n"
    ),
    "parting.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 106\n"
        "AURORA: 112\n"
        "AURORA: 80\n"
        "AURORA: 6\n"
        "AURORA: 42\n"
        "AURORA: 1250.0\n"
        "AURORA: 1.25e-15\n"
        "AURORA: 1250.0\n"
        "AURORA: 1.25e-13\n"
        "AURORA: 1250.0\n"
        "AURORA: 大きすぎます\n"
    ),
    "hopping.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 94\n"
        "AURORA: 100\n"
        "AURORA: 70\n"
        "AURORA: 28\n"
        "AURORA: 11\n"
        "AURORA: 125.0\n"
        "AURORA: 1.25e-13\n"
        "AURORA: 125.0\n"
        "AURORA: 1.25e-11\n"
        "AURORA: 125.0\n"
        "AURORA: 大きすぎます\n"
    ),
    "recording.asl": (
        'AURORA: egg = "3"\n'
        'name = "aurora"\n'
        "\n"
        "AURORA: egg=3\n"
        "fresh=true\n"
        "\n"
        'AURORA: egg = "3"\n'
        'note = "egg box"\n'
        "\n"
        "AURORA: egg=3&name=egg+box\n"
        'AURORA: ["3", "2"]\n'
        "AURORA: [3, true]\n"
        'AURORA: ["3", "2"]\n'
        'AURORA: ["3", "2"]\n'
        "AURORA: 1\n2\n3\n\n"
        "AURORA: 4\n5\n\n"
        "AURORA: 6\n7\n\n"
        "AURORA: 1\n3\n2\n\n"
        "AURORA: [1, 1]\n"
        "AURORA: 平らな TOML だけです\n"
    ),
    "trailblazing.asl": (
        'AURORA: ["journal", "26", "spring-notes"]\n'
        'AURORA: ["memo.txt", "archive"]\n'
        'AURORA: ["2026", "final"]\n'
        "AURORA: journal/spring-notes/memo.txt/archive/final\n"
        "AURORA: journal/26/archive/2026/final\n"
        "AURORA: 26/2026/final\n"
        "AURORA: spring-notes/memo.txt/journal\n"
        "AURORA: [5, 10, 4, 1, 3, 1]\n"
        "AURORA: spring-notes/journal/26/memo.txt/archive/2026/final\n"
        "AURORA: 4\n"
        "AURORA: 2\n"
        "AURORA: 個数が多すぎます\n"
    ),
    "larder.asl": (
        'AURORA: {"a": 1, "b": 2, "c": 3}\n'
        'AURORA: {"d": 4, "e": 5}\n'
        'AURORA: {"f": 6, "g": 7}\n'
        'AURORA: {"a": 3, "c": 4, "e": 5}\n'
        'AURORA: {"a": 3, "b": 1, "d": 1}\n'
        'AURORA: {"b": 1, "d": 1, "a": 3}\n'
        'AURORA: {"e": 5, "c": 4, "a": 3}\n'
        "AURORA: [4, 3, 0]\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        'AURORA: {"c": 3, "d": 2, "e": 4}\n'
        "AURORA: [3, 2, 4]\n"
        'AURORA: {"a": 9, "b": 3, "d": 2, "c": 1, "e": 8}\n'
        "AURORA: 個数が多すぎます\n"
    ),
    "thirding.asl": (
        "AURORA: [1, 2, 3]\n"
        "AURORA: [4, 5]\n"
        "AURORA: [6, 7]\n"
        "AURORA: [3, 4, 5]\n"
        "AURORA: [3, 1, 1]\n"
        "AURORA: [1, 1, 3]\n"
        "AURORA: [5, 4, 3]\n"
        "AURORA: [4, 3, 0]\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: [2, 3, 4]\n"
        "AURORA: [3, 2, 4]\n"
        "AURORA: [9, 3, 2, 1, 8]\n"
        "AURORA: 個数が多すぎます\n"
    ),
    "stacking.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 70\n"
        "AURORA: 76\n"
        "AURORA: 50\n"
        "AURORA: 81\n"
        "AURORA: 12\n"
        "AURORA: 125.0\n"
        "AURORA: 1.25e-07\n"
        "AURORA: 125.0\n"
        "AURORA: 1.25e-05\n"
        "AURORA: 125.0\n"
        "AURORA: 大きすぎます\n"
    ),
    "quartering.asl": (
        "AURORA: [1, 2, 3]\n"
        "AURORA: [4, 5]\n"
        "AURORA: [6, 7]\n"
        "AURORA: [8, 9]\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: [0, 2, 4]\n"
        "AURORA: [1, 2, 3]\n"
        "AURORA: [5, 3, 4]\n"
        "AURORA: [1, 3, 2]\n"
        "AURORA: [6, 6, 3]\n"
        "AURORA: [2, 3, 3]\n"
        "AURORA: [4.0, 4.5, 3.0]\n"
        "AURORA: 境界の種類が違います\n"
    ),
    "wordsmithing.asl": (
        "AURORA: abc\n"
        "AURORA: de\n"
        "AURORA: fg\n"
        "AURORA: hi\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        'AURORA: ["ccc", "dddd", "eeeee"]\n'
        'AURORA: ["a", "bb", "ccc"]\n'
        "AURORA: [6, 6, 3]\n"
        "AURORA: [2, 3, 3]\n"
        "AURORA: [4.0, 4.5, 3.0]\n"
        "AURORA: bnn\n"
        "AURORA: baaa\n"
        "AURORA: 境界は 0 以上で書いてください\n"
    ),
    "fifthing.asl": (
        "AURORA: abc\n"
        "AURORA: de\n"
        "AURORA: fg\n"
        "AURORA: hi\n"
        "AURORA: jk\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        'AURORA: ["ccc", "dddd", "eeeee"]\n'
        'AURORA: ["a", "bb", "ccc"]\n'
        "AURORA: [6, 6, 3]\n"
        "AURORA: [2, 3, 3]\n"
        "AURORA: [4.0, 4.5, 3.0]\n"
        "AURORA: bnn\n"
        "AURORA: aaa\n"
        "AURORA: 境界は 0 以上で書いてください\n"
    ),
    "sixthing.asl": (
        "AURORA: abc\n"
        "AURORA: de\n"
        "AURORA: fg\n"
        "AURORA: hi\n"
        "AURORA: jk\n"
        "AURORA: lm\n"
        'AURORA: ["bb", "dd"]\n'
        "AURORA: 2\n"
        'AURORA: ["bb", "dd"]\n'
        "AURORA: 1\n"
        "AURORA: [5, 4, 5]\n"
        "AURORA: [8, 9, 6]\n"
        "AURORA: [4, 3, 0]\n"
        "AURORA: 境界は 0 以上で書いてください\n"
    ),
    "period_years.asl": (
        "AURORA: 2029\n"
        "AURORA: 2099\n"
        "AURORA: 2999\n"
        "AURORA: 7\n"
        "AURORA: 27\n"
        "AURORA: 27\n"
        "AURORA: 6\n"
        "AURORA: 26\n"
        "AURORA: 26\n"
        "AURORA: 3\n"
        "AURORA: 73\n"
        "AURORA: 973\n"
        "AURORA: 3\n"
        "AURORA: 25\n"
        "AURORA: 243\n"
        "AURORA: 日付の形で書いてください\n"
    ),
    "period_progress.asl": (
        "AURORA: 2548\n"
        "AURORA: 9853\n"
        "AURORA: 9853\n"
        "AURORA: 83\n"
        "AURORA: 323\n"
        "AURORA: 323\n"
        "AURORA: 36\n"
        "AURORA: 876\n"
        "AURORA: 11676\n"
        "AURORA: 7\n"
        "AURORA: 75\n"
        "AURORA: 757\n"
        "AURORA: 2020\n"
        "AURORA: 2000\n"
        "AURORA: 2000\n"
        "AURORA: 日付の形で書いてください\n"
    ),
    "period_weeks.asl": (
        "AURORA: 120\n"
        "AURORA: 1200\n"
        "AURORA: 12000\n"
        "AURORA: 364\n"
        "AURORA: 1407\n"
        "AURORA: 1407\n"
        "AURORA: 157\n"
        "AURORA: 3810\n"
        "AURORA: 50769\n"
        "AURORA: 1820\n"
        "AURORA: 7037\n"
        "AURORA: 7037\n"
        "AURORA: 728\n"
        "AURORA: 2816\n"
        "AURORA: 2816\n"
        "AURORA: 日付の形で書いてください\n"
    ),
    "assorting.asl": (
        'AURORA: {"a": 1, "b": 2, "c": 3}\n'
        'AURORA: {"d": 4, "e": 5}\n'
        'AURORA: {"f": 6, "g": 7}\n'
        'AURORA: {"h": 8, "i": 9}\n'
        "AURORA: 3\n"
        "AURORA: 3\n"
        'AURORA: {"a": 5, "c": 3, "e": 4}\n'
        'AURORA: {"b": 1, "c": 3, "d": 2}\n'
        "AURORA: [5, 3, 4]\n"
        "AURORA: [1, 3, 2]\n"
        "AURORA: [6, 6, 3]\n"
        "AURORA: [2, 3, 3]\n"
        "AURORA: [4.0, 4.5, 3.0]\n"
        "AURORA: 境界の種類が違います\n"
    ),
    "piling.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 82\n"
        "AURORA: 88\n"
        "AURORA: 60\n"
        "AURORA: 17\n"
        "AURORA: 2188\n"
        "AURORA: 125.00000000000001\n"
        "AURORA: 1.25e-10\n"
        "AURORA: 125.0\n"
        "AURORA: 1.25e-08\n"
        "AURORA: 125.00000000000001\n"
        "AURORA: 大きすぎます\n"
    ),
    "competing.asl": (
        "AURORA: 1.0227486757097464\n"
        "AURORA: 6.051071975802951\n"
        "AURORA: 2.639214654390204\n"
        "AURORA: 3\n"
        "AURORA: 1\n"
        "AURORA: -1\n"
        "AURORA: 2.073216002755476\n"
        "AURORA: 0.03521764775201636\n"
        'AURORA: ["さくら", "かえで", "ゆず", "つばき", '
        '"あおい", "わかば"]\n'
        'AURORA: ["あおい", "わかば", "さくら", "つばき", '
        '"ゆず", "かえで"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "つばき", '
        '"わかば", "ゆず"]\n'
        'AURORA: ["ゆず", "わかば", "さくら", "つばき", '
        '"あおい", "かえで"]\n'
        'AURORA: ["あおい", "ゆず", "かえで"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "つばき", '
        '"ゆず", "わかば"]\n'
        "AURORA: 範囲が逆です\n"
    ),
    "dispersing.asl": (
        "AURORA: 7.899999999999999\n"
        "AURORA: 2.549019607843137\n"
        "AURORA: 1.3703703703703705\n"
        "AURORA: 0.15625\n"
        "AURORA: 0.7391304347826086\n"
        "AURORA: 0.5\n"
        "AURORA: 0.75\n"
        "AURORA: 0.7071067811865476\n"
        "AURORA: 2.2219\n"
        "AURORA: 1.1926\n"
        "AURORA: 0.9463946303571862\n"
        "AURORA: 1.415037499278844\n"
        "AURORA: 2.82842712474619\n"
        "AURORA: 次数は 1 以外です\n"
    ),
    "assessing.asl": (
        "AURORA: 0.055585857369545355\n"
        "AURORA: 0.11465446423974268\n"
        "AURORA: 0.1064401352862232\n"
        "AURORA: 0.7272727272727273\n"
        "AURORA: 2.549019607843137\n"
        "AURORA: 0.3485915492957746\n"
        "AURORA: 0.6666666666666666\n"
        "AURORA: 0.18822917985901572\n"
        "AURORA: 8.0\n"
        "AURORA: 7.6\n"
        "AURORA: 0.25\n"
        "AURORA: 0.6\n"
        "AURORA: [4.666666666666667, 6.666666666666667]\n"
        "AURORA: [3, 4.5, 6, 6.5, 7, 7.5, 8, 8]\n"
        "AURORA: 不平等回避度は 0 以上です\n"
    ),
    "dealing.asl": (
        "AURORA: -2.5013144785057\n"
        "AURORA: 12.527433758487923\n"
        "AURORA: -3.1019951831565815\n"
        "AURORA: 4\n"
        "AURORA: 2\n"
        "AURORA: 0\n"
        "AURORA: 1\n"
        "AURORA: 6.0267675351273855\n"
        'AURORA: ["あおい", "かえで", "さくら", "つばき", '
        '"ゆず"]\n'
        'AURORA: ["あおい", "かえで", "ゆず", "さくら", '
        '"つばき"]\n'
        'AURORA: ["かえで", "さくら", "あおい", "つばき", '
        '"ゆず"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "つばき", '
        '"ゆず"]\n'
        'AURORA: ["つばき", "あおい", "ゆず", "かえで", '
        '"さくら"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "つばき", '
        '"ゆず"]\n'
        "AURORA: 範囲が逆です\n"
    ),
    "tallying_up.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 58\n"
        "AURORA: 64\n"
        "AURORA: 40\n"
        "AURORA: 65\n"
        "AURORA: 82\n"
        "AURORA: 125.0\n"
        "AURORA: 0.000125\n"
        "AURORA: 125.0\n"
        "AURORA: 0.0125\n"
        "AURORA: 125.0\n"
        "AURORA: 大きすぎます\n"
    ),
    "halving.asl": (
        "AURORA: [1, 2, 3]\n"
        "AURORA: [4, 5]\n"
        "AURORA: [10, 30, 50]\n"
        "AURORA: [20, 40]\n"
        "AURORA: [3, 4]\n"
        "AURORA: [1, 0]\n"
        "AURORA: [3, 2, 1]\n"
        "AURORA: [3, 2, 5]\n"
        "AURORA: [9, 1, 2, 3, 8]\n"
        "AURORA: [1, 3, 4, 2, 5]\n"
        "AURORA: [3.0, 0.5]\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 0 では割れません\n"
    ),
    "cupboard.asl": (
        'AURORA: {"a": 1, "b": 2, "c": 3}\n'
        'AURORA: {"d": 4, "e": 5}\n'
        'AURORA: {"a": 10, "c": 30}\n'
        'AURORA: {"b": 20, "d": 40}\n'
        'AURORA: {"a": 3, "c": 2, "d": 1}\n'
        'AURORA: {"a": 3, "c": 2, "d": 5}\n'
        'AURORA: {"a": 9, "c": 1, "d": 2, "b": 3, "e": 8}\n'
        'AURORA: {"a": 1, "c": 3, "d": 4, "b": 2, "e": 5}\n'
        'AURORA: ["b", "c"]\n'
        "AURORA: 2\n"
        'AURORA: {"a": 9, "b": 4}\n'
        'AURORA: {"a": 3.0, "b": 1.4142135623730951}\n'
        'AURORA: {"a": 1, "b": 0, "c": -1}\n'
        "AURORA: 負の数の平方根は求められません\n"
    ),
    "cataloguing.asl": (
        "AURORA: key,value\negg,3\nmilk,2\n\n"
        "AURORA: egg=3\nmilk=2\n\n"
        "AURORA: key,value\negg,3\nnote,egg box\n\n"
        "AURORA: egg=3&note=egg+box\n"
        'AURORA: {"section": "pantry", "key": "egg", '
        '"value": "3"}\n'
        '{"section": "fridge", "key": "", "value": ""}\n\n'
        "AURORA: [pantry]\negg=3\n\n[fridge]\n\n"
        'AURORA: ["name", "count"]\n'
        'AURORA: ["name", "count"]\n'
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        'AURORA: ["pantry"]\n'
        "AURORA: 見出しが違います\n"
    ),
    "drawer.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: 2026/memo.txt\n"
        "AURORA: .\n"
        "AURORA: 2026/memo.txt\n"
        "AURORA: journal/2026\n"
        "AURORA: .\n"
        "AURORA: 2026/memo.txt\n"
        "AURORA: 2026/memo.txt/journal\n"
        "AURORA: memo.txt/2026/journal\n"
        "AURORA: 位置が範囲外です\n"
    ),
    "decades.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 2036-12-23\n"
        "AURORA: 2038-02-28 13:05:09\n"
        "AURORA: 3\n"
        "AURORA: 92\n"
        "AURORA: 8\n"
        "AURORA: 66\n"
        "AURORA: 26\n"
        "AURORA: 27\n"
        "AURORA: 52\n"
        "AURORA: 2026-10-01\n"
        "AURORA: 2027-03-31 13:05:09\n"
        "AURORA: 曜日番号は 1 から 7 です\n"
    ),
    "pathway.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: journal\n"
        "AURORA: memo.txt\n"
        'AURORA: ["2026"]\n'
        'AURORA: ["2026", "12"]\n'
        "AURORA: journal/journal/memo.txt\n"
        "AURORA: 2026/memo.txt/journal\n"
        "AURORA: memo.txt/journal/2026\n"
        "AURORA: journal/memo.txt/notes\n"
        "AURORA: journal/memo.txt\n"
        "AURORA: 取り出せる部分がありません\n"
    ),
    "wayfinding.asl": (
        'AURORA: ["journal", "2026"]\n'
        'AURORA: ["12", "memo.txt"]\n'
        'AURORA: ["journal", "12"]\n'
        'AURORA: ["2026", "memo.txt"]\n'
        "AURORA: journal/memo.txt\n"
        "AURORA: journal/a\n"
        "AURORA: journal/notes/memo.txt\n"
        "AURORA: journal/12/memo.txt/2026\n"
        'AURORA: ["bb", "ccc"]\n'
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 取り除ける部分がありません\n"
    ),
    "ledgering.asl": (
        'AURORA: | section | key | value |\n'
        '| --- | --- | --- |\n'
        '| pantry | egg | 3 |\n'
        '| fridge |  |  |\n'
        '\n'
        'AURORA: [pantry]\n'
        'egg=3\n'
        '\n'
        '[fridge]\n'
        '\n'
        'AURORA: | section | key | value |\n'
        '| --- | --- | --- |\n'
        '| pantry | egg | 3 |\n'
        '| pantry | fresh | true |\n'
        '| fridge |  |  |\n'
        '\n'
        'AURORA: [pantry]\n'
        'egg = "3"\n'
        'fresh = "true"\n'
        '\n'
        '[fridge]\n'
        '\n'
        'AURORA: | key | value |\n'
        '| --- | --- |\n'
        '| egg | 3 |\n'
        '| milk | 2 |\n'
        '\n'
        'AURORA: egg=3\n'
        'milk=2\n'
        '\n'
        'AURORA: | key | value |\n'
        '| --- | --- |\n'
        '| egg | 3 |\n'
        '| note | egg box |\n'
        '\n'
        'AURORA: egg=3&note=egg+box\n'
        'AURORA: {"section": "pantry", "key": "egg", "value": 3}\n'
        '{"section": "pantry", "key": "fresh", "value": true}\n'
        '{"section": "fridge", "key": "", "value": ""}\n'
        '\n'
        'AURORA: [pantry]\n'
        'egg = 3\n'
        'fresh = true\n'
        '\n'
        '[fridge]\n'
        '\n'
        'AURORA: ["egg"]\n'
        'AURORA: {"pantry": 2, "fridge": 0}\n'
        'AURORA: 2\n'
        'AURORA: 見出しが違います\n'
    ),
    "sieving.asl": (
        'AURORA: ["a1", "bb22", "ccc333"]\n'
        'AURORA: ["dddd4444", "eeeee55555"]\n'
        'AURORA: ["a1", "ccc333", "eeeee55555"]\n'
        'AURORA: ["bb22", "dddd4444"]\n'
        'AURORA: ["dddd4444", "eeeee55555"]\n'
        'AURORA: ["a1", "bb22"]\n'
        "AURORA: EGG 12 MILK 3\n"
        "AURORA: egg 12 milk 3\n"
        'AURORA: ["eeeee55555", "dddd4444", "ccc333", "bb22", "a1"]\n'
        "AURORA: 8\n"
        "AURORA: 4\n"
        "AURORA: 2\n"
        "AURORA: 3.0\n"
        "AURORA: 長さは 0 以上です\n"
    ),
    "bracket.asl": (
        "AURORA: 4.659389550619531\n"
        "AURORA: 6\n"
        "AURORA: 0.481798710560839\n"
        "AURORA: 3\n"
        "AURORA: 16.798466103143422\n"
        "AURORA: 13\n"
        "AURORA: 8\n"
        "AURORA: 0\n"
        "AURORA: [1, 3, 2, 4, 6, 5]\n"
        "AURORA: [1, 2, 4, 3, 6, 5]\n"
        "AURORA: [2, 3, 1, 5, 6, 4]\n"
        "AURORA: [1, 2, 3, 5, 4, 6]\n"
        "AURORA: え\n"
        "AURORA: 空のリストからは選べません\n"
    ),
    "robustness.asl": (
        "AURORA: 0.8660254037844386\n"
        "AURORA: 0.6666666666666666\n"
        "AURORA: 0.816496580927726\n"
        "AURORA: 0.8571428571428571\n"
        "AURORA: 0.9258200997725514\n"
        "AURORA: 2.2239\n"
        "AURORA: 3.1450739999999997\n"
        "AURORA: 7.616775833414801\n"
        "AURORA: 6.598662890067602\n"
        "AURORA: 0.9016844005556022\n"
        "AURORA: 2.82842712474619\n"
        "AURORA: 2.6666666666666665\n"
        "AURORA: 2.6666666666666665\n"
        "AURORA: 0.5\n"
        "AURORA: 次数は 1 以外です\n"
    ),
    "signaling.asl": (
        "AURORA: 109876865\n"
        "AURORA: 2033385582\n"
        "AURORA: 399163352\n"
        "AURORA: true\n"
        "AURORA: 6175726f7261\n"
        "AURORA: &875R;W)A\n"
        "AURORA: Dxurud Vdxfh!\n"
        "AURORA: Aurora Sauce!\n"
        "AURORA: Zfiliz\n"
        "AURORA: Aurora\n"
        "AURORA: ... --- ... / .- ..- .-. --- .-. .- / "
        ".---- ..--- ...--\n"
        "AURORA: sos aurora\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: モールス信号にできない文字です\n"
    ),
    "winnowing.asl": (
        'AURORA: ["a1", "bb22"]\n'
        'AURORA: ["ccc333", "dddd4444"]\n'
        'AURORA: ["eeeee55555", "ffffff666666"]\n'
        'AURORA: ["ccc333", "dddd4444", "eeeee55555", '
        '"ffffff666666"]\n'
        'AURORA: ["a1", "bb22", "ccc333", "dddd4444"]\n'
        'AURORA: ["a1", "bb22"]\n'
        'AURORA: ["ffffff666666", "eeeee55555"]\n'
        "AURORA: [2, 2, 2, 2, 2]\n"
        'AURORA: ["a1", "dddd4444", "ccc333", "bb22", '
        '"eeeee55555", "ffffff666666"]\n'
        "AURORA: 3\n"
        "AURORA: 2\n"
        "AURORA: 2\n"
        "AURORA: 2.0\n"
        "AURORA: 個数は一致の個数までです\n"
    ),
    "wrapping.asl": (
        "AURORA: 0eead800a7bb14ae70100898ede930c3\n"
        "AURORA: 2e662cb0e1d3c5747a35a3278aee68f5cf2f6c78\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 4182965735\n"
        "AURORA: 3793854125\n"
        "AURORA: 224353407\n"
        "AURORA: true\n"
        "AURORA: 4NaxjMa3m\n"
        "AURORA: foobar\n"
        "AURORA: true\n"
        "AURORA: 666f6f626172\n"
        "AURORA: 4NaxjMa3m\n"
        "AURORA: +U3UwaHJbTnM-\n"
        "AURORA: 卵と牛乳\n"
        "AURORA: true\n"
        "AURORA: UTF-7 の形ではありません\n"
    ),
    "centuries.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 2126-12-23\n"
        "AURORA: 2128-02-29 13:05:09\n"
        "AURORA: 3\n"
        "AURORA: 182\n"
        "AURORA: 98\n"
        "AURORA: 130\n"
        "AURORA: 52\n"
        "AURORA: 14\n"
        "AURORA: 27\n"
        "AURORA: 1\n"
        "AURORA: 2\n"
        "AURORA: 曜日番号は 1 から 7 です\n"
    ),
    "millennia.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 3026-12-23\n"
        "AURORA: 3028-02-29 13:05:09\n"
        "AURORA: 3\n"
        "AURORA: 2020-01-01\n"
        "AURORA: 2029-12-31\n"
        "AURORA: 3653\n"
        "AURORA: 1104\n"
        "AURORA: 2609\n"
        "AURORA: 1044\n"
        "AURORA: 522\n"
        "AURORA: 521\n"
        "AURORA: 曜日番号は 1 から 7 です\n"
    ),
    "proofreading.asl": (
        "AURORA: egg milk\n"
        "AURORA: sugar flour\n"
        "AURORA: egg\n"
        "milk powder\n"
        "AURORA: milk powder\n"
        "sugar\n"
        "AURORA: sugar\n"
        "milk powder\n"
        "egg\n"
        "AURORA: agrsu\n"
        'AURORA: ["egg", "milk", "sugar"]\n'
        "AURORA: たまご\n"
        "AURORA: milk powder\n"
        "AURORA: egg\n"
        "AURORA: [3, 11, 5]\n"
        "AURORA: [3, 4, 5]\n"
        "AURORA: 3\n"
        "AURORA: 単語数が範囲外です\n"
    ),
    "stocktaking.asl": (
        'AURORA: {"milk": 2, "sugar": 1}\n'
        'AURORA: [{"egg": 3}, {"milk": 2, "sugar": 1}]\n'
        'AURORA: [{"egg": 3, "milk": 2}, {"sugar": 1}]\n'
        'AURORA: ["egg", "milk"]\n'
        'AURORA: ["sugar"]\n'
        'AURORA: {"egg": 3}\n'
        'AURORA: {"egg": 3, "milk": 0, "sugar": 0}\n'
        'AURORA: {"数値": ["egg"], "文字列": ["name"], '
        '"真偽値": ["fresh"]}\n'
        'AURORA: {"egg": 13, "milk": 12}\n'
        'AURORA: {"1": 1, "2": 1, "3": 1}\n'
        "AURORA: 5\n"
        "AURORA: egg\n"
        "AURORA: milk\n"
        "AURORA: 位置が範囲外です\n"
    ),
    "reshuffling.asl": (
        "AURORA: [30, 10, 30]\n"
        "AURORA: [20]\n"
        "AURORA: [10, 99, 30]\n"
        "AURORA: [2, 3, 1, 4]\n"
        "AURORA: [2]\n"
        "AURORA: [1, 1, 3]\n"
        "AURORA: 3\n"
        "AURORA: 3\n"
        "AURORA: 1\n"
        'AURORA: ["a", "b"]\n'
        'AURORA: ["c"]\n'
        'AURORA: [[1, "a"], [2, 0], [3, 0]]\n'
        "AURORA: [[1, 3], [2, 0]]\n"
        "AURORA: 位置が範囲外です\n"
    ),
    "slicing.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 34\n"
        "AURORA: 40\n"
        "AURORA: 20\n"
        "AURORA: 11\n"
        "AURORA: 15\n"
        "AURORA: 125.0\n"
        "AURORA: 1.25\n"
        "AURORA: 125.0\n"
        "AURORA: 0.125\n"
        "AURORA: [1, 8]\n"
        "AURORA: 大きすぎます\n"
    ),
    "figuring.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 46\n"
        "AURORA: 52\n"
        "AURORA: 30\n"
        "AURORA: 21\n"
        "AURORA: 29\n"
        "AURORA: 125.0\n"
        "AURORA: 0.0125\n"
        "AURORA: [1, 80]\n"
        "AURORA: 125.0\n"
        "AURORA: 1250.0\n"
        "AURORA: 大きすぎます\n"
    ),
    "picking.asl": (
        "AURORA: 8.764804749368428\n"
        "AURORA: 0.966265825466087\n"
        "AURORA: 0.39336379827038526\n"
        "AURORA: 0.7178264128939378\n"
        "AURORA: 1.4160582241488087\n"
        "AURORA: 17.25695365269813\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
        'AURORA: ["あおい", "かえで", "さくら"]\n'
        'AURORA: ["さくら", "つばき", "ゆず"]\n'
        'AURORA: [["つばき", "かえで"], '
        '["あおい", "さくら", "ゆず"]]\n'
        'AURORA: ["あおい", "つばき", "ゆず"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "つばき", '
        '"ゆず"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "つばき", '
        '"ゆず"]\n'
        "AURORA: 取り出せません\n"
    ),
    "appraising.asl": (
        "AURORA: 10.01873245475694\n"
        "AURORA: 11.309859154929578\n"
        "AURORA: 8.0\n"
        "AURORA: 8.0\n"
        "AURORA: [5.625, 6.75, 7.625, 8, 8.375, 9.25, "
        "11.25]\n"
        "AURORA: 7.899999999999999\n"
        "AURORA: 0.26582278481012633\n"
        "AURORA: 1.95\n"
        "AURORA: [[6, 0.25], [8, 0.75], [10, 1.0]]\n"
        "AURORA: [[0.0, 0.0], [0.3333333333333333, 0.0], "
        "[0.6666666666666666, 0.25], [1.0, 1.0]]\n"
        "AURORA: 0.33333333333333337\n"
        "AURORA: 1.0\n"
        "AURORA: 1.0\n"
        "AURORA: 足りません\n"
    ),
    "gauging.asl": (
        "AURORA: [[3, 1], [6, 1], [7, 1], [8, 2], [9, 1], "
        "[10, 1], [20, 1]]\n"
        "AURORA: 2\n"
        "AURORA: 37.5\n"
        "AURORA: 37.5\n"
        "AURORA: 62.5\n"
        "AURORA: [7, 8, 8, 9]\n"
        "AURORA: [7, 7, 8, 7, 9, 8, 9, 9]\n"
        "AURORA: [1.0, 1.0, 1.0]\n"
        "AURORA: [1.0, 1.0, 1.0]\n"
        "AURORA: [7, 5]\n"
        "AURORA: [0.0, 1.0, 2.6666666666666665]\n"
        "AURORA: [0.0, 1.0, 1.632993161855452]\n"
        "AURORA: 0.41666666666666663\n"
        "AURORA: 範囲が逆です\n"
    ),
    "sampling.asl": (
        "AURORA: 2.192079291976482\n"
        "AURORA: 2.1733619071745576\n"
        "AURORA: 2.1974305138328716\n"
        "AURORA: 9.392835483148598\n"
        "AURORA: 0.8701863212438659\n"
        "AURORA: 1.163314937071931\n"
        "AURORA: 0.41960444926701224\n"
        "AURORA: 2\n"
        'AURORA: ["かえで", "さくら"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "ゆず"]\n'
        'AURORA: ["かえで", "つばき"]\n'
        'AURORA: ["さくら", "かえで", "あおい", "つばき", '
        '"ゆず"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "つばき", '
        '"ゆず"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "つばき", '
        '"ゆず"]\n'
        "AURORA: 確率がありません\n"
    ),
    "surveying.asl": (
        "AURORA: [6, 8, 7, 9, 8, 10]\n"
        "AURORA: [21, 24, 24, 27]\n"
        "AURORA: [6, 7, 7, 8]\n"
        "AURORA: [8, 9, 9, 10]\n"
        "AURORA: [7, 8, 8, 9]\n"
        "AURORA: [7.25, 8, 8.75]\n"
        "AURORA: [0.0, 0.5, 0.25, 0.75, 0.5, 1.0]\n"
        "AURORA: [-1.3489815189531904, -0.6744907594765952, "
        "0.0, 0.6744907594765952, 65.42560366922973]\n"
        "AURORA: 0.09375\n"
        "AURORA: 1.4444444444444444\n"
        "AURORA: 8\n"
        "AURORA: 3\n"
        "AURORA: 3.7797631496846193\n"
        "AURORA: 17.333333333333332\n"
        "AURORA: 0.3333333333333333\n"
        "AURORA: [6, 8, 7, 9, 8, 10]\n"
        "AURORA: 散らばりは決められません\n"
    ),
    "tossing.asl": (
        "AURORA: 0.6025219006354479\n"
        "AURORA: 0.6177886832352222\n"
        "AURORA: -0.8855954789794453\n"
        "AURORA: 1\n"
        "AURORA: 3\n"
        "AURORA: 4\n"
        "AURORA: 1\n"
        "AURORA: -0.390326439014835\n"
        'AURORA: ["かえで", "さくら"]\n'
        'AURORA: [["あおい"], [], '
        '["かえで", "さくら", "つばき", "ゆず"]]\n'
        'AURORA: ["あおい", "もも", "さくら", "つばき", "ゆず"]\n'
        'AURORA: ["あおい", "かえで", "かえで", "さくら", '
        '"つばき", "ゆず"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "ゆず", "つばき"]\n'
        'AURORA: ["あおい", "かえで", "さくら", "つばき", "ゆず"]\n'
        "AURORA: 置き換えられません\n"
    ),
    "figurate.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 22\n"
        "AURORA: 28\n"
        "AURORA: 123\n"
        "AURORA: 52\n"
        "AURORA: 9\n"
        "AURORA: [1, 6]\n"
        "AURORA: [2, 3]\n"
        "AURORA: -1\n"
        "AURORA: 125.0\n"
        "AURORA: 12.5\n"
        "AURORA: 割れません\n"
    ),
    "bundling.asl": (
        "AURORA: [1, 2, 1]\n"
        "AURORA: [1, 9, 1, 2]\n"
        "AURORA: [1, 2, 1, 9]\n"
        "AURORA: [1, 0, 2]\n"
        "AURORA: [1, 0, 2]\n"
        'AURORA: [["a", "a"], ["b", "b", "b"], ["a"]]\n'
        "AURORA: [2, 3, 1]\n"
        'AURORA: ["a", "b", "a"]\n'
        "AURORA: [[1, 2, 3], [4, 5]]\n"
        "AURORA: [[1, 2], [3, 4], [5, 6]]\n"
        "AURORA: 2\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: ありません\n"
    ),
    "indexing.asl": (
        'AURORA: ["apple", "apricot"]\n'
        'AURORA: ["banana"]\n'
        'AURORA: ["apricot"]\n'
        'AURORA: {"apple": 3, "berry": 2}\n'
        'AURORA: {"apple": 3, "banana": 2}\n'
        'AURORA: {"apple": 3}\n'
        'AURORA: {"apple": 0, "banana": 0, "cherry": 1}\n'
        'AURORA: {"apple": 3, "banana": 2}\n'
        'AURORA: {"b": [1], "c": "de", "a": "xyz"}\n'
        'AURORA: {"a": "xyz", "c": "de", "b": [1]}\n'
        'AURORA: {"1": 1, "2": 2, "3": 1}\n'
        "AURORA: ccc\n"
        "AURORA: a\n"
        "AURORA: 25\n"
        "AURORA: 3.5355339059327378\n"
        "AURORA: ありません\n"
    ),
    "identifying.asl": (
        "AURORA: 3324270046\n"
        "AURORA: 4077605343229831646\n"
        "AURORA: 896136206\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: WP6VA\n"
        "AURORA: 卵\n"
        "AURORA: 卵\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 00616263\n"
        "AURORA: 01GP4RR\n"
        "AURORA: 8yg1h\n"
        "AURORA: 卵\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 00616263\n"
        "AURORA: 03ssir\n"
        "AURORA: Base36 の形ではありません\n"
    ),
    "screening.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        'AURORA: ["cd34"]\n'
        'AURORA: ["cd34"]\n'
        'AURORA: ["ab12"]\n'
        "AURORA: 3\n"
        "AURORA: 2.0\n"
        "AURORA: 2\n"
        "AURORA: 3\n"
        "AURORA: [2]\n"
        "AURORA: 卵12個、牛乳#本、卵12個、砂糖100g\n"
        "AURORA: 卵[12]個、牛乳3本、卵12個、砂糖100g\n"
        "AURORA: 卵12個、牛乳3本、卵12個、砂糖[100]g\n"
        "AURORA: 何番目かは 1 以上です\n"
    ),
    "sifting.asl": (
        "AURORA: false\n"
        "AURORA: true\n"
        'AURORA: ["100"]\n'
        'AURORA: ["3"]\n'
        'AURORA: ["12", "12"]\n'
        'AURORA: ["ab12", "ef12"]\n'
        'AURORA: ["ab12"]\n'
        'AURORA: ["cd34"]\n'
        "AURORA: 卵**個、牛乳3本、卵12個、砂糖100g\n"
        "AURORA: 卵12個、牛乳3本、卵12個、砂糖###g\n"
        "AURORA: 卵\n卵焼き\n"
        "AURORA: [1, 3]\n"
        "AURORA: 2.0\n"
        "AURORA: 長さは 0 以上です\n"
    ),
    "registering.asl": (
        'AURORA: {"name": "egg", "count": "3"}\n'
        '{"name": "milk", "count": "2"}\n\n'
        "AURORA: name,count\negg,3\nmilk,2\n\n"
        'AURORA: {"name": "egg", "count": "3"}\n\n'
        "AURORA: | name | count |\n| --- | --- |\n| egg | 3 |\n\n"
        "AURORA: section,key,value\npantry,egg,3\nfridge,,\n\n"
        "AURORA: [pantry]\negg=3\n\n[fridge]\n\n"
        "AURORA: 3\n2\n1\n\n"
        "AURORA: b=2\na=1\n\n"
        "AURORA: b=egg+box&a=1\n"
        "AURORA: 2\n"
        "AURORA: 1\n"
        'AURORA: {"pantry": 1, "fridge": 0}\n'
        'AURORA: ["title", "pantry"]\n'
        "AURORA: 見出しが違います\n"
    ),
    "cubby.asl": (
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: false\n"
        "AURORA: 2026\n"
        "AURORA: 2026/memo.txt\n"
        "AURORA: journal/2026\n"
        "AURORA: .\n"
        "AURORA: memo.txt/2026/journal\n"
        "AURORA: /memo.txt/journal\n"
        "AURORA: journal/2026\n"
        "AURORA: .\n"
        "AURORA: 位置が範囲外です\n"
    ),
    "semester.asl": (
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: 2026-07-31\n"
        "AURORA: 2025-12-23 13:05:09\n"
        "AURORA: 2\n"
        "AURORA: 3\n"
        "AURORA: 132\n"
        "AURORA: 52\n"
        "AURORA: 261\n"
        "AURORA: 104\n"
        "AURORA: 14\n"
        "AURORA: 2027-01-01\n"
        "AURORA: 2027-03-31 13:05:09\n"
        "AURORA: 曜日番号は 1 から 7 です\n"
    ),
    "kana.asl": (
        "AURORA: 2\n"
        "AURORA: 5\n"
        "AURORA: 2\n"
        "AURORA: 卵・牛乳・砂糖\n"
        "AURORA: 卵牛乳\n"
        'AURORA: ["卵", "牛乳", "砂糖"]\n'
        "AURORA: 卵焼き\n"
        "AURORA: 卵焼き  \n"
        "AURORA: 卵焼き\n"
        "AURORA: タマゴヤキ\n"
        "AURORA: たまごやき\n"
        "AURORA: true\n"
        "AURORA: true\n"
        "AURORA: false\n"
        "AURORA: 候補が空です\n"
    ),
    "spelling.asl": (
        "AURORA: sug\n"
        "AURORA: ar\n"
        "AURORA: sgr\n"
        "AURORA: ua\n"
        'AURORA: ["egg", "sugar"]\n'
        'AURORA: ["milk", "flour"]\n'
        "AURORA: milk sugar\n"
        "AURORA: egg milk\n"
        "AURORA: sagur\n"
        "AURORA: sgaur\n"
        'AURORA: ["milk", "sugar", "flour"]\n'
        "AURORA: 3\n"
        "AURORA: 2\n"
        "AURORA: 取り除ける単語はありません\n"
    ),
}


def test_every_example_has_a_golden_expectation():
    shipped = sorted(path.name for path in (ROOT / "examples").glob("*.asl"))

    assert shipped == sorted(EXPECTED)


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_example_output_matches_golden(name: str, tmp_path):
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    # 🌡️ 実行環境に同名の環境変数があっても結果が変わらないよう、
    # サンプルが読む名前は固定値で上書きし、未設定の名前は消す。
    env.pop("ASL_NOT_SET", None)
    env.update(ENVIRON.get(name, {}))
    # 📁 ファイルを書くサンプル（notebook.asl）がリポジトリを
    # 汚さないよう、作業フォルダは一時フォルダにする。
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "asl.cli",
            "run",
            str(ROOT / "examples" / name),
            *ARGS.get(name, []),
        ],
        cwd=tmp_path,
        env=env,
        input=STDIN.get(name, ""),
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert _normalize_floats(result.stdout) == _normalize_floats(
        EXPECTED[name]
    )
    assert result.stderr == ""


# 🧪 小数の末尾の桁は OS の数学ライブラリ（pow / log など）の
# 最終桁の差で変わりうるため、有効数字 12 桁にそろえて比べる。
# 整数と文字列はそのまま厳密に比べる。
_FLOAT_TOKEN = re.compile(r"-?\d+\.\d+(?:[eE][+-]?\d+)?")


def _normalize_floats(text: str) -> str:
    # 🧪 パスの区切り（Windows の「\\」）も「/」にそろえる。
    text = text.replace("\\", "/")
    return _FLOAT_TOKEN.sub(
        lambda match: format(float(match.group()), ".12g"), text
    )
