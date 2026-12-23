# 🔤 文字列の変換・抽出・判定を試す（Phase 71：文字列の拡充 6）

# 識別子形式と文頭形式へそろえる
say pascal_case("egg milk-powder");
say constant_case("eggMilk HTTPServer");
say sentence_case("  eGG milk ");

# 頭文字と単語の取り出し
say initials("Egg Milk Powder");
say initials("egg milk", ".");
say first_word("卵 牛乳 砂糖");
say last_word("卵 牛乳 砂糖");
say longest_word("egg milk powder");
say shortest_word("egg milk powder");

# 文字の集計と編集距離
say char_counts("たまごた");
say most_common_char("たまごた");
say edit_distance("kitten", "sitting");
say edit_distance("卵", "卵");

# 候補の包含判定
say contains_any("卵と牛乳", ["砂糖", "牛乳"]);
say contains_all("卵と牛乳", ["卵", "牛乳"]);
say contains_any("卵と牛乳", ["砂糖", "塩"]);

# 形の違う入力は try / rescue で受け止められる
try {
  say most_common_char("");
} rescue problem {
  say "空の文字列には使えません";
}
