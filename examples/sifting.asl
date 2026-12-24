# 🔎 正規表現の判定・抽出・マスク・行・平均を試す（Phase 108：正規表現の拡充 7）
add memo = "卵12個、牛乳3本、卵12個、砂糖100g";
say pattern_matches_are_unique(memo, "[0-9]+");
say pattern_all_matches_same("卵12個、牛乳12本", "[0-9]+");
say pattern_longest_matches(memo, "[0-9]+");
say pattern_shortest_matches(memo, "[0-9]+");
say pattern_matches_of_length(memo, "[0-9]+", 2);
say pattern_matches_containing("ab12 cd34 ef12", "[a-z]+[0-9]+", "12");
say pattern_matches_starting_with("ab12 cd34", "[a-z]+[0-9]+", "ab");
say pattern_matches_ending_with("ab12 cd34", "[a-z]+[0-9]+", "34");
say pattern_mask_first(memo, "[0-9]+");
say pattern_mask_last(memo, "[0-9]+", "#");
add lines = join_lines(["卵", "牛乳", "卵焼き"]);
say pattern_remove_lines_without_matching(lines, "卵");
say pattern_line_numbers_matching(lines, "卵");
say pattern_average_match_length(memo, "[0-9]+");
try {
  say pattern_matches_of_length(memo, "[0-9]+", -1);
} rescue {
  say "長さは 0 以上です";
}
