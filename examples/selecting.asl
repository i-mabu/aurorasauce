# 🔎 正規表現で選び取る（Phase 86：正規表現の拡充 5）
# 件数を限った抽出、範囲の抽出・取り除き・置換、出現回数の
# 集計、行の件数と最初・最後の行、グループの範囲の全件を試す。
add memo = "卵12個、牛乳3本、卵2個、砂糖100g";
say pattern_take_matches(memo, "[0-9]+", 2);
say pattern_drop_matches(memo, "[0-9]+", 2);
say pattern_matches_between(memo, "[0-9]+", 2, 3);
say pattern_remove_between(memo, "[0-9]+", 2, 3);
say pattern_replace_between(memo, "[0-9]+", "X", 2, 3);
say pattern_match_frequencies("卵、牛乳、卵、砂糖、牛乳、卵", "卵|牛乳|砂糖");
say pattern_most_common_match("卵、牛乳、卵", "卵|牛乳");
say pattern_least_common_match("卵、牛乳、卵", "卵|牛乳");
add lines = join_lines(["卵", "牛乳", "卵焼き"]);
say pattern_count_lines_matching(lines, "卵");
say pattern_count_lines_without_matching(lines, "卵");
say pattern_first_line_matching(lines, "卵");
say pattern_last_line_matching(lines, "卵");
say pattern_group_spans_all("2026-12-24、2027-01-01", "(?P<year>[0-9]+)-([0-9]+)", "year");
try {
  say pattern_matches_between(memo, "[0-9]+", 3, 2);
} rescue {
  say "終了は開始以上です";
}
