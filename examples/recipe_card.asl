# 🧾 レシピカードを JSON で保存する（Phase 13：JSON の読み書き）
# 辞書を to_json で文字列にしてファイルへ残し、読み戻して使う。
add card = {"名前": "オーロラソース", "卵": 2, "材料": ["牛乳", "小麦粉"]};
write_file("recipe_card.json", to_json(card));
say read_file("recipe_card.json");
add loaded = parse_json(read_file("recipe_card.json"));
say loaded["名前"];
say loaded["材料"][0];
say loaded == card;
try {
  say parse_json("{卵}");
} rescue {
  say "その JSON は読めません";
}
