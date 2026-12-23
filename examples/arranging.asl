# リストの拡充3のレッスン：変換・分割・結合
add prices = ["100", "250", "80"];
say map_list(prices, "number");
say filter_list_type([1, "卵", 2.5, true], "数値");
say partition_value([1, 2, 1, 3], 1);
say split_at(["a", "b", "c", "d"], 2);
say windows([1, 2, 3, 4], 3);
say concat_lists([1, 2], [3], [4, 5]);
say interleave(["a", "b"], [1, 2, 3]);
say transpose([[1, 2, 3], [4, 5, 6]]);
say unzip_lists([["a", 1], ["b", 2]]);
say enumerate_list(["卵", "牛乳"]);
say cumulative_sum([10, 20, 30]);
say differences([10, 25, 20]);
try {
  say split_at([1, 2], 3);
} rescue {
  say "位置が範囲外です";
}
