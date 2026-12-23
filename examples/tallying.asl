# 🔢 整数の判定・変換と割合の計算を試す（Phase 68：整数と割合の拡充 3）
add stock = 10;

# 三角数か、10 番目の三角数
say is_triangular_number(55);
say triangular_number(stock);

# 10 個から 3 個を選ぶ組み合わせと順列
say combinations(stock, 3);
say permutations(stock, 3);

# 互いに素な数の個数、約数の個数と合計、完全数か
say totient(stock);
say divisor_count(12);
say divisor_sum(12);
say is_perfect_number(28);

# 桁の和を繰り返した値、桁の逆転、回文数か
say digital_root(9875);
say reverse_digits(1200);
say is_palindrome_number(1221);

# 分数を割合へ、2 つの値の割合の差
say fraction_to_percent(1, 8);
say percent_difference(100, 80);

# 形の違う入力は try / rescue で受け止められる
try {
  say combinations(3, 5);
} rescue problem {
  say "選ぶ個数が多すぎます";
}
