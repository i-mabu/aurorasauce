# 📁 パスの部分の 5 等分・境界の抽出と件数・隣り合う長さの和を試す
# （Phase 165：ファイルとパスの拡充 15）

# 5 等分した各部分
say first_fifth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say second_fifth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say third_fifth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say fourth_fifth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");
say fifth_fifth_path_parts("journal/26/spring-notes/memo.txt/archive/2026/final");

# 境界以上の長さ・以下の長さ・ちょうどの長さの部分と、ちょうどの件数
say path_parts_at_least_length("journal/26/spring-notes/memo.txt/archive/2026/final", 7);
say path_parts_at_most_length("journal/26/spring-notes/memo.txt/archive/2026/final", 5);
say path_parts_exactly_length("journal/26/spring-notes/memo.txt/archive/2026/final", 7);
say count_path_parts_exactly_length("journal/26/spring-notes/memo.txt/archive/2026/final", 7);

# 隣り合う部分の長さの和
say adjacent_path_part_length_sums("journal/26/spring-notes/memo.txt/archive/2026/final");

# 境界が負の指定は try / rescue で受け止められる
try {
  say path_parts_at_least_length("journal/memo.txt", -1);
} rescue problem {
  say "境界は 0 以上です";
}
