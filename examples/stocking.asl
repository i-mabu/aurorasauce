# 📖 辞書の変換・抽出・集計を試す（Phase 70：辞書の拡充 5）
add stock = {"材料_卵": 12, "材料_牛乳": 4, "材料_小麦粉": 9, "砂糖": 4};

# 並びの逆転と先頭からの抽出（元の辞書は変わらない）
say reverse_dict(stock);
say take_entries(stock, 2);
say drop_entries(stock, 3);
say stock;

# キーの接頭辞・接尾辞での絞り込みと接尾辞外し
say filter_key_prefix(stock, "材料_");
say filter_key_suffix(stock, "粉");
say strip_key_suffix({"卵個": 12, "牛乳個": 4, "砂糖": 4}, "個");

# 値ごとのキー集め
say keys_by_value({"朝": "卵", "昼": "牛乳", "夜": "卵"});

# 数値辞書の加減と割合化
say add_dicts({"卵": 12, "牛乳": 4}, {"卵": 3, "砂糖": 1});
say subtract_dicts({"卵": 12, "牛乳": 4}, {"卵": 3, "砂糖": 1});
say normalize_values({"卵": 3, "牛乳": 1});

# 値の集計
say range_values(stock);
say variance_values({"卵": 2, "牛乳": 4, "小麦粉": 6});
say stddev_values({"卵": 2, "牛乳": 4, "小麦粉": 6});

# 形の違う入力は try / rescue で受け止められる
try {
  say normalize_values({"卵": 0, "牛乳": 0});
} rescue problem {
  say "合計が 0 の辞書は割合に直せません";
}
