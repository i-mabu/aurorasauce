# 📈 味見の点数の順位と分布の形を見る（Phase 55：統計の拡充 3）
add scores = [8, 6, 9, 6, 7, 10, 6, 8];
say scores;

# 分布の形と中点系の代表値
say skewness(scores);
say excess_kurtosis(scores);
say midrange(scores);
say midhinge(scores);
say trimean(scores);

# 五分位数と順位
say quintiles([0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]);
say ranks(scores);
say percentile_rank(scores, 8);

# 標準化と、端を寄せた平均・重み付き平均
say z_scores([10, 20, 30]);
say winsorized_mean([1, 2, 3, 4, 100], 20);
say weighted_mean([10, 20], [1, 3]);

# 区間ごとの個数と外れ値
say histogram_counts([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5);
say iqr_outliers([1, 2, 3, 4, 5, 100, 0]);

# 元のリストは並び替わらない
say scores;

# 一定の値だけでは歪度は求められず、try / rescue で受け止められる
try {
  say skewness([5, 5, 5]);
} rescue problem {
  say "歪度は求められません";
}
