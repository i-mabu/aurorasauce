# 📖 しきい値以上・以下のキーと中央・間隔ごとの組
# （Phase 125：辞書の拡充 10）
say keys_at_least_value({"卵": 2, "牛乳": 5, "小麦粉": 3}, 3);
say keys_at_most_value({"卵": 2, "牛乳": 5, "小麦粉": 3}, 3);
say center_entries({"卵": 2, "牛乳": 5, "小麦粉": 3});
say center_entries({"卵": 2, "牛乳": 5, "小麦粉": 3, "砂糖": 1});
say every_nth_entry({"a": 1, "b": 2, "c": 3, "d": 4}, 2);

# 📖 範囲の逆順と文字列値の囲み
say reverse_range_entries({"a": 1, "b": 2, "c": 3, "d": 4}, 1, 3);
say wrap_values({"卵": "2個", "牛乳": "1本"}, "【", "】");

# 📖 符号・絶対値・逆数への変換
say negate_values({"a": 2, "b": -3, "c": 0});
say absolute_values({"a": 2, "b": -3, "c": 0});
say reciprocal_values({"a": 2, "b": 4});

# 📖 正・負・0 の件数と値の長さの平均
say count_positive_values({"a": 2, "b": -3, "c": 0});
say count_negative_values({"a": 2, "b": -3, "c": 0});
say count_zero_values({"a": 2, "b": -3, "c": 0});
say average_value_length({"a": "xy", "b": [1, 2, 3]});

# 📖 0 の逆数は求められず、
# try / rescue で受け止められる
try {
  say reciprocal_values({"a": 0});
} rescue problem {
  say "0 の逆数は求められません";
}
