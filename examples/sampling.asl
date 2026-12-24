# 🎲 種を固定して、分布と抽出の結果を再現する
# （Phase 122：乱数の拡充 9）
seed(42);
add members = ["あおい", "かえで", "さくら", "つばき", "ゆず"];

# 距離・寿命・範囲の決まった分布
say random_chi(3);
say random_log_logistic(2, 3);
say random_birnbaum_saunders(0.5, 2);
say random_raised_cosine(10, 2);
say random_continuous_bernoulli(0.75);

# 一様な乱数の合計と平均、成功した回数
say random_irwin_hall(3);
say random_bates(9);
say random_poisson_binomial([0.1, 0.5, 0.9]);

# 連続した部分の取り出しと取り除き
say random_segment(members);
say random_drop_segment(members);

# 間隔ごとの取り出し
say random_stride(members);

# 先頭・末尾だけの逆順
say random_reverse_prefix(members);
say random_reverse_suffix(members);

# 元のリストは変わらない
say members;

# 空の確率のリストは使えず、
# try / rescue で受け止められる
try {
  say random_poisson_binomial([]);
} rescue problem {
  say "確率がありません";
}
