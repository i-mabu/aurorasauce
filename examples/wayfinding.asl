# 📁 ファイルとパスの抽出・変換・集計を試す（Phase 139：ファイルとパスの拡充 11）

# 前半・後半と偶数・奇数位置の部分
say first_half_path_parts("journal/2026/12/memo.txt");
say second_half_path_parts("journal/2026/12/memo.txt");
say even_index_path_parts("journal/2026/12/memo.txt");
say odd_index_path_parts("journal/2026/12/memo.txt");

# 最短・最長の部分の取り除きと範囲の並び替え・回転
say remove_shortest_path_part("journal/a/memo.txt");
say remove_longest_path_part("journal/a/memo.txt");
say sort_range_path_parts("notes/journal/memo.txt", 0, 2);
say rotate_range_path_parts("journal/2026/12/memo.txt", 1, 4, 1);

# 長さ範囲の部分と件数、部分の種類数
say path_parts_between_lengths("a/bb/ccc/dddd", 2, 3);
say count_path_parts_between("a/bb/ccc/dddd", 2, 3);
say count_distinct_path_parts("journal/journal/memo.txt");

# 形の違う入力は try / rescue で受け止められる
try {
  say remove_shortest_path_part(".");
} rescue problem {
  say "取り除ける部分がありません";
}
