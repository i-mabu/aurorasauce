# 📈 味見の点数の分布を見る（Phase 44：統計の拡充 2）
add scores = [8, 6, 9, 6, 7, 10, 6, 8];
add temperatures = [20, 18, 22, 19, 21, 24, 18, 20];
say scores;

# 範囲と四分位範囲、絶対偏差と変動係数
say value_range(scores);
say interquartile_range(scores);
say mean_absolute_deviation(scores);
say median_absolute_deviation(scores);
say coefficient_of_variation(scores);

# 幾何平均・調和平均・二乗平均と、刈り込み平均
say geometric_mean([2, 8]);
say harmonic_mean([2, 2, 4, 4]);
say root_mean_square([3, 4]);
say trimmed_mean([1, 2, 3, 4, 100], 20);

# 十分位数と、2 つのリストの関係
say deciles([0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]);
say covariance(scores, temperatures);
say sample_covariance(scores, temperatures);
say correlation(scores, temperatures);

# 元のリストは並び替わらない
say scores;

# 一定の値だけでは相関は求められず、try / rescue で受け止められる
try {
  say correlation([5, 5, 5], [1, 2, 3]);
} rescue problem {
  say "相関は求められません";
}
