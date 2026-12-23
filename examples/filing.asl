# 📁 名前と置き場所をそろえる（Phase 73：ファイルとパスの拡充 5）

add memo = "journal/2026/memo";

# 名前の検証（使えない文字や予約名は false）
say is_valid_file_name("memo.txt");
say is_valid_file_name("journal/memo.txt");
say is_valid_file_name("CON.txt");

# 拡張子と名前の変換（実在は確かめない）
say ensure_extension(memo, "txt");
say ensure_extension("memo.txt", ".txt");
say ensure_extension("memo.md", "txt");
say remove_extension("archive.tar.gz");
say with_path_stem("journal/memo.txt", "note");

# ホームの展開とフォルダの取得
say is_absolute_path(expand_home_path("~/memo.txt"));
say is_absolute_path(current_folder());
say is_absolute_path(home_folder());

# 無いものへの読み書きの判定は false
say is_readable_path("journal/no_such_memo.txt");
say is_writable_path("journal/no_such_memo.txt");

# 拡張子が空の指定は、try / rescue で受け止められる
try {
  say ensure_extension(memo, "");
} rescue problem {
  say "拡張子が必要です";
}
