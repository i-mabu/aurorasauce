# 🧾 データ形式を整えて変換する（Phase 74：データ形式の拡充 4）
# TOML の読み書きと検証、INI・キーと値の行と JSON の変換、
# 整形と並び替え、CSV の列の取り出し、Markdown 表の形を試す。
add settings = parse_toml("'名前' = '卵'
'個数' = 2

['店']
'場所' = '市場'
");
say settings;
say to_toml(settings);
say is_valid_toml("'個数' = 2
");
say is_valid_toml("'個数' = 
");
say ini_to_json("[買い物]
名前=卵
個数=2
", 0);
say json_to_ini(to_json({"買い物": {"名前": "卵"}}));
say key_values_to_json("名前=卵
個数=2
", 0);
say json_to_key_values(to_json({"名前": "卵"}));
say format_ini("; メモ
[買い物]
名前 = 卵
");
say sort_ini("[店]
場所=市場
名前=朝市
[買い物]
個数=2
");
say sort_key_values("個数=2
名前=卵
");
say format_query_string("?個数=2&名前=%E5%8D%B5");
add table = "名前,個数
牛乳,1
卵,2
";
say csv_column(table, "名前");
say markdown_table_shape(csv_to_markdown_table(table));
try {
  say parse_toml("'個数' = 
");
} rescue {
  say "TOML として読めません";
}
