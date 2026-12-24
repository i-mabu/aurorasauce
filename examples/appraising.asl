# 📈 べき平均と分布の比較（Phase 110：統計の拡充 8）
add scores = [3, 6, 8, 7, 9, 8, 10, 20];
say power_mean(scores, 2);
say contraharmonic_mean(scores);
say interquartile_mean(scores);
say olympic_mean(scores);

# 八分位数と中央 80% の幅、百分位数の歪みと尖り
say octiles(scores);
say interdecile_range(scores);
say kelly_skewness(scores);
say moors_kurtosis(scores);

# 累積割合とローレンツ曲線
say cumulative_frequencies([8, 6, 8, 10]);
say lorenz_curve([30, 0, 10]);

# 2 つの集まりの分布の距離と大小の割合
say kolmogorov_smirnov_statistic([1, 2, 3], [2, 3, 4]);
say wasserstein_distance([1, 2, 3], [2, 3, 4]);
say common_language_effect_size([3, 4], [1, 2]);

# 要素が足りない平均は受け止められる
try {
  say olympic_mean([1, 2]);
} rescue {
  say "足りません";
}
