# 📖 辞書の拡充 2 のレッスン：在庫表の整理
add stock = {"卵": "2", "牛乳": "1", "小麦粉": "3", "メモ": " 要確認 "};
add counts = map_values(pick(stock, ["卵", "牛乳", "小麦粉"]), "number");
say counts;
say filter_type(stock, "文字列");
say keep_value(counts, 2);
say drop_value(counts, 2);
add labels = {"卵": "egg", "牛乳": "milk"};
say invert_dict(labels);
say rename_keys(counts, {"卵": "たまご"});
say fill_defaults(counts, {"卵": 0, "砂糖": 1});
add dish = {"材料": {"卵": 2, "牛乳": 1}};
say get_path(dish, ["材料", "卵"]);
say get_path_or(dish, ["材料", "砂糖"], 0);
say has_value(counts, 3);
say keys_with_value(counts, 2);
say zip_dict(["卵", "牛乳"], [2, 1]);
say sort_dict_by_key(counts);
say sort_dict_by_value(counts, "desc");
say stock;
try {
  say invert_dict({"卵": "egg", "うずらの卵": "egg"});
} rescue problem {
  say "反転できません";
}
