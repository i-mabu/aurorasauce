# 🔤 前半・後半と偶数・奇数位置の文字・単語
# （Phase 137：文字列の拡充 12）
say first_half_chars("sugar");
say second_half_chars("sugar");
say even_index_chars("sugar");
say odd_index_chars("sugar");
say even_index_words("egg milk sugar flour");
say odd_index_words("egg milk sugar flour");

# 🔤 最短・最長単語の取り除き
say remove_shortest_word("egg milk sugar");
say remove_longest_word("egg milk sugar");

# 🔤 範囲の並び替えと回転
say sort_range_chars("sugar", 1, 4);
say rotate_range_chars("sugar", 1, 4, 1);

# 🔤 長さ範囲内の単語と件数、文字の種類数
say words_between_lengths("egg milk sugar flour", 4, 5);
say count_words_between("egg milk sugar flour", 4, 5);
say count_distinct_chars("egg");

# 🔤 単語の無い文字列の取り除きはできず、
# try / rescue で受け止められる
try {
  say remove_shortest_word("");
} rescue problem {
  say "取り除ける単語はありません";
}
