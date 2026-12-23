# 🔎 正規表現で拾い集める（Phase 75：正規表現の拡充 4）
# 最長・最短の一致、重複なしの一覧と長さの集計、一致しない
# 行、一致のつなぎ、n 番目の取り除き、位置からの全件と
# 件数、グループの範囲と有無を試す。
add memo = "卵12個、牛乳3本、卵2個、砂糖100g";
say pattern_longest_match(memo, "[0-9]+");
say pattern_shortest_match(memo, "[0-9]+");
say pattern_unique_matches("卵、牛乳、卵", "卵|牛乳");
say pattern_match_lengths(memo, "[0-9]+");
say pattern_total_match_length(memo, "[0-9]+");
say pattern_match_ratio("卵12個", "[0-9]+");
add lines = join_lines(["卵", "牛乳", "卵焼き"]);
say pattern_lines_without_matching(lines, "卵");
say pattern_join_matches(memo, "[0-9]+", "-");
say pattern_remove_nth(memo, "卵", 2);
say pattern_find_all_from(memo, "[0-9]+", 6);
say pattern_count_from(memo, "[0-9]+", 6);
say pattern_group_span("2026-12-24", "(?P<year>[0-9]+)-([0-9]+)", "year");
say pattern_has_group("(?P<year>[0-9]+)-([0-9]+)", "month");
try {
  say pattern_remove_nth(memo, "卵", 0);
} rescue {
  say "何番目かは 1 以上です";
}
