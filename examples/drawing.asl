# 種を固定して、くじ引きの並びを毎回同じにする
seed("オーロラ");
add menu = ["卵", "牛乳", "小麦粉", "砂糖"];
say random_choice(menu);
say random_sample(menu, 2);
say random_shuffle(menu);
say menu;

# 小数の乱数は、範囲を指定して引ける
say format("{:.2f}", random_decimal());
say format("{:.2f}", random_decimal_between(0.5, 1.5));

# 空のリストからは選べず、try / rescue で受け止められる
try {
  say random_choice([]);
} rescue problem {
  say "選べるものがありません";
}
