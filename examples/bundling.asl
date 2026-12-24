# 🧺 値の取り除きと置き換え、連続の組分けと切り分け
# （Phase 102：リストの拡充 8）

# 最後の値の取り除きと、最初・最後の値の置き換え
say remove_last_value([1, 2, 1, 2], 2);
say replace_first_value([1, 2, 1, 2], 2, 9);
say replace_last_value([1, 2, 1, 2], 2, 9);

# 先頭・末尾に続く値の取り除き（途中の同じ値は残る）
say trim_start_value([0, 0, 1, 0, 2], 0);
say trim_end_value([1, 0, 2, 0, 0], 0);

# 連続した同じ値の組分けと、連続の長さと値
say group_consecutive(["a", "a", "b", "b", "b", "a"]);
say run_lengths(["a", "a", "b", "b", "b", "a"]);
say run_values(["a", "a", "b", "b", "b", "a"]);

# 均等な切り分けと、間隔を空けた窓
say split_into([1, 2, 3, 4, 5], 2);
say windows_with_step([1, 2, 3, 4, 5, 6], 2, 2);

# 共通する種類の件数と、包含・共通なしの判定
say count_common([1, 2, 2, 3], [2, 3, 4]);
say is_subset([2, 3, 3], [1, 2, 3, 4]);
say is_disjoint([1, 2], [3, 4]);

# 無い値は取り除けず、try / rescue で受け止められる
try {
  say remove_last_value([1, 2], 3);
} rescue problem {
  say "ありません";
}
