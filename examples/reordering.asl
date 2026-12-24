# 📖 型・値による検索と並びの変更を試す（Phase 92：辞書の拡充 7）

add stock = {"卵": 12, "牛乳": 4, "砂糖": 4, "名前": "朝"};

# 型の合うキー、値の合う最初・最後の組と件数、重複の判定
say keys_with_type(stock, "数値");
say entry_with_value(stock, 4);
say last_entry_with_value(stock, 4);
say entry_with_value(stock, 9);
say count_entries_with_value(stock, 4);
say has_duplicate_values(stock);

# 値の入れ替え、組の移動と回転、キー長での並び替え
say swap_keys(stock, "卵", "牛乳");
say move_key(stock, "名前", 0);
say rotate_entries(stock, 1);
say sort_dict_by_key_length({"aaa": 1, "b": 2, "cc": 3}, "desc");

# 数値辞書の除算、値の範囲での絞り込み、幾何平均と調和平均
say divide_dicts({"卵": 12, "牛乳": 4}, {"卵": 3, "砂糖": 2});
say filter_value_range({"卵": 12, "牛乳": 4, "砂糖": 7}, 5, 12);
say geometric_mean_values({"a": 2, "b": 8});
say harmonic_mean_values({"a": 2, "b": 8});

# 元の辞書は変わらない
say stock;

# 形の違う入力は try / rescue で受け止められる
try {
  say divide_dicts({"卵": 1}, {"卵": 0});
} rescue problem {
  say "0 では割れません";
}
