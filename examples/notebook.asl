# 📁 買い物メモをファイルに残す（Phase 12：ファイルの読み書き）
# 相対パスは作業フォルダを基準に扱う。
write_file("shopping_memo.txt", "卵 2個");
append_file("shopping_memo.txt", "、牛乳 1本");
say read_file("shopping_memo.txt");
say file_exists("shopping_memo.txt");
try {
  say read_file("nai_memo.txt");
} rescue {
  say "そのメモはまだありません";
}
