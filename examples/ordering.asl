# 🧺 要素の入れ替えと範囲の逆順、中央の要素
# （Phase 124：リストの拡充 10）
say swap_elements([10, 20, 30], 0, 2);
say reverse_range([1, 2, 3, 4, 5], 1, 4);
say center_elements([1, 2, 3]);
say center_elements([1, 2, 3, 4]);

# 逆転の件数と単調な連続
say count_inversions([3, 1, 2]);
say longest_ascending_run([1, 2, 2, 1, 3, 4]);
say longest_descending_run([4, 3, 3, 1, 2]);
say split_ascending_runs([1, 3, 2, 2, 5]);
say split_descending_runs([5, 3, 4, 4, 1]);

# 隣り合う組の件数と和・積
say count_ascending_pairs([1, 3, 3, 2]);
say count_descending_pairs([1, 3, 3, 2]);
say count_equal_pairs([1, 3, 3, 2]);
say adjacent_sums([1, 2, 3]);
say adjacent_products([2, 3, 4]);

# 範囲外の位置は求められず、
# try / rescue で受け止められる
try {
  say swap_elements([1, 2], 0, 2);
} rescue problem {
  say "位置が範囲外です";
}
