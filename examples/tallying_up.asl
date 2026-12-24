# 🔢 十一角数・十二角数・実用数の判定と、積み重ねた数
# （Phase 134：整数と割合の拡充 9）
say is_hendecagonal_number(30);
say is_hendecagonal_number(31);
say is_dodecagonal_number(33);
say is_practical_number(12);
say is_practical_number(10);

# 数列の値
say hendecagonal_number(4);
say dodecagonal_number(4);
say pentagonal_pyramidal_number(4);
say jacobsthal_lucas_number(6);
say pell_lucas_number(5);

# 比・割合・分数と ppm の変換
say ratio_to_parts_per_million(0.000125);
say parts_per_million_to_ratio(125);
say percent_to_parts_per_million(0.0125);
say parts_per_million_to_percent(125);
say fraction_to_parts_per_million(1, 8000);

# 範囲外の数列は求められず、
# try / rescue で受け止められる
try {
  say pell_lucas_number(10001);
} rescue problem {
  say "大きすぎます";
}
