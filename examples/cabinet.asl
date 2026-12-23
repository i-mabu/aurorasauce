# 📖 辞書の変換・集計・検索を試す（Phase 59：辞書の拡充 4）
add stock = {"卵": 12, "牛乳": 4, "小麦粉": 9, "砂糖": 4};

# キーの変換と接尾辞・接頭辞の付け外し
say map_keys({"Egg": 12, "Milk": 4}, "lower");
say suffix_keys(stock, "個");
say strip_key_prefix({"材料_卵": 12, "牛乳": 4}, "材料_");

# 平ら化したキーを入れ子に戻す
say unflatten_dict({"材料.卵": 12, "材料.牛乳": 4, "名前": "ケーキ"});

# 値の集計
say value_counts({"朝": "卵", "昼": "牛乳", "夜": "卵"});
say median_values(stock);
say product_values({"卵": 3, "牛乳": 4});

# 上位・下位の組
say top_entries(stock, 2);
say bottom_entries(stock, 2);

# 入れ子のパス操作（元の辞書は変わらない）
add cake = {"材料": {"卵": 2}};
say has_path(cake, ["材料", "卵"]);
say set_path(cake, ["材料", "牛乳"], 1);
say remove_path(cake, ["材料", "卵"]);
say cake;

# 辞書同士の差分
say dict_diff({"卵": 2, "牛乳": 1}, {"牛乳": 3, "砂糖": 1});

# 形の違う入力は try / rescue で受け止められる
try {
  say map_keys({"Egg": 1, "egg": 2}, "lower");
} rescue problem {
  say "変換後のキーが重なっています";
}
