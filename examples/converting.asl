# 🧾 形式同士を変換する（Phase 96：データ形式の拡充 6）
# INI・TOML・クエリ文字列・キーと値の行・JSON Lines・
# Markdown 表・CSV の変換、整形、転置、逆順、集計を試す。
add ini = "[食材]
名前=卵
個数=2
";
say ini_to_toml(ini);
say toml_to_ini("['食材']
'名前' = '卵'
'個数' = 2
");
say ini_sections(ini);
say query_string_to_key_values("名前=卵&個数=2");
say key_values_to_query_string("名前=卵
個数=2
");
say format_key_values("# 在庫
名前 = 卵

個数=2
");
say format_json_lines(to_json_lines([{"名前": "卵"}, [1, 2]]));
say sort_json_lines(to_json_lines([{"b": 2}, {"a": 1}]));
add table = "| 名前 | 個数 |
| --- | --- |
| 牛乳 | 1 |
| 卵 | 2 |
";
say transpose_markdown_table(table);
say reverse_markdown_table_rows(table);
say count_markdown_table_rows(table);
add csv = "名前,個数
牛乳,1
卵,2
";
say reverse_csv_columns(csv);
say count_csv_rows(csv);
try {
  say toml_to_ini("個数 = 2
");
} rescue {
  say "表が必要です";
}
