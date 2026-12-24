# 📁 パスの部分の 3 等分・取り除き・保持・集計を試す
# （Phase 150：ファイルとパスの拡充 13）

# 3 等分した前・真ん中・後ろの部分
say first_third_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say middle_third_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say last_third_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");

# 短い・長い部分の取り除きと保持
say drop_shortest_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final", 2);
say drop_longest_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final", 2);
say keep_shortest_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final", 3);
say keep_longest_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final", 3);

# 隣り合う部分の長さの差と、範囲の中だけの降順
say adjacent_path_part_length_differences("journal/26/spring-notes/memo.txt/archive/2026/final");
say reverse_sort_range_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final", 0, 3);

# 境界より長い・短い部分の件数
say count_path_parts_longer_than("journal/26/spring-notes/memo.txt/archive/2026/final", 6);
say count_path_parts_shorter_than("journal/26/spring-notes/memo.txt/archive/2026/final", 5);

# 個数が多すぎる指定は try / rescue で受け止められる
try {
  say drop_shortest_path_parts("journal/memo.txt", 99);
} rescue problem {
  say "個数が多すぎます";
}
