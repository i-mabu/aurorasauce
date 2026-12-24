# 🔢 九角数・十角数・半素数の判定と、積み重ねた数
# （Phase 123：整数と割合の拡充 8）
say is_nonagonal_number(24);
say is_nonagonal_number(25);
say is_decagonal_number(27);
say is_semiprime_number(6);
say is_semiprime_number(30);

# 数列の値
say nonagonal_number(4);
say decagonal_number(4);
say square_pyramidal_number(4);
say jacobsthal_number(6);
say pell_number(5);

# 比・ベーシスポイント・分数の変換
say ratio_to_basis_points(0.0125);
say basis_points_to_ratio(125);
say basis_points_to_fraction(125);
say fraction_to_per_mille(1, 8);
say fraction_to_basis_points(1, 8);

# 範囲外の数列は求められず、
# try / rescue で受け止められる
try {
  say pell_number(10001);
} rescue problem {
  say "大きすぎます";
}
