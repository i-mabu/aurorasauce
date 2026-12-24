# 🎲 種を固定して、分布と並び替えの結果を再現する
# （Phase 133：乱数の拡充 10）
seed(42);
add members = ["あおい", "かえで", "さくら", "つばき", "ゆず"];

# 形の変わる分布と、右へ伸びる分布
say random_exponential_power(1.5, 2);
say random_moyal(10, 2);
say random_asymmetric_laplace(0, 1, 2);

# まとまりで数える分布
say random_hermite(2, 1);
say random_polya_aeppli(2, 0.5);
say random_neyman_type_a(2, 1.5);

# 範囲の決まった抽選
say random_discrete_uniform(1, 6);
say random_truncated_exponential(0.5, 0, 10);

# 先頭・末尾だけの並び替えと回転
say random_shuffle_prefix(members);
say random_shuffle_suffix(members);
say random_rotate_prefix(members);
say random_rotate_suffix(members);

# 前半と後半の交互の混ぜ合わせ
say random_interleave_halves(members);

# 元のリストは変わらない
say members;

# 範囲の逆転は使えず、
# try / rescue で受け止められる
try {
  say random_discrete_uniform(6, 1);
} rescue problem {
  say "範囲が逆です";
}
