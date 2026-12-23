# リストの拡充2のレッスン：材料の並び替え
add ingredients = ["卵", "牛乳", "小麦粉", "卵"];
say range_list(1, 5);
say range_list(10, 0, -3);
say rotate(ingredients, 1);
say insert_at(ingredients, 1, "砂糖");
say remove_at(ingredients, 0);
say replace_at(ingredients, 1, "豆乳");
say swap_at(ingredients, 0, 2);
say remove_value(ingredients, "卵");
say replace_value(ingredients, "卵", "うずらの卵");
say count_value(ingredients, "卵");
say last_index_of(ingredients, "卵");
say slice_list(ingredients, 1, 3);
say repeat_value("塩", 3);
say ingredients;
try {
  say remove_value(ingredients, "バター");
} rescue {
  say "その材料はありません";
}
