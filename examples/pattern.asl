# 正規表現で、文字列の中から形に合う部分を探したり取り出したりする
add label = "卵12個、牛乳3本";
say pattern_matches(label, "[0-9]+個");
say pattern_full_matches(label, "[0-9]+個");
say pattern_find(label, "\d+");
say pattern_find_all(label, "\d+");

# 日付の年月日をグループで取り出して並び替える
add parts = pattern_groups("2026-12-23", "([0-9]+)-([0-9]+)-([0-9]+)");
say parts;
say format("{}年{}月{}日", parts[1], parts[2], parts[3]);
say pattern_replace("2026-12-23", "([0-9]+)-([0-9]+)-([0-9]+)", "$1年$2月$3日");

# 区切りで分けたり、大小を区別せずに探したりする
say pattern_split("卵、牛乳、小麦粉", "、");
say pattern_matches("Aurora", "aurora", "i");

# 重すぎるパターンはエラーになり、try / rescue で受け止められる
try {
  say pattern_matches("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaab", "(a+)+");
} rescue problem {
  say "そのパターンは使えません";
}
