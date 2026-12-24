# 🔢 数列・判定・割合と分数を試す（Phase 90：整数と割合の拡充 5）

# フィボナッチ数・ハーシャッド数・アームストロング数・平方因子
say is_fibonacci_number(13);
say is_fibonacci_number(14);
say is_harshad_number(18);
say is_armstrong_number(153);
say is_squarefree(30);
say is_squarefree(12);

# 数列の値（フィボナッチ数・カタラン数・二重階乗・素数の積・分割数）
say fibonacci_number(10);
say catalan_number(5);
say double_factorial(9);
say primorial(7);
say partition_count(5);

# 比から割合へ、割合の割合、分数の和と積
say ratio_to_percent(0.125);
say percent_of_percent(50, 20);
say add_fractions(1, 3, 1, 6);
say multiply_fractions(2, 3, 3, 4);

# 形の違う入力は try / rescue で受け止められる
try {
  say add_fractions(1, 0, 1, 2);
} rescue problem {
  say "分母に 0 は渡せません";
}
