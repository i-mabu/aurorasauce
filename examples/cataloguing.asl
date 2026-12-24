# 🧾 データ形式の変換・抽出・集計を試す（Phase 118：データ形式の拡充 8）

# キーと値の行・クエリ文字列と CSV の変換
say key_values_to_csv("egg=3
milk=2
");
say csv_to_key_values("key,value
egg,3
milk,2
");
say query_string_to_csv("egg=3&note=egg+box");
say csv_to_query_string("key,value
egg,3
note,egg box
");

# INI と JSON Lines の変換（空のセクションも残る）
add ini = "[pantry]
egg=3

[fridge]
";
say ini_to_json_lines(ini);
say json_lines_to_ini(ini_to_json_lines(ini));

# キーと見出しの取り出し
say json_lines_keys(to_json_lines([{"name": "egg"}, {"name": "milk", "count": 2}]));
say markdown_table_header("| name | count |
| --- | --- |
| egg | 3 |
");

# 件数の集計
say count_csv_columns("name,count
egg,3
");
say count_markdown_table_columns("| name | count |
| --- | --- |
");
say count_ini_sections(ini);
say count_toml_keys("title = 'memo'
[pantry]
egg = 3
");
say toml_sections("title = 'memo'
[pantry]
egg = 3
");

# 形の違う入力は try / rescue で受け止められる
try {
  say csv_to_key_values("name,count
egg,3
");
} rescue {
  say "見出しが違います";
}
