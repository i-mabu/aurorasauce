# 📈 不平等と代表値（Phase 132：統計の拡充 10）
add incomes = [10, 20, 30, 40];
say atkinson_index(incomes, 0.5);
say atkinson_index(incomes, 1);
say theil_index(incomes);
say palma_ratio(incomes);

# 百分位数の比と相対的なばらつき
add scores = [3, 6, 8, 7, 9, 8, 10, 20];
say percentile_ratio(scores, 90, 10);
say relative_mean_deviation(scores);
say index_of_dispersion([2, 4, 6]);
say pearson_mode_skewness(scores);

# 外れ値に強い代表値
say hodges_lehmann_estimator(scores);
say shorth_mean(scores);

# 並びの関係と移動平均・累積中央値
say autocorrelation([2, 4, 6, 8], 1);
say durbin_watson_statistic([2, 4, 6, 8]);
say weighted_moving_average([2, 4, 6, 8], 3);
say cumulative_median(scores);

# 不平等回避度が負の指定は受け止められる
try {
  say atkinson_index(incomes, -1);
} rescue {
  say "不平等回避度は 0 以上です";
}
