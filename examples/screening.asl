# 🔎 正規表現の判定・抽出・集計・マスク・囲みを試す（Phase 119：正規表現の拡充 8）
add memo = "卵12個、牛乳3本、卵12個、砂糖100g";
say pattern_has_empty_match("卵", "[0-9]*");
say pattern_has_nonempty_match(memo, "[0-9]+");
say pattern_matches_not_containing("ab12 cd34 ef12", "[a-z]+[0-9]+", "12");
say pattern_matches_not_starting_with("ab12 cd34", "[a-z]+[0-9]+", "ab");
say pattern_matches_not_ending_with("ab12 cd34", "[a-z]+[0-9]+", "34");
say pattern_count_unique_matches(memo, "[0-9]+");
say pattern_median_match_length(memo, "[0-9]+");
say pattern_first_match_length(memo, "[0-9]+");
say pattern_last_match_length(memo, "[0-9]+");
add lines = join_lines(["卵", "牛乳", "卵焼き"]);
say pattern_line_numbers_without_matching(lines, "卵");
say pattern_mask_nth(memo, "[0-9]+", 2, "#");
say pattern_wrap_first_match(memo, "[0-9]+", "[", "]");
say pattern_wrap_last_match(memo, "[0-9]+", "[", "]");
try {
  say pattern_mask_nth(memo, "[0-9]+", 0);
} rescue {
  say "何番目かは 1 以上です";
}
