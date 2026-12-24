# 🧾 データ形式の変換・抽出・集計を試す（Phase 140：データ形式の拡充 10）

# INI・TOML と Markdown 表の変換（空のセクション・表も残る）
add ini = "[pantry]
egg=3

[fridge]
";
say ini_to_markdown_table(ini);
say markdown_table_to_ini(ini_to_markdown_table(ini));
add toml = "[pantry]
egg = 3
fresh = true

[fridge]
";
say toml_to_markdown_table(toml);
say markdown_table_to_toml(toml_to_markdown_table(toml));

# キーと値の行・クエリ文字列と Markdown 表の変換
say key_values_to_markdown_table("egg=3
milk=2
");
say markdown_table_to_key_values(key_values_to_markdown_table("egg=3
milk=2
"));
say query_string_to_markdown_table("egg=3&note=egg+box");
say markdown_table_to_query_string(query_string_to_markdown_table("egg=3&note=egg+box"));

# TOML と JSON Lines の変換（数値・真偽値はそのまま）
say toml_to_json_lines(toml);
say json_lines_to_toml(toml_to_json_lines(toml));

# キーの取り出しと件数の集計
say ini_section_keys(ini, "pantry");
say toml_key_counts(toml);
say count_toml_entries(toml);

# 形の違う入力は try / rescue で受け止められる
try {
  say markdown_table_to_ini("| name | count |
| --- | --- |
| egg | 3 |
");
} rescue {
  say "見出しが違います";
}
