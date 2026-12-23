# 📁 置き場所を整理する（Phase 62：ファイルとパスの拡充 4）

add memo = "journal/2026/memo.txt";

# 絶対化と分解（リンク先の解決はしない）
say is_absolute_path(absolute_path(memo));
say split_path(memo);
say split_path("memo.txt");
say is_path_root("/");
say is_path_root(memo);

# 置き場所と名前の付け替え
say with_path_folder(memo, "archive/2026");
say with_path_folder(memo, ".");
say add_path_prefix(memo, "old_");
say add_path_prefix(".hidden", "old_");

# 無いものへの判定は false
say is_empty_file("journal/no_such_memo.txt");
say is_empty_folder("journal/no_such_folder");
say is_symlink_path(memo);

# リンクでないもののリンク先は、try / rescue で受け止められる
try {
  say read_link(".");
} rescue problem {
  say "リンクではありません";
}
