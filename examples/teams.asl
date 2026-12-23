# 🎲 チーム分けと分布を試す（Phase 56：乱数の拡充 3）
seed(42);
add members = ["あお", "そら", "うみ", "かぜ", "ほし"];

# 重み付きの複数抽選と、重複なしの抽出
say weighted_choices(members, [1, 2, 3, 2, 1], 4);
say weighted_sample(members, [1, 2, 3, 2, 1], 2);

# グループ分け、元の位置に残らない並び替え、位置の順列
say random_partition(members, 2);
say random_derangement(members);
say random_order(5);

# 対数正規・ベータ・ガンマ・ワイブル・コーシー・ラプラス・
# 負の二項・超幾何の分布
say random_lognormal(0, 1);
say random_beta(2, 5);
say random_gamma(2, 3);
say random_weibull(1.5, 2);
say random_cauchy(0, 1);
say random_laplace(0, 1);
say random_negative_binomial(3, 0.5);
say random_hypergeometric(20, 5, 4);

# 元のリストは変わらない
say members;

# 形の違う入力は try / rescue で受け止められる
try {
  say weighted_sample(members, [1, 0, 0, 0, 0], 2);
} rescue problem {
  say "重みのある候補が足りません";
}
