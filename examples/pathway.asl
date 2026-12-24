# 📁 ファイルとパスの判定・変換を試す（Phase 128：ファイルとパスの拡充 10）

# 直下の子か、直接の親か、深さが同じか
say is_path_child("journal/2026/memo.txt", "journal/2026");
say is_path_child("journal/2026/memo.txt", "journal");
say is_path_parent("journal", "journal/memo.txt");
say is_path_parent(".", "memo.txt");
say is_same_path_depth("journal/memo.txt", "notes/list.txt");

# 最初・最後・中央の部分
say first_path_part("journal/2026/memo.txt");
say last_path_part("journal/2026/memo.txt");
say center_path_parts("journal/2026/memo.txt");
say center_path_parts("journal/2026/12/memo.txt");

# 部分の複製・回転・並び替え・重複取り除き
say duplicate_path_part("journal/memo.txt", 0);
say rotate_path_parts("journal/2026/memo.txt", 1);
say rotate_path_parts("journal/2026/memo.txt", -1);
say sort_path_parts("notes/journal/memo.txt");
say unique_path_parts("journal/journal/memo.txt");

# 形の違う入力は try / rescue で受け止められる
try {
  say first_path_part(".");
} rescue problem {
  say "取り出せる部分がありません";
}
