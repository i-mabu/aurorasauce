# 🔢 七角数・八角数・楔数の判定と、切ったときの分け数
# （Phase 112：整数と割合の拡充 7）
say is_heptagonal_number(18);
say is_heptagonal_number(19);
say is_octagonal_number(21);
say is_sphenic_number(30);
say is_sphenic_number(60);

# 数列の値
say heptagonal_number(4);
say octagonal_number(4);
say tetrahedral_number(4);
say lazy_caterer_number(4);
say cake_number(4);

# 割合・ベーシスポイント・パーミルの変換
say percent_to_basis_points(1.25);
say basis_points_to_percent(125);
say ratio_to_per_mille(0.125);
say per_mille_to_ratio(125);
say per_mille_to_fraction(125);

# 範囲外の数列は求められず、
# try / rescue で受け止められる
try {
  say cake_number(1000001);
} rescue problem {
  say "大きすぎます";
}
