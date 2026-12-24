# 🧺 前半・後半と偶数・奇数位置の要素
# （Phase 135：リストの拡充 11）
say first_half([1, 2, 3, 4, 5]);
say second_half([1, 2, 3, 4, 5]);
say even_index_elements([10, 20, 30, 40, 50]);
say odd_index_elements([10, 20, 30, 40, 50]);

# 局所的な最大・最小と最小・最大要素の取り除き
say local_maxima([1, 3, 2, 4, 1]);
say local_minima([3, 1, 2, 0, 4]);
say remove_min_element([3, 1, 2, 1]);
say remove_max_element([3, 5, 2, 5]);

# 範囲の並び替えと回転
say sort_range([9, 3, 1, 2, 8], 1, 4);
say rotate_range([1, 2, 3, 4, 5], 1, 4, 1);

# 隣り合う比、符号の変化、範囲内の件数
say adjacent_ratios([2, 6, 3]);
say count_sign_changes([1, 0, -1, 0, 2]);
say count_between([1, 2, 3, 4], 2, 3);

# 0 では割れず、try / rescue で受け止められる
try {
  say adjacent_ratios([0, 1]);
} rescue problem {
  say "0 では割れません";
}
