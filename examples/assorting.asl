# 📖 4 等分の組と境界以上・以下の件数
# （Phase 158：辞書の拡充 13）
say first_quarter_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7, "h": 8, "i": 9});
say second_quarter_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7, "h": 8, "i": 9});
say third_quarter_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7, "h": 8, "i": 9});
say fourth_quarter_entries({"a": 1, "b": 2, "c": 3, "d": 4, "e": 5, "f": 6, "g": 7, "h": 8, "i": 9});
say count_values_at_least({"a": 1, "b": 2, "c": 3, "d": 4}, 2);
say count_values_at_most({"a": 1, "b": 2, "c": 3, "d": 4}, 3);

# 境界より上・下の組と値
say entries_above_values({"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 2);
say entries_below_values({"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 4);
say values_above_values({"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 2);
say values_below_values({"a": 5, "b": 1, "c": 3, "d": 2, "e": 4}, 4);

# 隣り合う値の大きい方・小さい方と平均
say adjacent_value_maxima({"a": 2, "b": 6, "c": 3, "d": 3});
say adjacent_value_minima({"a": 2, "b": 6, "c": 3, "d": 3});
say adjacent_value_averages({"a": 2, "b": 6, "c": 3, "d": 3});

# 境界の種類が値と違う場合はエラーになり、
# try / rescue で受け止められる
try {
  say count_values_at_least({"a": 1, "b": 2}, "a");
} rescue problem {
  say "境界の種類が違います";
}
