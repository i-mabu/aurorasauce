# 📖 キーの検索と改名、値の置き換えと集計
# （Phase 103：辞書の拡充 8）

# 接頭辞・接尾辞・部分一致でキーを探す
say keys_starting_with({"apple": 3, "apricot": 5, "banana": 2}, "ap");
say keys_ending_with({"apple": 3, "apricot": 5, "banana": 2}, "a");
say keys_containing({"apple": 3, "apricot": 5, "banana": 2}, "pri");

# 1 キーの改名と、無いキーへの追加
say rename_key({"apple": 3, "banana": 2}, "banana", "berry");
say put_if_absent({"apple": 3}, "banana", 2);
say put_if_absent({"apple": 3}, "apple", 9);

# 値の置き換えと、型の除外
say replace_dict_value({"apple": 3, "banana": 3, "cherry": 1}, 3, 0);
say drop_type({"apple": 3, "note": "fresh", "banana": 2}, "文字列");

# 値の長さでの並び替え
say sort_dict_by_value_length({"a": "xyz", "b": [1], "c": "de"});
say sort_dict_by_value_length({"a": "xyz", "b": [1], "c": "de"}, "desc");

# キー長の件数と、最長・最短のキー
say key_length_counts({"a": 1, "bb": 2, "ccc": 3, "dd": 4});
say longest_key({"a": 1, "bb": 2, "ccc": 3});
say shortest_key({"a": 1, "bb": 2, "ccc": 3});

# 二乗和と二乗平均平方根
say sum_squares_values({"a": 3, "b": 4});
say root_mean_square_values({"a": 3, "b": 4});

# 無いキーは改名できず、try / rescue で受け止められる
try {
  say rename_key({"apple": 3}, "banana", "berry");
} rescue problem {
  say "ありません";
}
