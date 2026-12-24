# 🎲 種を固定して、分布と抽出の結果を再現する
# （Phase 111：乱数の拡充 8）
seed(42);
add members = ["あおい", "かえで", "さくら", "つばき", "ゆず"];

# 待ち時間・逆数・裾の重い分布
say random_erlang(3, 2);
say random_inverse_gamma(2, 3);
say random_lomax(2, 3);
say random_hypsecant(0, 1);
say random_half_logistic(2);
say random_reciprocal(1, 100);

# 差と、1 以上の整数の分布
say random_skellam(3, 1);
say random_sibuya(0.5);

# 先頭・末尾からの抽出と、取り出した分と残り
say random_prefix(members);
say random_suffix(members);
say random_extract(members, 2);
say random_remove_many(members, 2);

# 連続した部分だけの回転
say random_rotate_segment(members);

# 元のリストは変わらない
say members;

# 個数が多すぎる抽出はできず、
# try / rescue で受け止められる
try {
  say random_extract(members, 6);
} rescue problem {
  say "取り出せません";
}
