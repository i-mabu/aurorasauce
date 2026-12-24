# 🎲 種を固定して、分布と抽出の結果を再現する
# （Phase 100：乱数の拡充 7）
seed(42);
add members = ["あおい", "かえで", "さくら", "つばき", "ゆず"];

# 0 以上 1 未満・両端に寄る・中央に寄る分布
say random_kumaraswamy(2, 3);
say random_arcsine(0, 10);
say random_wigner_semicircle(2);

# 1 以上の整数と、回数の分布
say random_yule_simon(1);
say random_borel(0.5);
say random_beta_binomial(10, 2, 3);
say random_zero_inflated_poisson(0.5, 3);

# 範囲を切り取った正規分布
say random_truncated_normal(0, 1, -1, 1);

# 連続した部分の抽出と、順序を保った切り分け
say random_window(members, 2);
say random_chunks(members, 3);

# 1 つの置き換え・複製と、連続した部分の並び替え
say random_replace(members, "もも");
say random_duplicate(members);
say random_shuffle_segment(members);

# 元のリストは変わらない
say members;

# 空のリストの置き換えはできず、
# try / rescue で受け止められる
try {
  say random_replace([], "もも");
} rescue problem {
  say "置き換えられません";
}
