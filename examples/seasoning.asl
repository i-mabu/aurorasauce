# 文字列操作と変換のレッスン：味付けメモ
add eggs = number(ask "卵は何個？ ");
say "卵は全部で" + text(eggs * 50) + "gです";

add label = "  Aurora Sauce  ";
say trim(label);
say upper(trim(label));
say contains(label, "Sauce");
say replace(trim(label), "Sauce", "ソース");

add sauce = "オーロラ";
say count(sauce);
say sauce[0];
say slice(sauce, 0, 2);

add items = split("卵,牛乳,小麦粉", ",");
say items;
say join(items, "と");
