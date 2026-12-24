add memo = "卵12個、牛乳3本、卵2個、砂糖100g";
say pattern_has_at_least(memo, "[0-9]+", 4);
say pattern_has_at_most(memo, "[0-9]+", 3);
say pattern_has_exactly(memo, "[0-9]+", 4);
say pattern_sort_matches(memo, "[0-9]+");
say pattern_reverse_matches(memo, "[0-9]+");
say pattern_matches_min_length(memo, "[0-9]+", 2);
say pattern_matches_max_length(memo, "[0-9]+", 2);
say pattern_gaps(memo, "[0-9]+");
say pattern_gap_lengths(memo, "[0-9]+");
say pattern_before_last(memo, "[0-9]+");
say pattern_after_last(memo, "[0-9]+");
say pattern_named_group_all("2026-12-24、2027-01-01", "(?P<year>[0-9]+)-[0-9]+", "year");
add lines = join_lines(["卵", "牛乳", "卵焼き"]);
say pattern_remove_lines_matching(lines, "卵");
try {
  say pattern_named_group_all("2026-12", "(?P<year>[0-9]+)", "month");
} rescue {
  say "その名前のグループはありません";
}
