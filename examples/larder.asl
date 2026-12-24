# 📖 3 等分と小さい・大きい組の取り除き・保持
# （Phase 147：辞書の拡充 12）
say first_third_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7});
say middle_third_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7});
say last_third_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7});
say drop_smallest_entries({"a": 3, "b": 1, "c": 4, "d": 1, "e": 5}, 2);
say drop_largest_entries({"a": 3, "b": 1, "c": 4, "d": 1, "e": 5}, 2);
say keep_smallest_entries({"a": 3, "b": 1, "c": 4, "d": 1, "e": 5}, 3);
say keep_largest_entries({"a": 3, "b": 1, "c": 4, "d": 1, "e": 5}, 3);

# 隣り合う値の絶対差と境界より上・下の件数
say adjacent_value_differences({"a": 2, "b": 6, "c": 3, "d": 3});
say count_values_above({"a": 1, "b": 2, "c": 3, "d": 4}, 2);
say count_values_below({"a": 1, "b": 2, "c": 3, "d": 4}, 3);

# 範囲内の組と値、範囲の降順の並び替え
say entries_between_values({"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 2, 4);
say values_between_values({"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 2, 4);
say reverse_sort_range_entries({"a": 9, "b": 3, "c": 1, "d": 2, "e": 8}, 1, 4);

# 個数が組より多い場合はエラーになり、
# try / rescue で受け止められる
try {
  say drop_smallest_entries({"a": 1, "b": 2}, 3);
} rescue problem {
  say "個数が多すぎます";
}
