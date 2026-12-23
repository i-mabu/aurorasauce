# 数値の拡充3のレッスン：数え上げと割合
add eggs = 12;
say factorial(5);
say is_prime(97);
say divisors(eggs);
say prime_factors(60);
say digit_sum(407);
say digit_count(407);
say is_multiple_of(eggs, 4);
say is_coprime(8, 15);
say percent_of(200, 50);
say percent_change(80, 100);
say increase_by_percent(1000, 10);
say decrease_by_percent(1000, 10);
try {
  say percent_of(0, 50);
} rescue {
  say "全体に 0 は渡せません";
}
