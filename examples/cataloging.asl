# 📁 名前をそろえて数える（Phase 84：ファイルとパスの拡充 6）

# 名前の安全化（使えない文字や予約名を直す）
say sanitize_file_name("買い物/メモ?.txt");
say sanitize_file_name("CON.txt");
say sanitize_file_name("...");

# 拡張子の大小とホームの短縮（実在は確かめない）
say lower_path_extension("journal/Memo.TXT");
say upper_path_extension("journal/memo.txt");
say contract_home_path("journal/memo.txt");

# 無いものへの判定は false
say is_executable_path("journal/no_such.sh");
say is_broken_symlink("journal/no_such.txt");
say is_same_entry("journal/memo.txt", "journal/no_such.txt");

# 無いフォルダの一覧は、try / rescue で受け止められる
try {
  say count_files("journal/no_such_folder");
} rescue problem {
  say "フォルダがありません";
}
