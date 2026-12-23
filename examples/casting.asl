# 🎲 くじ引きと分布を試す（Phase 78：乱数の拡充 5）
seed(42);
add members = ["あお", "そら", "うみ", "かぜ", "ほし"];

# 各要素を残すかどうか決める、前後へ切り分ける
say random_subset(members);
say random_subset(members, 0.25);
say random_cut(members);

# 隣り合う 1 組の入れ替えと、連続した部分の逆順
say random_adjacent_swap(members);
say random_reverse_segment(members);

# 成功・失敗と、-1 / 1 の符号
say random_bernoulli(0.7);
say random_rademacher();

# ベータプライム・バー・フレシェ・ゴンペルツ・べき・
# フォン・ミーゼス・逆ガウス分布
say random_beta_prime(2, 3);
say random_burr(2, 3);
say random_frechet(2, 1);
say random_gompertz(0.5, 1);
say random_power(2);
say random_von_mises(0, 2);
say random_inverse_gaussian(2, 3);

# 元のリストは変わらない
say members;

# 形の違う入力は try / rescue で受け止められる
try {
  say random_power(0);
} rescue problem {
  say "形は正の数値が必要です";
}
