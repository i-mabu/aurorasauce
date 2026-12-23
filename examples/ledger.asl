# 🧾 台帳の形式を整える（Phase 41：データ形式の拡充）
# JSON の検証・整形・圧縮、JSON Lines、CSV の検証・見出し・
# 区切り文字の指定を試す。
add dish = {"名前": "パンケーキ", "材料": ["卵", "牛乳"]};
say is_valid_json(to_json(dish));
say is_valid_json("[1, 2");
say to_json_pretty(dish);
say minify_json(to_json_pretty(dish));
say format_json("[1, [2, 3]]", 4);
add lines = to_json_lines([dish, {"名前": "サラダ", "材料": ["レタス"]}]);
say lines;
say count(parse_json_lines(lines));
add table = "名前;個数
卵;2
牛乳;1
";
say is_valid_csv(table, ";");
say csv_header(table, ";");
say parse_csv_records(table, ";")[1]["名前"];
say to_csv([["名前", "個数"], ["小麦粉", 3]], "tab");
try {
  say parse_csv(table, ";;");
} rescue {
  say "区切り文字は1文字です";
}
