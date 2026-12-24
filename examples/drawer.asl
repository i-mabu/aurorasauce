# 📁 ファイルとパスの判定・変換を試す（Phase 117：ファイルとパスの拡充 9）

# 名前の芯が同じか、子孫のパスか
say has_same_stem("journal/memo.txt", "notes/memo.md");
say has_same_stem("journal/memo.txt", "notes/list.txt");
say is_path_descendant("journal/2026/memo.txt", "journal");
say is_path_descendant("journal", "journal");
say is_path_descendant("journal/memo.txt", "/journal");

# 末尾からの抽出と先頭・末尾からの取り除き
say take_last_path_parts("journal/2026/memo.txt", 2);
say take_last_path_parts("journal/2026/memo.txt", 0);
say drop_path_parts("journal/2026/memo.txt", 1);
say drop_last_path_parts("journal/2026/memo.txt", 1);
say drop_path_parts("journal/2026/memo.txt", 3);

# 範囲の抽出と部分の移動・入れ替え
say slice_path_parts("journal/2026/memo.txt", 1, 3);
say move_path_part("journal/2026/memo.txt", 0, 2);
say swap_path_parts("journal/2026/memo.txt", 0, 2);

# 形の違う入力は try / rescue で受け止められる
try {
  say slice_path_parts("journal/memo.txt", 2, 1);
} rescue problem {
  say "位置が範囲外です";
}
