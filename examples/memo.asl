# 🔤 文字列の拡充 3 のレッスン：メモの整形
add memo = "卵と牛乳と卵";
add lines = "卵

牛乳";
say count_lines(lines);
say count_words("卵 牛乳　小麦粉");
say find_last_text(memo, "卵");
say replace_times(memo, "卵", "たまご", 1);
say remove_prefix("材料：卵", "材料：");
say remove_suffix("卵です", "です");
say trim_left("  卵  ");
say trim_right("  卵  ");
say indent_lines(lines, "> ");
say dedent_lines("  卵
    牛乳
  小麦粉");
say number_lines(lines);
say join_lines(["卵", "牛乳", "小麦粉"]);
try {
  say replace_times(memo, "卵", "たまご", -1);
} rescue problem {
  say "回数が合いません";
}
