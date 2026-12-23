# 文字列の整形のレッスン：盛り付けをそろえる
# format(書式, 値...) で {} に値を埋め込み、{:.2f} などで整える
add name = "オーロラソース";
add eggs = 3;
add price = 1234.5;
say format("{}は卵{}個を使います", name, eggs);
say format("合計は{:,.2f}円です", price);
say format("達成率は{:.1%}です", 0.875);
say format("{0}、もう一度{0}", name);
say format("|{:>6}|{:<6}|{:^6}|", "卵", "牛乳", "砂糖");
say format("番号は{:04d}です", 7);
say format("波括弧は{{}}と書きます");
