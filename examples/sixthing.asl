# 🔤 6 等分の文字とちょうどの長さの単語・行
# （Phase 167：文字列の拡充 16）
say first_sixth_chars("abcdefghijklm");
say second_sixth_chars("abcdefghijklm");
say third_sixth_chars("abcdefghijklm");
say fourth_sixth_chars("abcdefghijklm");
say fifth_sixth_chars("abcdefghijklm");
say sixth_sixth_chars("abcdefghijklm");

# ちょうどの長さの単語・行とその件数
say words_exactly_length("a bb ccc dd e", 2);
say count_words_exactly_length("a bb ccc dd e", 2);
add memo = join_lines(["a", "bb", "", "dd", "ccc"]);
say lines_exactly_length(memo, 2);
say count_lines_exactly_length(memo, 0);

# 隣り合う単語・行の長さの和と行の長さの差
say adjacent_word_length_sums("aa bbb c dddd");
add lengths = join_lines(["aa", "bbbbbb", "ccc", "ccc"]);
say adjacent_line_length_sums(lengths);
say adjacent_line_length_differences(lengths);

# 境界が負の場合はエラーになり、
# try / rescue で受け止められる
try {
  say words_exactly_length("a bb", -1);
} rescue problem {
  say "境界は 0 以上で書いてください";
}
