# 📈 味見の点数の移り変わりと、2 つの班の比べ方を見る
# （Phase 99：統計の拡充 7）
add scores = [6, 8, 7, 9, 8, 10];
say scores;

# 窓をずらした合計・最小・最大・中央値
say rolling_sum(scores, 3);
say rolling_minimum(scores, 3);
say rolling_maximum(scores, 3);
say rolling_median(scores, 3);

# 等分する境目と、最小 0・最大 1 へのそろえ
say quantiles(scores, 4);
say min_max_normalize(scores);

# 外れ値に強い標準化と、四分位数の散らばり
say robust_z_scores([1, 2, 3, 4, 100]);
say quartile_coefficient_of_dispersion(scores);
say mean_difference(scores);
say weighted_median(scores, [1, 1, 1, 1, 1, 3]);

# 2 つの班の点数の距離と、外れ値に強い傾き・順位相関
say chebyshev_distance([9, 8, 10], [6, 8, 7]);
say minkowski_distance([9, 8, 10], [6, 8, 7], 3);
say theil_sen_slope([1, 2, 3, 4], [2, 4, 5, 100]);
say gamma_correlation([1, 2, 3, 4], [2, 1, 4, 3]);

# 元のリストは並び替わらない
say scores;

# 中央絶対偏差が 0 のリストは標準化できず、
# try / rescue で受け止められる
try {
  say robust_z_scores([1, 1, 1, 2]);
} rescue problem {
  say "散らばりは決められません";
}
