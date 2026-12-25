# 🔤 7 等分の文字とちょうどでない長さの単語・行
# （Phase 171：文字列の拡充 17）
say first_seventh_chars("abcdefghijklmnop");
say second_seventh_chars("abcdefghijklmnop");
say third_seventh_chars("abcdefghijklmnop");
say fourth_seventh_chars("abcdefghijklmnop");
say fifth_seventh_chars("abcdefghijklmnop");
say sixth_seventh_chars("abcdefghijklmnop");
say seventh_seventh_chars("abcdefghijklmnop");

# ちょうどでない長さの単語・行とその件数
say words_not_exactly_length("a bb ccc dd e", 2);
say count_words_not_exactly_length("a bb ccc dd e", 2);
add memo = join_lines(["a", "bb", "", "dd", "ccc"]);
say lines_not_exactly_length(memo, 2);
say count_lines_not_exactly_length(memo, 0);

# 隣り合う単語・行の長さの積
say adjacent_word_length_products("aa bbb c dddd");
add lengths = join_lines(["aa", "bbbbbb", "ccc", "ccc"]);
say adjacent_line_length_products(lengths);

# 境界が負の場合はエラーになり、
# try / rescue で受け止められる
try {
  say words_not_exactly_length("a bb", -1);
} rescue problem {
  say "境界は 0 以上で書いてください";
}
