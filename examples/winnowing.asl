# 🔎 正規表現の抽出・変換・集計を試す（Phase 152：正規表現の拡充 11）

add memo = "a1 bb22 ccc333 dddd4444 eeeee55555 ffffff666666";

# 一致の 3 等分
say pattern_first_third_matches(memo, "[a-z]+[0-9]+");
say pattern_middle_third_matches(memo, "[a-z]+[0-9]+");
say pattern_last_third_matches(memo, "[a-z]+[0-9]+");

# 短い・長い一致の取り除きと保持
say pattern_drop_shortest_matches(memo, "[a-z]+[0-9]+", 2);
say pattern_drop_longest_matches(memo, "[a-z]+[0-9]+", 2);
say pattern_keep_shortest_matches(memo, "[a-z]+[0-9]+", 2);
say pattern_keep_longest_matches(memo, "[a-z]+[0-9]+", 2);

# 隣り合う一致の長さの差と、範囲の中だけの降順
say pattern_adjacent_match_length_differences(memo, "[a-z]+[0-9]+");
say pattern_reverse_sort_range_matches(memo, "[a-z]+[0-9]+", 1, 4);

# 境界より長い・短い一致の件数
say pattern_count_matches_longer_than(memo, "[a-z]+[0-9]+", 6);
say pattern_count_matches_shorter_than(memo, "[a-z]+[0-9]+", 6);

# 間の部分の長さの幅と中央値
say pattern_gap_length_range("卵12個、345円です。6個、78円", "[0-9]+");
say pattern_median_gap_length("卵12個、345円です。6個、78円", "[0-9]+");

# 形の違う指定は try / rescue で受け止められる
try {
  say pattern_keep_shortest_matches(memo, "[0-9]+", 99);
} rescue {
  say "個数は一致の個数までです";
}
