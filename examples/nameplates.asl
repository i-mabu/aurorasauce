# 🔤 文字列の拡充 4 のレッスン：ラベルの判定と整形
say is_blank(" 　");
say is_blank("卵");
say is_digits("１２３");
say is_digits("12a");
say is_letters("卵とmilk");
say is_palindrome("しんぶんし");
say capitalize_text("milk");
say title_case("egg and MILK");
say swap_case("Egg");
say reverse_text("卵と牛乳");
say collapse_spaces("  卵   と　牛乳  ");
say truncate_text("小麦粉と砂糖と牛乳", 6);
say truncate_text("卵", 6);
say ensure_prefix("卵", "材料: ");
say ensure_prefix("材料: 卵", "材料: ");
say ensure_suffix("卵", "です");
try {
  say truncate_text("小麦粉", 1, "...");
} rescue problem {
  say "省略記号より短くはできません";
}
