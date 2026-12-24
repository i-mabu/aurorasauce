# 🔤 単語と行の抽出（Phase 115：文字列の拡充 10）
say take_words("egg milk sugar flour", 2);
say drop_words("egg milk sugar flour", 2);
add memo = join_lines(["egg", "milk powder", "sugar"]);
say take_lines(memo, 2);
say drop_lines(memo, 1);

# 行の逆順と文字の並び替え
say reverse_lines(memo);
say sort_chars("sugar");

# 重複のない単語と文字
say unique_words("egg milk egg sugar milk");
say unique_chars("たまごたまご");

# 最長・最短の行と長さの集計
say longest_line(memo);
say shortest_line(memo);
say line_lengths(memo);
say word_lengths("egg milk sugar");
say count_unique_words("egg milk egg sugar milk");

# 負の個数は求められず、
# try / rescue で受け止められる
try {
  say take_words("egg milk", -1);
} rescue problem {
  say "単語数が範囲外です";
}
