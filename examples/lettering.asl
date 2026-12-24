# 🔤 文字列の判定・変換・行の整理を試す（Phase 93：文字列の拡充 8）

# 候補のどれかで始まるか・終わるか
say starts_with_any("卵焼き", ["牛乳", "卵"]);
say ends_with_any("卵焼き", ["焼き", "煮"]);
say starts_with_any("卵焼き", []);

# 1 回だけ現れる文字
say first_unique_char("たまごた");
say last_unique_char("たまごた");
say first_unique_char("ああ");

# 交互の大文字小文字とずらし
say alternating_case("egg milk");
say rot13_text("Hello, Aurora!");
say rot13_text(rot13_text("Hello, Aurora!"));
say caesar_shift("abc XYZ", 3);
say caesar_shift("def ABC", -3);

# 伏せ字
say mask_text("09012345678");
say mask_text("09012345678", 3);
say mask_text("ab", 1);

# 行の整理
add memo = join_lines(["牛乳", "", "卵", "牛乳", "  ", "砂糖"]);
say remove_empty_lines(memo);
say sort_lines(join_lines(["milk", "egg", "sugar"]));
say unique_lines(memo);

# パングラムとアイソグラム
say is_pangram("The quick brown fox jumps over the lazy dog");
say is_pangram("egg milk");
say is_isogram("dialog");
say is_isogram("egg");

# 形の違う入力は try / rescue で受け止められる
try {
  say mask_text("09012345678", -1);
} rescue problem {
  say "残す文字数は 0 以上です";
}
