# 📁 ファイルとパスの判定・変換を試す（Phase 106：ファイルとパスの拡充 8）

# 名前が同じか、祖先のフォルダか
say has_same_name("journal/memo.txt", "notes/memo.txt");
say has_same_name("journal/memo.txt", "notes/list.txt");
say is_path_ancestor("journal", "journal/2026/memo.txt");
say is_path_ancestor("journal", "journal");
say is_path_ancestor("/journal", "journal/memo.txt");

# 部分の取り出しと先頭・末尾の取り除き
say path_part("journal/2026/memo.txt", 1);
say drop_first_path_part("journal/2026/memo.txt");
say drop_last_path_part("journal/2026/memo.txt");
say drop_first_path_part("memo.txt");

# 部分の逆順と先頭からの抽出
say reverse_path_parts("journal/2026/memo.txt");
say reverse_path_parts("/journal/memo.txt");
say take_path_parts("journal/2026/memo.txt", 2);
say take_path_parts("journal/2026/memo.txt", 0);

# 形の違う入力は try / rescue で受け止められる
try {
  say path_part("journal/memo.txt", 2);
} rescue problem {
  say "位置が範囲外です";
}
