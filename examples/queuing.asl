# 🧺 リストの抽出・変換・集計を試す（Phase 69：リストの拡充 5）
add queue = ["卵", "卵", "牛乳", "卵", "小麦粉"];

# 先頭から同じ値が続く分を取り出す／落とす
say take_while_value(queue, "卵");
say drop_while_value(queue, "卵");

# 間隔を空けて取り出す（開始位置も指定できる）
say every_nth([10, 20, 30, 40, 50], 2);
say every_nth([10, 20, 30, 40, 50], 2, 1);

# 指定の長さまで前後を埋める（長ければ切り詰めない）
say pad_start_list([3, 4], 4, 0);
say pad_end_list([3, 4], 4, 0);
say pad_end_list([3, 4], 1, 0);

# 範囲を除く／位置へリストを挿入する
say remove_range([1, 2, 3, 4, 5], 1, 4);
say insert_list_at([1, 4], 1, [2, 3]);

# 最小・最大の位置と、最長の連続
say arg_min([30, 10, 20, 10]);
say arg_max([30, 10, 20, 30]);
say longest_run(queue);

# 全部同じか、先頭からの部分リスト、深い平ら化
say all_equal(["卵", "卵"]);
say prefixes(["a", "b", "c"]);
say flatten_deep([1, [2, [3, 4]], {"卵": 2}]);

# 形の違う入力は try / rescue で受け止められる
try {
  say every_nth([1, 2], 0);
} rescue problem {
  say "間隔は 1 以上で書いてください";
}
