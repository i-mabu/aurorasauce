# 📖 末尾からの抽出・値の変換・集計を試す（Phase 81：辞書の拡充 6）

add stock = {"材料_卵": 12, "材料_牛乳": 4, "砂糖": 4, "塩": 1};

# 末尾の取り出し・落としと、先頭・末尾・位置の組
say take_last_entries(stock, 2);
say drop_last_entries(stock, 2);
say first_entry(stock);
say last_entry(stock);
say entry_at(stock, 1);

# キーの部分一致と、キー一覧からの辞書の作成
say filter_key_contains(stock, "材料_");
say dict_from_keys(["卵", "牛乳"], 0);

# 数値辞書の乗算と、範囲への収め・丸め
say multiply_dicts(stock, {"材料_卵": 2, "塩": 3, "胡椒": 5});
say clamp_values({"卵": 12, "牛乳": 4}, 5, 10);
say round_values({"卵": 1.005, "牛乳": 2.5}, 2);

# 累積・順位と、重複を除いた値
say cumulative_values(stock);
say rank_values(stock);
say distinct_values(stock);

# 形の違う入力は try / rescue で受け止められる
try {
  say first_entry({});
} rescue problem {
  say "空の辞書では求められません";
}
