# 文字列の拡充2のレッスン：買い物メモの整理
add memo = "卵と牛乳と卵";
say starts_with(memo, "卵");
say ends_with(memo, "牛乳");
say count_text(memo, "卵");
say find_text(memo, "牛乳");
say take_text(memo, 3);
say drop_text(memo, 3);
add words = split_words("卵  牛乳　小麦粉");
say words;
say count(words);
add note = "今日の献立は卵と牛乳を使います";
say wrap_text(note, 6);
say join(wrap_text("卵 牛乳 小麦粉 砂糖", 5), " / ");
