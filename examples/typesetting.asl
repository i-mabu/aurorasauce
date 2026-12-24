# 🔤 3 等分と短い・長い単語の取り除き・保持
# （Phase 148：文字列の拡充 13）
say first_third_chars("sugarmilk");
say middle_third_chars("sugarmilk");
say last_third_chars("sugarmilk");
say drop_shortest_words("egg milk sugar jam flour", 2);
say drop_longest_words("egg milk sugar jam flour", 2);
say keep_shortest_words("egg milk sugar jam flour", 3);
say keep_longest_words("egg milk sugar jam flour", 3);

# 隣り合う単語の長さの絶対差と境界より長い・短い件数
say adjacent_word_length_differences("egg sugar milk milk");
say count_words_longer_than("egg milk sugar flour", 4);
say count_words_shorter_than("egg milk sugar flour", 5);

# 文字コード範囲内の文字と件数、範囲の降順の並び替え
say chars_between("sugar", "a", "r");
say count_chars_between("sugar", "a", "r");
say reverse_sort_range_chars("sugar", 0, 5);

# 個数が単語より多い場合はエラーになり、
# try / rescue で受け止められる
try {
  say drop_shortest_words("egg milk", 3);
} rescue problem {
  say "個数が多すぎます";
}
