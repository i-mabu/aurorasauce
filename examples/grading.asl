# 📈 味見の点数の移り変わりと、2 つの班の比べ方を見る
# （Phase 88：統計の拡充 6）
add scores = [6, 8, 7, 9, 8, 10];
say scores;

# 累積の積・最大・最小と、隣り合う値の差
say cumulative_product([2, 3, 4]);
say cumulative_maximum(scores);
say cumulative_minimum(scores);
say successive_differences(scores);

# 下位の割合と、値ごとの割合
say bottom_share(scores, 2);
say relative_frequencies([2, 1, 2, 3, 2]);

# 2 つの班の点数の内積と距離、向きの近さ
say dot_product([9, 8, 10], [6, 8, 7]);
say euclidean_distance([9, 8, 10], [6, 8, 7]);
say manhattan_distance([9, 8, 10], [6, 8, 7]);
say cosine_similarity([9, 8, 10], [6, 8, 7]);

# 重み付きのばらつきと、対照群で割る効果量
say weighted_variance(scores, [1, 1, 1, 1, 1, 2]);
say weighted_standard_deviation(scores, [1, 1, 1, 1, 1, 2]);
say glass_delta([9, 8, 10], [6, 8, 7]);

# 元のリストは並び替わらない
say scores;

# 全部 0 のリストは向きを決められず、
# try / rescue で受け止められる
try {
  say cosine_similarity([0, 0], [1, 1]);
} rescue problem {
  say "向きは決められません";
}
