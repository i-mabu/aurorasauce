# 🔢 整数の性質と進数、割合を試す（Phase 57：整数と割合の拡充 2）
add stock = 144;

# 平方数・立方数か、平方根の切り捨て
say is_perfect_square(stock);
say is_perfect_cube(27);
say integer_sqrt(150);

# 次・前の素数と、100 以下の素数の個数
say next_prime(100);
say prev_prime(100);
say prime_count(100);

# 進数の変換と、桁のリストとの往復
say to_base(255, 16);
say from_base("ff", 16);
say digits_of(2026);
say from_digits([2, 0, 2, 6]);

# 分数の約分と、割合から分数への変換
say simplify_fraction(18, 24);
say percent_to_fraction(12.5);

# 毎年 5% ずつ 2 回増えたあとの値
say compound_percent(10000, 5, 2);

# 形の違う入力は try / rescue で受け止められる
try {
  say from_base("2", 2);
} rescue problem {
  say "2 進数では使えない文字です";
}
