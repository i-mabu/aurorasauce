# 🧺 位置の並びでの抽出と要素の移動
# （Phase 113：リストの拡充 9）
say take_at_indices([10, 20, 30], [2, 0, 2]);
say drop_at_indices([10, 20, 30], [0, 2]);
say replace_at_indices([10, 20, 30], [1], 99);
say move_element([1, 2, 3, 4], 0, 2);

# 値の並びでの取り除きと残し
say remove_values([1, 2, 1, 3], [1, 3]);
say keep_values([1, 2, 1, 3], [1, 3]);

# 連続の件数と長さ、最頻・最少の値
say count_runs([1, 1, 2, 2, 2, 1]);
say longest_run_length([1, 1, 2, 2, 2, 1]);
say shortest_run_length([1, 1, 2, 2, 2, 1]);
say most_common_values(["a", "b", "a", "b", "c"]);
say least_common_values(["a", "b", "a", "b", "c"]);

# 長さの違うリストの対応付けと埋めた転置
say zip_longest_lists([1, 2, 3], ["a"], 0);
say transpose_padded([[1, 2], [3]], 0);

# 範囲外の位置は求められず、
# try / rescue で受け止められる
try {
  say take_at_indices([1, 2], [2]);
} rescue problem {
  say "位置が範囲外です";
}
