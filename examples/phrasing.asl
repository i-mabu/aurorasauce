# 🔤 文字列の変換・抽出・集計・判定を試す（Phase 82：文字列の拡充 7）

# 識別子形式へそろえる
say dot_case("eggMilk HTTPServer");
say train_case("egg milk-powder");

# 単語の並び替えと取り出し
say reverse_words("卵 牛乳 砂糖");
say sort_words("milk egg sugar");
say nth_word("卵 牛乳 砂糖", 2);

# 行の取り出し
add meals = join_lines(["朝ごはん", "昼ごはん", "晩ごはん"]);
say first_line(meals);
say last_line(meals);

# 単語と文字の集計
say word_counts("卵 牛乳 卵");
say most_common_word("卵 牛乳 卵");
say least_common_char("たまごた");
say average_word_length("egg milk powder");

# アナグラムとハミング距離
say is_anagram("listen", "silent");
say is_anagram("卵と牛乳", "牛乳と卵");
say hamming_distance("egg", "ebb");
say hamming_distance("たまご", "たまね");

# 形の違う入力は try / rescue で受け止められる
try {
  say nth_word("卵 牛乳", 3);
} rescue problem {
  say "その番目の単語はありません";
}
