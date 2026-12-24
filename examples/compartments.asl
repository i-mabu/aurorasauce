# 📁 パスの部分を編集して数える（Phase 95：ファイルとパスの拡充 7）

# 拡張子と置き場所が同じか（実在は確かめない）
say has_same_extension("journal/memo.txt", "notes/list.txt");
say has_same_extension("journal/memo.txt", "journal/list.TXT");
say has_same_folder("journal/memo.txt", "journal/list.txt");
say has_same_folder("journal/memo.txt", "notes/list.txt");

# 親フォルダと、部分の差し込み・取り除き・付け替え
say parent_path("journal/2026/memo.txt");
say parent_path("memo.txt");
say insert_path_part("journal/memo.txt", 1, "2026");
say remove_path_part("journal/2026/memo.txt", 1);
say replace_path_part("journal/memo.txt", 0, "notes");

# 無いものへの判定は false
say is_regular_file("journal/no_such.txt");
say is_regular_folder("journal/no_such_folder");

# 無いフォルダの件数は、try / rescue で受け止められる
try {
  say total_file_size("journal/no_such_folder");
} rescue problem {
  say "フォルダがありません";
}
