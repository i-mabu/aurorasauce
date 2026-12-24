# 📖 範囲・位置・大きさでの抽出
# （Phase 114：辞書の拡充 9）
say slice_entries({"egg": 3, "milk": 2, "sugar": 1}, 1, 3);
say split_entries({"egg": 3, "milk": 2, "sugar": 1}, 1);
say chunk_entries({"egg": 3, "milk": 2, "sugar": 1}, 2);

# しきい値でのキー検索
say keys_above_value({"egg": 3, "milk": 5, "sugar": 1}, 2);
say keys_below_value({"egg": 3, "milk": 5, "sugar": 1}, 2);

# 空の値の取り除きと不足キーの補充
say remove_empty_values({"egg": 3, "milk": "", "sugar": []});
say fill_missing_keys({"egg": 3}, ["milk", "egg", "sugar"], 0);

# 型ごとのキー集めと数値への加算
say group_keys_by_type({"egg": 3, "name": "stock", "fresh": true});
say increment_values({"egg": 3, "milk": 2}, 10);

# 値の長さの集計
say value_length_counts({"egg": "abc", "milk": [1, 2], "sugar": "x"});
say total_value_length({"egg": "abc", "milk": [1, 2]});
say longest_value_key({"egg": "abc", "milk": [1, 2]});
say shortest_value_key({"egg": "abc", "milk": [1, 2]});

# 範囲外の位置は求められず、
# try / rescue で受け止められる
try {
  say slice_entries({"egg": 3}, 0, 2);
} rescue problem {
  say "位置が範囲外です";
}
