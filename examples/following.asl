# 📈 日ごとの味見の点数の移り変わりと偏りを見る
# （Phase 66：統計の拡充 4）
add scores = [6, 8, 7, 9, 8, 10];
say scores;

# 移動平均で移り変わりをなめらかにする
say moving_average(scores, 3);
say exponential_moving_average(scores, 0.5);

# 日数と点数の回帰直線と当てはまり、順位の相関
say linear_slope([1, 2, 3, 4, 5, 6], scores);
say linear_intercept([1, 2, 3, 4, 5, 6], scores);
say r_squared([1, 2, 3, 4, 5, 6], scores);
say spearman_correlation([1, 2, 3, 4, 5, 6], scores);

# 分布の偏りと散らばり、平均の標準誤差
say gini_coefficient(scores);
say shannon_entropy([3, 1]);
say standard_error(scores);

# 2 つの班の点数のばらつきと平均の差
say pooled_standard_deviation([6, 8, 7], [9, 8, 10]);
say cohens_d([9, 8, 10], [6, 8, 7]);

# 同点の順位の付け方
say dense_ranks([8, 6, 9, 6, 7, 10, 6, 8]);
say competition_ranks([8, 6, 9, 6, 7, 10, 6, 8]);

# 元のリストは並び替わらない
say scores;

# 一定の値だけを横軸にすると傾きは求められず、
# try / rescue で受け止められる
try {
  say linear_slope([5, 5, 5], [1, 2, 3]);
} rescue problem {
  say "傾きは求められません";
}
