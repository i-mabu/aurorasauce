# 📈 味見の点数を集計する（Phase 32：統計の拡充）
add scores = [8, 6, 9, 6, 7, 10, 6, 8];
say scores;
say average(scores);
say median(scores);
say mode(scores);
say modes(scores);

# ばらつき（母集団と標本）
say variance(scores);
say standard_deviation(scores);
say sample_variance(scores);

# 四分位数と百分位数、最小と最大
say quartiles(scores);
say percentile(scores, 90);
say minimum(scores);
say maximum(scores);

# 元のリストは並び替わらない
say scores;

# 空のリストは、try / rescue で受け止められる
try {
  say median([]);
} rescue problem {
  say "点数がまだありません";
}
