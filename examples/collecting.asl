# 🧺 連続した部分の検索・置換と重複の集計を試す（Phase 91：リストの拡充 7）

# 連続した部分の最初・最後の位置と、重なりも含めた件数
say index_of_sublist([1, 2, 3, 2, 3], [2, 3]);
say last_index_of_sublist([1, 2, 3, 2, 3], [2, 3]);
say count_sublist([1, 1, 1], [1, 1]);
say index_of_sublist([1, 2], [3]);

# 連続した部分の置換と取り除き（左から順に、重ならない場所だけ）
say replace_sublist([1, 2, 3, 2, 3], [2, 3], [9]);
say remove_sublist([1, 2, 3, 2, 3], [2, 3]);

# 重複する値・1 回だけの値・指定の個数の値と、重複の判定
say duplicate_values(["a", "b", "a", "c", "b"]);
say singleton_values(["a", "b", "a", "c", "b"]);
say values_with_count(["a", "b", "a", "c", "b"], 2);
say has_duplicates([1, 2, 1]);
say all_distinct([1, 2, 3]);

# 隣り合う組、[値, 個数] の組の展開、末尾からの取り出し
say adjacent_pairs([1, 2, 3]);
say expand_runs([["a", 2], ["b", 1], ["c", 0]]);
say nth_from_end([10, 20, 30], 0);
say nth_from_end([10, 20, 30], 2);

# 形の違う入力は try / rescue で受け止められる
try {
  say remove_sublist([1, 2], []);
} rescue problem {
  say "探す並びは空にできません";
}
