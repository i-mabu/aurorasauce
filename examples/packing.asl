# 🧾 データ形式を整えて変換する（Phase 63：データ形式の拡充 3）
# 既存形式の検証、INI の読み書き、形式同士の変換、CSV の
# 整形と並び替え、JSON の深さを試す。
say is_valid_query_string("名前=卵&個数=2");
say is_valid_query_string("名前=卵&名前=牛乳");
say is_valid_key_values("名前=卵
個数=2
");
say is_valid_markdown_table("| 名前 | 個数 |
| --- | --- |
| 卵 | 2 |
");
add settings = parse_ini("# 材料
[買い物]
名前=卵
個数=2

[メモ]
店=市場
");
say settings;
say to_ini(settings);
say is_valid_ini("[買い物]
名前=卵
");
say json_lines_to_json(to_json_lines([{"名前": "卵"}, {"名前": "牛乳"}]), 0);
say json_to_json_lines(to_json([{"名前": "卵"}, {"名前": "牛乳"}]));
add table = "名前,個数
牛乳,1
卵,2
";
say csv_to_markdown_table(table);
say markdown_table_to_csv(csv_to_markdown_table(table), "tab");
say format_csv(table);
say sort_csv(table, "名前");
say json_depth({"材料": {"卵": [2]}});
try {
  say parse_ini("名前=卵
");
} rescue {
  say "セクションが必要です";
}
