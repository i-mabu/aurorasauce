# 📖 前半・後半と偶数・奇数位置の組
# （Phase 136：辞書の拡充 11）
say first_half_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5});
say second_half_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5});
say even_index_entries({"a": 10, "b": 20, "c": 30, "d": 40});
say odd_index_entries({"a": 10, "b": 20, "c": 30, "d": 40});

# 最小・最大の組の取り除き
say remove_min_entry({"a": 3, "b": 1, "c": 2, "d": 1});
say remove_max_entry({"a": 3, "b": 5, "c": 2, "d": 5});

# 範囲の並び替えと回転
say sort_range_entries({"a": 9, "b": 3, "c": 1, "d": 2, "e": 8}, 1, 4);
say rotate_range_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5}, 1, 4, 1);

# 範囲内の値のキーと件数
say keys_between_values({"a": 1, "b": 2, "c": 3, "d": 4}, 2, 3);
say count_values_between({"a": 1, "b": 2, "c": 3, "d": 4}, 2, 3);

# 値の 2 乗・平方根・符号への変換
say square_values({"a": 3, "b": -2});
say sqrt_values({"a": 9, "b": 2});
say sign_values({"a": 5, "b": 0, "c": -3});

# 負の数の平方根は求められず、try / rescue で受け止められる
try {
  say sqrt_values({"a": -1});
} rescue problem {
  say "負の数の平方根は求められません";
}
