# 🔢 数論・2 進数の桁・割合を試す（Phase 79：整数と割合の拡充 4）

# 過剰数・不足数と、自分を除く約数の合計
say is_abundant_number(12);
say is_deficient_number(12);
say is_deficient_number(8);
say aliquot_sum(12);
say aliquot_sum(28);

# 素因数の個数から決まる -1 / 0 / 1
say mobius_function(30);
say mobius_function(12);
say liouville_function(12);
say liouville_function(30);

# 2 の何乗まで収まるかと、2 進数の桁
say integer_log2(1000);
say bit_count(13);
say bit_length(13);
say trailing_zeros(40);
say one_bit_ratio(13);

# 割合のポイントの差・比への変換・残りの割合
say percent_point_change(20, 25);
say percent_to_ratio(12.5);
say remaining_percent(30, 200);

# 形の違う入力は try / rescue で受け止められる
try {
  say trailing_zeros(0);
} rescue problem {
  say "0 は渡せません";
}
