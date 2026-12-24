# 🎲 種を固定して、分布と並び替えの結果を再現する
# （Phase 144：乱数の拡充 11）
seed(42);
add members = ["あおい", "かえで", "さくら", "つばき", "ゆず", "わかば"];

# 右へ伸びる分布と、範囲の決まった分布
say random_lindley(1.5);
say random_pert(0, 4, 10);
say random_trapezoidal(0, 2, 8, 10);

# 先頭の数字と、整数の分布
say random_benford();
say random_discrete_weibull(0.7, 1.5);
say random_discrete_laplace(0.4);

# 折り返しと、範囲だけに出る分布
say random_folded_normal(1, 2);
say random_truncated_laplace(0, 1, -2, 3);

# 偶数・奇数位置と、組ごとの並び替え
say random_shuffle_even(members);
say random_shuffle_odd(members);
say random_shuffle_pairs(members);

# 塊同士の並び替えと、勝ち残り
say random_permute_blocks(members, 2);
say random_tournament(members);

# 元のリストは変わらない
say members;

# 範囲の逆転は使えず、
# try / rescue で受け止められる
try {
  say random_pert(10, 4, 0);
} rescue problem {
  say "範囲が逆です";
}
