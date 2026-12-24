# 🔎 正規表現の抽出・変換・集計を試す（Phase 130：正規表現の拡充 9）

add memo = "a1 bb22 ccc333 dddd4444";

# 中央・n 個おき・長さの範囲・後ろからの抽出
say pattern_center_matches(memo, "[a-z]+[0-9]+");
say pattern_every_nth_match(memo, "[a-z]+[0-9]+", 2);
say pattern_matches_length_between(memo, "[a-z]+[0-9]+", 4, 6);
say pattern_nth_from_end_match(memo, "[a-z]+[0-9]+", 2);

# 一致ごとの反転と長さ順の並び替え
say pattern_reverse_each_match("abc 123 de", "[a-z]+");
say pattern_sort_matches_by_length(memo, "[a-z]+[0-9]+");

# n 番目の囲みと範囲のマスク
say pattern_wrap_nth_match(memo, "[0-9]+", 2, "[", "]");
say pattern_mask_between(memo, "[0-9]+", 2, 3);

# 空・空でない一致の件数、長さの最大・最小、間の部分の合計
say pattern_count_empty_matches("卵", "[0-9]*");
say pattern_count_nonempty_matches(memo, "[0-9]+");
say pattern_max_match_length(memo, "[a-z]+[0-9]+");
say pattern_min_match_length(memo, "[a-z]+[0-9]+");
say pattern_total_gap_length(memo, "[a-z]+[0-9]+");

# 形の違う指定は try / rescue で受け止められる
try {
  say pattern_every_nth_match(memo, "[0-9]+", 0);
} rescue {
  say "間隔は 1 以上です";
}
