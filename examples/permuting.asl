# 🔢 二十一角数・二十二角数・カプレカ数の判定と、並べ替え
# （Phase 170：整数と割合の拡充 14）
say is_henicosagonal_number(60);
say is_henicosagonal_number(61);
say is_docosagonal_number(63);
say is_kaprekar_number(45);
say is_kaprekar_number(46);

# 数列の値
say henicosagonal_number(4);
say docosagonal_number(4);
say decagonal_pyramidal_number(4);
say derangement_number(5);
say euler_up_down_number(6);

# 比・割合・分数と parts per sextillion の変換
say ratio_to_parts_per_sextillion(0.00000000000000000125);
say parts_per_sextillion_to_ratio(1250);
say percent_to_parts_per_sextillion(0.000000000000000125);
say parts_per_sextillion_to_percent(1250);
say fraction_to_parts_per_sextillion(1, 800000000000000000);

# 範囲外の数列は求められず、
# try / rescue で受け止められる
try {
  say euler_up_down_number(1001);
} rescue problem {
  say "大きすぎます";
}
