# 📈 百分位数の差と比（Phase 143：統計の拡充 11）
add scores = [3, 6, 8, 7, 9, 8, 10, 20];
say interpercentile_range(scores, 90, 10);
say decile_ratio(scores);
say quartile_ratio(scores);
say coefficient_of_quartile_variation(scores);
say coefficient_of_range_variation(scores);

# 両端を除いた・寄せたばらつき
say trimmed_variance(scores, 25);
say winsorized_variance(scores, 25);
say trimmed_standard_deviation(scores, 25);

# 外れ値に強い尺度
say qn_scale_estimator([1, 2, 3, 4]);
say sn_scale_estimator([1, 2, 3, 4]);

# 割合の散らばり
say normalized_entropy([1, 1, 2]);
say renyi_entropy([1, 1, 2], 2);
say effective_number_of_species([1, 1, 2]);

# 次数が 1 の指定は受け止められる
try {
  say renyi_entropy([1, 1, 2], 1);
} rescue {
  say "次数は 1 以外です";
}
