# 🎲 入れ替えと分布を試す（Phase 89：乱数の拡充 6）
seed(42);
add members = ["あお", "そら", "うみ", "かぜ", "ほし"];

# 2 か所の入れ替え、1 つの要素の移動、差し込み、取り除き
say random_swap(members);
say random_move(members);
say random_insert(members, "つき");
say random_remove(members);

# 個数のそろわないグループ分け（空のグループもあり得る）
say random_groups(members, 3);

# 半正規・半コーシー・マクスウェル・中上・ライス・レヴィ分布
say random_half_normal(2);
say random_half_cauchy(2);
say random_maxwell(2);
say random_nakagami(2, 3);
say random_rice(2, 1);
say random_levy(1, 2);

# 1 以上の整数が出る対数級数・ジップ分布
say random_log_series(0.5);
say random_zipf(2);

# 元のリストは変わらない
say members;

# 形の違う入力は try / rescue で受け止められる
try {
  say random_zipf(1);
} rescue problem {
  say "指数は 1 より大きい数値が必要です";
}
