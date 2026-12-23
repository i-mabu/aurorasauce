# 🔤 文字列の変換・分割・判定を試す（Phase 60：文字列の拡充 5）

# 識別子の形式へそろえる
say snake_case("eggMilk HTTPServer");
say camel_case("egg_milk-powder");
say kebab_case("Egg Milk Powder");

# 正規化とアクセントの除去
say normalize_text("ｶﾀｶﾅ", "NFKC");
say strip_accents("café がっこう");

# 同じ文字の連続の圧縮と回転
say squeeze_chars("たたたまごご");
say squeeze_chars("aabbcc", "b");
say rotate_text("たまご", 1);
say rotate_text("たまご", -1);

# 塊・文・区切りでの分割
say split_chunks("たまごと牛乳", 3);
say split_sentences("卵を割る。牛乳を入れる！よく混ぜる");
say partition_text("材料: 卵: 2個", ": ");
say rpartition_text("材料: 卵: 2個", ": ");

# 判定
say is_ascii("egg");
say is_ascii("卵");
say is_alphanumeric("卵2個");
say is_alphanumeric("egg_milk");

# 形の違う入力は try / rescue で受け止められる
try {
  say split_chunks("卵", 0);
} rescue problem {
  say "塊の文字数は 1 以上です";
}
