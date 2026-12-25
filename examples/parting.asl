# 🔢 十九角数・二十角数・冪力数の判定と、分け方
# （Phase 166：整数と割合の拡充 13）
say is_nonadecagonal_number(54);
say is_nonadecagonal_number(55);
say is_icosagonal_number(57);
say is_powerful_number(36);
say is_powerful_number(12);

# 数列の値
say nonadecagonal_number(4);
say icosagonal_number(4);
say nonagonal_pyramidal_number(4);
say hofstadter_q_number(10);
say integer_partition_number(10);

# 比・割合・分数と parts per quintillion の変換
say ratio_to_parts_per_quintillion(0.00000000000000125);
say parts_per_quintillion_to_ratio(1250);
say percent_to_parts_per_quintillion(0.000000000000125);
say parts_per_quintillion_to_percent(1250);
say fraction_to_parts_per_quintillion(1, 800000000000000);

# 範囲外の数列は求められず、
# try / rescue で受け止められる
try {
  say integer_partition_number(10001);
} rescue problem {
  say "大きすぎます";
}
