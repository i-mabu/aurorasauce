# 🧾 データ形式を行き来する（Phase 52：データ形式の拡充 2）
# JSON Lines の検証、キーの並び替え、JSON と CSV の変換、
# クエリ文字列、キーと値の行、Markdown 表を試す。
add dish = {"牛乳": 1, "名前": "パンケーキ", "材料": {"卵": 2}};
say is_valid_json_lines(to_json_lines([dish]));
say is_valid_json_lines("[1]\n[2,");
say to_json_sorted(dish);
say sort_json(to_json(dish), 0);
say json_keys(to_json(dish));
add table = "名前;個数
卵;2
牛乳;1
";
say csv_shape(table, ";");
say csv_to_json(table, ";");
say json_to_csv(csv_to_json(table, ";"), "tab");
say parse_query_string("?名前=卵+牛乳&個数=2&メモ");
say to_query_string({"名前": "卵 牛乳", "個数": 2});
add settings = parse_key_values("# 材料
名前 = パンケーキ
個数=2
");
say settings;
say to_key_values(settings);
add rows = [["名前", "個数"], ["卵", 2], ["牛乳|豆乳", 1]];
say to_markdown_table(rows);
say parse_markdown_table(to_markdown_table(rows));
try {
  say parse_query_string("名前=卵&名前=牛乳");
} rescue {
  say "キーは重ねられません";
}
