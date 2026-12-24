# 📈 外れ値に強い統計を試す（Phase 154：統計の拡充 12）

add scores = [3, 6, 8, 7, 9, 8, 10, 20];

# 両端を除いた・寄せた標本のばらつき
say winsorized_standard_deviation(scores, 25);
say trimmed_sample_variance(scores, 25);
say trimmed_sample_standard_deviation(scores, 25);
say winsorized_sample_variance(scores, 25);
say winsorized_sample_standard_deviation(scores, 25);

# 外れ値に強い尺度と代表値
say normalized_median_absolute_deviation(scores);
say shamos_scale_estimator(scores);
say biweight_location(scores);
say biweight_midvariance(scores);

# 割合の散らばり
add shares = [2, 1, 1, 0];
say tsallis_entropy(shares, 2);
say hill_number(shares, 1);
say hill_number(shares, 2);
say inverse_simpson_index(shares);
say berger_parker_index(shares);

# 次数は 1 以外（ツァリスエントロピー）
try {
  say tsallis_entropy(shares, 1);
} rescue {
  say "次数は 1 以外です";
}
