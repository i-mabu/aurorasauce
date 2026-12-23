# 数値の拡充2のレッスン：分量の調整
add eggs = 7;
say divide_trunc(eggs, 2);
say sign(-3);
say clamp(12, 0, 10);
say between(8, 0, 10);
say lerp(100, 200, 0.25);
say inverse_lerp(100, 200, 150);
say map_range(15, 10, 20, 0, 100);
say gcd(12, 18);
say lcm(4, 6);
say is_even(eggs);
say is_odd(eggs);
say round_to(1.005, 2);
say round_to(1234, -2);
try {
  say clamp(5, 10, 0);
} rescue {
  say "範囲の書き方が違います";
}
