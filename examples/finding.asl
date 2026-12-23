# 🔎 正規表現で探して整える（Phase 53：正規表現の拡充 2）
# 先頭・末尾と空文字列への一致、位置やグループの取り出し、
# 行の抽出、最後の一致やグループだけの置換、マスクを試す。
add memo = "卵12個、牛乳3本、卵2個";
say pattern_starts_with(memo, "卵");
say pattern_ends_with(memo, "[0-9]+個");
say pattern_matches_empty("[0-9]*");
say pattern_find_from(memo, "[0-9]+", 5);
say pattern_positions(memo, "[0-9]+");
say pattern_spans(memo, "[0-9]+");
add dates = "2026-12-23、2027-01-01";
say pattern_named_groups_all(
  dates, "(?P<year>[0-9]+)-(?P<month>[0-9]+)-(?P<day>[0-9]+)"
);
say pattern_group(dates, "([0-9]+)-([0-9]+)-([0-9]+)", 2);
add lines = join_lines(["卵", "牛乳", "卵焼き"]);
say pattern_lines_matching(lines, "卵");
say pattern_split_keep("卵、牛乳、小麦粉", "、");
say pattern_replace_last("卵、卵、卵", "卵", "たまご");
say pattern_replace_group(
  dates, "([0-9]+)-([0-9]+)-([0-9]+)", 2, "○○"
);
say pattern_mask("電話は090-1234-5678です", "[0-9]");
try {
  say pattern_group(dates, "([0-9]+)", "month");
} rescue {
  say "そのグループはありません";
}
