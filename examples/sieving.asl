# 🔎 正規表現の抽出・変換・集計を試す（Phase 141：正規表現の拡充 10）

add memo = "a1 bb22 ccc333 dddd4444 eeeee55555";

# 前半・後半・偶数位置・奇数位置・長さより長い／短い一致の抽出
say pattern_first_half_matches(memo, "[a-z]+[0-9]+");
say pattern_second_half_matches(memo, "[a-z]+[0-9]+");
say pattern_even_index_matches(memo, "[a-z]+[0-9]+");
say pattern_odd_index_matches(memo, "[a-z]+[0-9]+");
say pattern_matches_longer_than(memo, "[a-z]+[0-9]+", 6);
say pattern_matches_shorter_than(memo, "[a-z]+[0-9]+", 6);

# 一致ごとの大文字化・小文字化と長さの降順の並び替え
say pattern_upper_each_match("Egg 12 Milk 3", "[a-z]+");
say pattern_lower_each_match("Egg 12 Milk 3", "[A-Z][a-z]+");
say pattern_sort_matches_by_length_desc(memo, "[a-z]+[0-9]+");

# 長さの幅と、間の部分の長さの最大・最小・平均
say pattern_match_length_range(memo, "[a-z]+[0-9]+");
say pattern_longest_gap_length("卵12個、345円です。6個", "[0-9]+");
say pattern_shortest_gap_length("卵12個、345円です。6個", "[0-9]+");
say pattern_average_gap_length("卵12個、345円です。6個", "[0-9]+");

# 形の違う指定は try / rescue で受け止められる
try {
  say pattern_matches_longer_than(memo, "[0-9]+", -1);
} rescue {
  say "長さは 0 以上です";
}
