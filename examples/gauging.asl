# 📈 度数表とばらつき（Phase 121：統計の拡充 9）
add scores = [3, 6, 8, 7, 9, 8, 10, 20];
say frequency_table(scores);
say mode_count(scores);

# 境界に対する割合（範囲は両端を含む）
say percentage_below(scores, 8);
say percentage_above(scores, 8);
say percentage_between(scores, 6, 9);

# 両端を取り除いた値と、残る端へ寄せた値
say trimmed_values(scores, 25);
say winsorized_values(scores, 25);

# 窓をずらしたばらつきと、先頭からの累積のばらつき
say rolling_variance([2, 4, 6, 8], 2);
say rolling_standard_deviation([2, 4, 6, 8], 2);
say rolling_range([2, 9, 4, 8], 3);
say cumulative_variance([2, 4, 6]);
say cumulative_standard_deviation([2, 4, 6]);

# 均等にするために移す割合
say hoover_index([30, 0, 10]);

# 下限が上限より大きい範囲は受け止められる
try {
  say percentage_between(scores, 9, 6);
} rescue {
  say "範囲が逆です";
}
