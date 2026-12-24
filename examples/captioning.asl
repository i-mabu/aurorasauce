# 🔤 中央の文字・単語と間隔ごとの抽出
# （Phase 126：文字列の拡充 11）
say center_chars("sugar");
say center_chars("eggs");
say center_words("egg milk sugar");
say center_words("egg milk sugar flour");
say every_nth_word("egg milk sugar flour", 2);
say every_nth_char("sugar", 2);

# 🔤 長さでの単語の絞り込みと長さ順の並び替え
say words_at_least_length("egg milk sugar flour", 5);
say words_at_most_length("egg milk sugar flour", 4);
say sort_words_by_length("sugar egg milk");

# 🔤 範囲の逆順・単語ごとの逆順・単語の囲み
say reverse_range_chars("sugar", 1, 4);
say reverse_each_word("egg milk");
say wrap_words("egg milk", "【", "】");

# 🔤 母音・子音の件数と同じ文字だけかの判定
say count_vowels("Aurora sauce");
say count_consonants("Aurora sauce");
say is_all_same_char("aaa");
say is_all_same_char("egg");

# 🔤 空の文字列の中央は取り出せず、
# try / rescue で受け止められる
try {
  say center_chars("");
} rescue problem {
  say "中央の文字はありません";
}
