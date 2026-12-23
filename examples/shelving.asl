# 📁 棚の場所を整理する（Phase 51：ファイルとパスの拡充 3）
add memo = "journal/2026/memo.txt";
say path_ancestors(memo);
say path_depth(memo);
say path_extensions("journal/archive.tar.gz");
say strip_extensions("journal/archive.tar.gz");

# 相対・隠し・拡張子の判定
say is_relative_path(memo);
say is_hidden_path("journal/.cache/memo.txt");
say has_extension(memo);
say has_extension(memo, ".txt");
say has_extension(memo, "md");

# パスの比較と共通の置き場所
say is_same_path("journal/./2026/memo.txt", memo);
say is_path_inside(memo, "journal");
say is_path_inside("journal", "journal");
say common_path(memo, "journal/2025/note.txt");
say common_path(memo, "pantry/rice.txt");

# 名前の付け替えと付け足し
say with_path_name(memo, "note.md");
say add_path_suffix(memo, "_old");
say add_path_suffix("journal/archive.tar.gz", "_old");

# 区切りを含む名前は、try / rescue で受け止められる
try {
  say with_path_name(memo, "2026/note.md");
} rescue problem {
  say "名前だけを書いてください";
}
