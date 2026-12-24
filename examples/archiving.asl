# 🧾 データ形式の変換・抽出・集計を試す（Phase 129：データ形式の拡充 9）

# キーと値の行・クエリ文字列と JSON Lines の変換
say key_values_to_json_lines("egg=3
milk=2
");
say json_lines_to_key_values(key_values_to_json_lines("egg=3
milk=2
"));
say query_string_to_json_lines("egg=3&note=egg+box");
say json_lines_to_query_string(query_string_to_json_lines("egg=3&note=egg+box"));

# TOML と CSV の変換（空の表も残り、値は文字列になる）
add toml = "[pantry]
egg = 3

[fridge]
";
say toml_to_csv(toml);
say csv_to_toml(toml_to_csv(toml));

# キーと値の取り出し
say query_string_keys("egg=3&milk=2");
say key_values_keys("egg=3
milk=2
");
say toml_section_keys(toml, "pantry");
say json_lines_values(to_json_lines([{"name": "egg"}, {"name": "milk"}]), "name");

# 件数の集計
say count_query_string_pairs("egg=3&milk=2");
say count_key_values("egg=3
milk=2
");
say count_toml_sections(toml);

# 形の違う入力は try / rescue で受け止められる
try {
  say csv_to_toml("name,count
egg,3
");
} rescue {
  say "見出しが違います";
}
