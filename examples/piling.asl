# 🔢 十五角数・十六角数・ハッピー数の判定と、積み重ねた数
# （Phase 156：整数と割合の拡充 11）
say is_pentadecagonal_number(42);
say is_pentadecagonal_number(43);
say is_hexadecagonal_number(45);
say is_happy_number(19);
say is_happy_number(4);

# 数列の値
say pentadecagonal_number(4);
say hexadecagonal_number(4);
say heptagonal_pyramidal_number(4);
say perrin_number(10);
say motzkin_number(10);

# 比・割合・分数と ppt の変換
say ratio_to_parts_per_trillion(0.000000000125);
say parts_per_trillion_to_ratio(125);
say percent_to_parts_per_trillion(0.0000000125);
say parts_per_trillion_to_percent(125);
say fraction_to_parts_per_trillion(1, 8000000000);

# 範囲外の数列は求められず、
# try / rescue で受け止められる
try {
  say motzkin_number(10001);
} rescue problem {
  say "大きすぎます";
}
