# 🔢 十七角数・十八角数・合成数の判定と、跳ねる数
# （Phase 162：整数と割合の拡充 12）
say is_heptadecagonal_number(48);
say is_heptadecagonal_number(49);
say is_octadecagonal_number(51);
say is_composite_number(9);
say is_composite_number(7);

# 数列の値
say heptadecagonal_number(4);
say octadecagonal_number(4);
say octagonal_pyramidal_number(4);
say narayana_number(10);
say recaman_number(10);

# 比・割合・分数と ppq の変換
say ratio_to_parts_per_quadrillion(0.000000000000125);
say parts_per_quadrillion_to_ratio(125);
say percent_to_parts_per_quadrillion(0.0000000000125);
say parts_per_quadrillion_to_percent(125);
say fraction_to_parts_per_quadrillion(1, 8000000000000);

# 範囲外の数列は求められず、
# try / rescue で受け止められる
try {
  say recaman_number(10001);
} rescue problem {
  say "大きすぎます";
}
