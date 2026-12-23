# 集計（グループ化・数え上げ）のレッスン：材料の数え上げ
add basket = ["卵", "牛乳", "卵", "小麦粉", "卵", "牛乳"];
say tally(basket);
add stock = [
  {"名前": "卵", "置き場": "冷蔵庫"},
  {"名前": "牛乳", "置き場": "冷蔵庫"},
  {"名前": "小麦粉", "置き場": "棚"},
  {"名前": "砂糖", "置き場": "棚"}
];
say count_by(stock, "置き場");
add groups = group_by(stock, "置き場");
say groups;
say groups[0]["items"][0]["名前"];
say basket;
