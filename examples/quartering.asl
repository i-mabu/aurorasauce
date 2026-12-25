# 🧺 4 等分と境界以上・以下の件数
# （Phase 157：リストの拡充 13）
say first_quarter([1, 2, 3, 4, 5, 6, 7, 8, 9]);
say second_quarter([1, 2, 3, 4, 5, 6, 7, 8, 9]);
say third_quarter([1, 2, 3, 4, 5, 6, 7, 8, 9]);
say fourth_quarter([1, 2, 3, 4, 5, 6, 7, 8, 9]);
say count_at_least_value([1, 2, 3, 4], 2);
say count_at_most_value([1, 2, 3, 4], 3);

# 境界より上・下の位置と要素
say indices_above([5, 1, 3, 2, 4], 2);
say indices_below([5, 1, 3, 2, 4], 4);
say elements_above([5, 1, 3, 2, 4], 2);
say elements_below([5, 1, 3, 2, 4], 4);

# 隣り合う大きい方・小さい方と平均
say adjacent_maxima([2, 6, 3, 3]);
say adjacent_minima([2, 6, 3, 3]);
say adjacent_averages([2, 6, 3, 3]);

# 境界の種類が要素と違う場合はエラーになり、
# try / rescue で受け止められる
try {
  say count_at_least_value([1, 2], "a");
} rescue problem {
  say "境界の種類が違います";
}
