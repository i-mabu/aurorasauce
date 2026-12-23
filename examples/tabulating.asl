# 🧾 表と設定を変換する（Phase 85：データ形式の拡充 5）
# TOML・クエリ文字列・Markdown 表と JSON の変換、整形と
# 並び替え、列の取り出し、CSV の転置と行の逆順を試す。
say toml_to_json("'個数' = 2
'名前' = '卵'
", 0);
say json_to_toml(to_json({"名前": "卵", "個数": 2}));
say sort_toml("'個数' = 2
'名前' = '卵'
");
say query_string_to_json("?個数=2&名前=卵", 0);
say json_to_query_string(to_json({"名前": "卵", "個数": 2}));
add table = "| 名前 | 個数 |
| --- | --- |
| 牛乳 | 1 |
| 卵 | 2 |
";
say markdown_table_to_json(table, 0);
say sort_markdown_table(table, "名前");
say markdown_table_column(table, "個数");
add csv = "名前,個数
牛乳,1
卵,2
";
say transpose_csv(csv);
say reverse_csv_rows(csv);
try {
  say json_to_toml("[1]");
} rescue {
  say "辞書の JSON が必要です";
}
