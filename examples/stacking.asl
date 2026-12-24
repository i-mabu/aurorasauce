# 🔢 十三角数・十四角数・スミス数の判定と、積み重ねた数
# （Phase 145：整数と割合の拡充 10）
say is_tridecagonal_number(36);
say is_tridecagonal_number(37);
say is_tetradecagonal_number(39);
say is_smith_number(22);
say is_smith_number(6);

# 数列の値
say tridecagonal_number(4);
say tetradecagonal_number(4);
say hexagonal_pyramidal_number(4);
say tribonacci_number(10);
say padovan_number(10);

# 比・割合・分数と ppb の変換
say ratio_to_parts_per_billion(0.000000125);
say parts_per_billion_to_ratio(125);
say percent_to_parts_per_billion(0.0000125);
say parts_per_billion_to_percent(125);
say fraction_to_parts_per_billion(1, 8000000);

# 範囲外の数列は求められず、
# try / rescue で受け止められる
try {
  say padovan_number(10001);
} rescue problem {
  say "大きすぎます";
}
