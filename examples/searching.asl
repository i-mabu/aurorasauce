# 正規表現の拡充で、一致の数や位置、グループをまとめて取り出す
add label = "卵12個、牛乳3本、卵2個";
say pattern_count(label, "卵");
say pattern_find_last(label, "[0-9]+個");
say pattern_position(label, "牛乳");
say pattern_last_position(label, "卵");
say pattern_groups_all("2026-12-23、2027-01-01", "([0-9]+)-([0-9]+)-([0-9]+)");
say pattern_named_groups("2026-12-23", "(?P<year>[0-9]+)-(?P<month>[0-9]+)-(?P<day>[0-9]+)");

# 置換の回数を限ったり、一致を取り除いたりする
say pattern_replace_first(label, "卵", "たまご");
say pattern_replace_times(label, "[0-9]+", "○", 2);
say pattern_remove(label, "[0-9]+");
say pattern_split_limit("卵、牛乳、小麦粉、砂糖", "、", 3);

# 記号を文字そのものとして探したり、パターンを検証したりする
say pattern_escape("1+1=2?");
say pattern_matches("1+1=2?", pattern_escape("1+1"));
say is_valid_pattern("[0-9]+");
say is_valid_pattern("(a+)+");

# 回数の書き間違いはエラーになり、try / rescue で受け止められる
try {
  say pattern_replace_times(label, "卵", "たまご", -1);
} rescue problem {
  say "回数は0以上です";
}
