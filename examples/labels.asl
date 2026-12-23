# 文字列の拡充のレッスン：献立ラベルと買い物メモ
say repeat_text("-", 12);
say pad_left("7", 3, "0");
say pad_right("卵", 4, "・");
say pad_center("献立", 6, "=");
add memo = "卵
牛乳
小麦粉
";
add items = split_lines(memo);
say items;
say count(items);
say join(items, "と");
