# 📊 在庫表を CSV で保存する（Phase 26：CSV の読み書き）
# 辞書のリストを見出し行付きの CSV にしてファイルへ残し、
# 読み戻して使う。カンマを含むメモは引用符で囲まれる。
add stock = [
  {"名前": "卵", "個数": 2, "メモ": "冷蔵庫, 上段"},
  {"名前": "牛乳", "個数": 1, "メモ": "開封済み"}
];
write_file("stock.csv", to_csv_records(stock));
say read_file("stock.csv");
add loaded = parse_csv_records(read_file("stock.csv"));
say loaded[0]["名前"];
say number(loaded[0]["個数"]) + number(loaded[1]["個数"]);
say parse_csv(read_file("stock.csv"))[0];
try {
  say parse_csv("名前,個数
卵
");
} rescue {
  say "列数が合いません";
}
