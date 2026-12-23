# 辞書を結合したり、必要なキーだけに絞ったりできる
add pantry = {"卵": 2, "牛乳": 1, "小麦粉": 3};
add extras = {"牛乳": 2, "砂糖": 1};
add merged = merge_dicts(pantry, extras);
say merged;
say pantry;
say pick(merged, ["砂糖", "卵"]);
say omit(merged, ["牛乳"]);
say get_or(merged, "塩", 0);
say entries(pick(merged, ["卵", "砂糖"]));
say from_entries(entries(merged)) == merged;

# リストは先頭・末尾や切り取りで分けられる
add menu = ["卵", "牛乳", "小麦粉", "砂糖", "塩"];
say first(menu);
say last(menu);
say take(menu, 2);
say drop(menu, 3);
say chunk(menu, 2);
say menu;

# 入れ子のリストを平らにし、2 つのリストを対応付ける
say flatten([["卵", "牛乳"], ["小麦粉"], []]);
say zip_lists(["卵", "牛乳"], [2, 1]);

# 辞書のリストからは、同じキーの値を集められる
add stock = [
  {"名前": "卵", "個数": 2},
  {"名前": "牛乳", "個数": 1},
  {"名前": "小麦粉", "個数": 3}
];
say pluck(stock, "名前");
say sum(pluck(stock, "個数"));

# 無いキーの絞り込みは、try / rescue で受け止められる
try {
  say pick(pantry, ["塩"]);
} rescue problem {
  say "塩はまだありません";
}
