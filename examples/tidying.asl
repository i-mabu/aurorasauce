# 🧺 末尾からの抽出・繰り返し・集計を試す（Phase 80：リストの拡充 6）

add basket = ["卵", "牛乳", "卵", "小麦粉", "卵"];

# 末尾からの部分リストと、末尾の取り出し・落とし
say suffixes(["卵", "牛乳", "小麦粉"]);
say take_last(basket, 2);
say drop_last(basket, 2);

# 最初にその値が現れる場所で分ける
say take_until_value(basket, "牛乳");
say drop_until_value(basket, "牛乳");

# リスト全体の繰り返しと、範囲の置き換え
say repeat_list(["塩", "胡椒"], 2);
say replace_range(basket, 1, 3, ["豆乳"]);

# 種類数・最頻の値・最も少ない値・割合
say count_distinct(basket);
say mode_value(basket);
say least_common_value(basket);
say value_ratio(basket, "卵");

# 回文の判定と、連続した部分の包含判定
say is_palindrome_list(["卵", "牛乳", "卵"]);
say contains_sublist(basket, ["牛乳", "卵"]);

# 形の違う入力は try / rescue で受け止められる
try {
  say mode_value([]);
} rescue problem {
  say "空のリストでは求められません";
}
