# 🧾 データ形式の変換・逆転・集計を試す（Phase 107：データ形式の拡充 7）

# CSV と JSON Lines の変換
add csv = "name,count
egg,3
milk,2
";
say csv_to_json_lines(csv);
say json_lines_to_csv(to_json_lines([{"name": "egg", "count": 3}, {"name": "milk", "count": 2}]));

# Markdown 表と JSON Lines の変換
add table = "| name | count |
| --- | --- |
| egg | 3 |
";
say markdown_table_to_json_lines(table);
say json_lines_to_markdown_table(to_json_lines([{"name": "egg", "count": 3}]));

# INI と CSV の変換（空のセクションも残る）
add ini = "[pantry]
egg=3

[fridge]
";
say ini_to_csv(ini);
say csv_to_ini("section,key,value
pantry,egg,3
fridge,,
");

# 順序の逆転
say reverse_json_lines(to_json_lines([1, 2, 3]));
say reverse_key_values("a=1
b=2
");
say reverse_query_string("a=1&b=egg+box");

# 件数の集計
say count_json_lines(to_json_lines([1, 2]));
say count_ini_keys(ini);
say ini_key_counts(ini);
say toml_keys("title = 'memo'
[pantry]
egg = 3
");

# 形の違う入力は try / rescue で受け止められる
try {
  say csv_to_ini(csv);
} rescue {
  say "見出しが違います";
}
