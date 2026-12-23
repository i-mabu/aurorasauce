# 📖 辞書の拡充 3 のレッスン：食品庫の集計と比較
add stock = {"卵": 2, "牛乳": 1, "小麦粉": 3};
say sum_values(stock);
say average_values(stock);
say min_entry(stock);
say max_entry(stock);
say type_counts({"卵": 2, "メモ": "要確認", "済み": true, "牛乳": 1});
add tomorrow = {"卵": 4, "牛乳": 1, "砂糖": 1};
say common_keys(stock, tomorrow);
say diff_keys(stock, tomorrow);
say changed_keys(stock, tomorrow);
add dish = {"材料": {"卵": 2, "牛乳": 1}, "名前": "パンケーキ"};
say deep_merge(dish, {"材料": {"卵": 3, "砂糖": 1}});
say flatten_dict(dish);
say flatten_dict(dish, "/");
say prefix_keys(stock, "在庫:");
say scale_values(stock, 2);
say stock;
try {
  say average_values({});
} rescue problem {
  say "空の辞書の平均は求められません";
}
