# 🧺 3 等分と小さい・大きい要素の取り除き・保持
# （Phase 146：リストの拡充 12）
say first_third([1, 2, 3, 4, 5, 6, 7]);
say middle_third([1, 2, 3, 4, 5, 6, 7]);
say last_third([1, 2, 3, 4, 5, 6, 7]);
say drop_smallest([3, 1, 4, 1, 5], 2);
say drop_largest([3, 1, 4, 1, 5], 2);
say keep_smallest([3, 1, 4, 1, 5], 3);
say keep_largest([3, 1, 4, 1, 5], 3);

# 隣り合う絶対差と境界より上・下の件数
say adjacent_absolute_differences([2, 6, 3, 3]);
say count_above_value([1, 2, 3, 4], 2);
say count_below_value([1, 2, 3, 4], 3);

# 範囲内の位置と要素、範囲の降順の並び替え
say indices_between([5, 1, 3, 2, 4], 2, 4);
say elements_between([5, 1, 3, 2, 4], 2, 4);
say reverse_sort_range([9, 3, 1, 2, 8], 1, 4);

# 個数が要素より多い場合はエラーになり、
# try / rescue で受け止められる
try {
  say drop_smallest([1, 2], 3);
} rescue problem {
  say "個数が多すぎます";
}
