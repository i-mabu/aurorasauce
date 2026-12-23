# 🔎 正規表現で目印を付ける（Phase 64：正規表現の拡充 3）
# 位置や行の判定、グループの情報、一致の前後や n 番目の
# 取り出し、n 番目の置換、最初・最後の取り除き、囲みを試す。
add memo = "卵12個、牛乳3本、卵2個";
say pattern_matches_at(memo, "[0-9]+", 1);
say pattern_matches_at(memo, "[0-9]+", 0);
add lines = join_lines(["卵", "牛乳", "卵焼き"]);
say pattern_any_line_matches(lines, "牛乳");
say pattern_all_lines_match(lines, "卵");
add dates = "2026-12-23、2027-01-01";
say pattern_group_count("(?P<year>[0-9]+)-(?P<month>[0-9]+)");
say pattern_group_names("(?P<year>[0-9]+)-(?P<month>[0-9]+)");
say pattern_before(memo, "[0-9]+");
say pattern_after(memo, "[0-9]+");
say pattern_group_all(dates, "([0-9]+)-([0-9]+)-([0-9]+)", 2);
say pattern_find_nth(memo, "[0-9]+", 2);
say pattern_replace_nth(memo, "[0-9]+", "○", 2);
say pattern_remove_first(memo, "卵");
say pattern_remove_last(memo, "卵");
say pattern_wrap_matches(memo, "[0-9]+", "【", "】");
try {
  say pattern_find_nth(memo, "[0-9]+", 0);
} rescue {
  say "何番目かは 1 以上です";
}
