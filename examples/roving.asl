# 📁 パスの部分の 6 等分・ちょうどでない長さの抽出と件数・
# 最短と最長の長さ・隣り合う長さの積を試す
# （Phase 169：ファイルとパスの拡充 16）

# 6 等分した各部分
say first_sixth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say second_sixth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say third_sixth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say fourth_sixth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say fifth_sixth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say sixth_sixth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");

# ちょうどでない長さの部分と、その件数
say path_parts_not_exactly_length("journal/26/spring-notes/memo.txt/archive/2026/final", 7);
say count_path_parts_not_exactly_length("journal/26/spring-notes/memo.txt/archive/2026/final", 7);

# 最短・最長の部分の長さと、隣り合う部分の長さの積
say shortest_path_part_length("journal/26/spring-notes/memo.txt/archive/2026/final");
say longest_path_part_length("journal/26/spring-notes/memo.txt/archive/2026/final");
say adjacent_path_part_length_products("journal/26/spring-notes/memo.txt/archive/2026/final");

# 境界が負の指定は try / rescue で受け止められる
try {
  say path_parts_not_exactly_length("journal/memo.txt", -1);
} rescue problem {
  say "境界は 0 以上です";
}
