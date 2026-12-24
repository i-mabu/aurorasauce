# 🧾 データ形式の変換・抽出・分割を試す（Phase 151：データ形式の拡充 13）

# キーと値の行・クエリ文字列と平らな TOML の変換
say key_values_to_toml("egg=3
name=aurora
");
say toml_to_key_values("egg = 3
fresh = true
");
say query_string_to_toml("egg=3&note=egg+box");
say toml_to_query_string("egg = 3
name = 'egg box'
");

# 値の取り出し
say ini_section_values("[pantry]
egg=3
milk=2
", "pantry");
say toml_section_values("[pantry]
egg = 3
fresh = true
", "pantry");
say query_string_values("egg=3&milk=2");
say key_values_values("egg=3
milk=2
");

# JSON Lines の 3 等分・範囲の中だけの降順・長さの差
add lines = "1
2
3
4
5
6
7
";
say first_third_json_lines(lines);
say middle_third_json_lines(lines);
say last_third_json_lines(lines);
say reverse_sort_range_json_lines("1
3
2
", 1, 3);
say adjacent_json_line_length_differences("1
22
333
");

# 表のある TOML は try / rescue で受け止められる
try {
  say toml_to_key_values("[pantry]
egg = 3
");
} rescue {
  say "平らな TOML だけです";
}
