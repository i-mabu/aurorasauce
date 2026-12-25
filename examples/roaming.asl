# 📁 パスの部分の 4 等分・境界の件数と抽出・隣り合う長さを試す
# （Phase 161：ファイルとパスの拡充 14）

# 4 等分した各部分
say first_quarter_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say second_quarter_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say third_quarter_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say fourth_quarter_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");

# 境界以上の長さ・以下の長さの部分の件数
say count_path_parts_at_least_length("journal/26/spring-notes/memo.txt/archive/2026/final", 7);
say count_path_parts_at_most_length("journal/26/spring-notes/memo.txt/archive/2026/final", 5);

# 境界より長い・短い部分
say path_parts_longer_than("journal/26/spring-notes/memo.txt/archive/2026/final", 6);
say path_parts_shorter_than("journal/26/spring-notes/memo.txt/archive/2026/final", 5);

# 隣り合う部分の長さの最大・最小・平均
say adjacent_path_part_length_maxima("journal/26/spring-notes/memo.txt/archive/2026/final");
say adjacent_path_part_length_minima("journal/26/spring-notes/memo.txt/archive/2026/final");
say adjacent_path_part_length_averages("journal/26/spring-notes/memo.txt/archive/2026/final");

# 境界が負の指定は try / rescue で受け止められる
try {
  say count_path_parts_at_least_length("journal/memo.txt", -1);
} rescue problem {
  say "境界は 0 以上です";
}
