# 🔤 4 等分の文字と長さの境界以上・以下の単語
# （Phase 159：文字列の拡充 14）
say first_quarter_chars("abcdefghi");
say second_quarter_chars("abcdefghi");
say third_quarter_chars("abcdefghi");
say fourth_quarter_chars("abcdefghi");
say count_words_at_least_length("a bb ccc dddd", 2);
say count_words_at_most_length("a bb ccc dddd", 3);

# 境界より長い・短い単語
say words_longer_than("a bb ccc dddd eeeee", 2);
say words_shorter_than("a bb ccc dddd eeeee", 4);

# 隣り合う単語の長さの大きい方・小さい方と平均
say adjacent_word_length_maxima("aa bbbbbb ccc ccc");
say adjacent_word_length_minima("aa bbbbbb ccc ccc");
say adjacent_word_length_averages("aa bbbbbb ccc ccc");

# 境界より上・下の文字
say chars_above("banana", "a");
say chars_below("banana", "n");

# 境界が負の場合はエラーになり、
# try / rescue で受け止められる
try {
  say count_words_at_least_length("a bb", -1);
} rescue problem {
  say "境界は 0 以上で書いてください";
}
