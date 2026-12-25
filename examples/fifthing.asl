# 🔤 5 等分の文字と長さの境界以上・以下の行
# （Phase 163：文字列の拡充 15）
say first_fifth_chars("abcdefghijk");
say second_fifth_chars("abcdefghijk");
say third_fifth_chars("abcdefghijk");
say fourth_fifth_chars("abcdefghijk");
say fifth_fifth_chars("abcdefghijk");
add memo = join_lines(["a", "bb", "ccc", "dddd"]);
say count_lines_at_least_length(memo, 2);
say count_lines_at_most_length(memo, 3);

# 境界より長い・短い行
add lines = join_lines(["a", "bb", "ccc", "dddd", "eeeee"]);
say lines_longer_than(lines, 2);
say lines_shorter_than(lines, 4);

# 隣り合う行の長さの大きい方・小さい方と平均
add lengths = join_lines(["aa", "bbbbbb", "ccc", "ccc"]);
say adjacent_line_length_maxima(lengths);
say adjacent_line_length_minima(lengths);
say adjacent_line_length_averages(lengths);

# 境界そのものを含む上・下の文字
say chars_at_or_above("banana", "b");
say chars_at_or_below("banana", "a");

# 境界が負の場合はエラーになり、
# try / rescue で受け止められる
try {
  say count_lines_at_least_length(memo, -1);
} rescue problem {
  say "境界は 0 以上で書いてください";
}
