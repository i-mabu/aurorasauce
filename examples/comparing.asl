# 📈 味見の点数の分布と、2 つの班の比べ方を見る
# （Phase 77：統計の拡充 5）
add scores = [6, 8, 7, 9, 8, 10];
say scores;

# 累積平均と五数要約、四分位偏差
say cumulative_average(scores);
say five_number_summary(scores);
say quartile_deviation(scores);

# 歪み（正なら右に裾が長い）
say bowley_skewness([1, 2, 4, 8, 16]);
say median_skewness([1, 2, 3, 4, 10]);

# 集中度と多様さ、上位の割合
say herfindahl_index([3, 1]);
say simpson_diversity([3, 1]);
say top_share(scores, 2);

# 日数と点数の順位相関
say kendall_tau([1, 2, 3, 4, 5, 6], scores);

# 2 つの班の大小と、補正した効果量
say mann_whitney_u([9, 8, 10], [6, 8, 7]);
say cliffs_delta([9, 8, 10], [6, 8, 7]);
say hedges_g([9, 8, 10], [6, 8, 7]);

# 回帰直線で 7 日目の点数を予測する
say linear_predict([1, 2, 3, 4, 5, 6], scores, 7);

# 元のリストは並び替わらない
say scores;

# 四分位範囲が 0 だと歪みは求められず、
# try / rescue で受け止められる
try {
  say bowley_skewness([5, 5, 5]);
} rescue problem {
  say "歪みは求められません";
}
